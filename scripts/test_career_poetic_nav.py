"""Exercise the actual Career mast, typefaces, disclosure and room destinations."""
from pathlib import Path
from urllib.parse import urlparse
from hashlib import sha256
import html
import json
import mimetypes
import os
import re
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get("CAREER_NAV_SCREENSHOTS","/tmp/career-poetic-nav"))
HOST="https://career.light-year.space"
DESTINATIONS=["/career/","/career/projects/","/career/paths/","/career/cases/","/career/jobs/"]
LABELS={"en":["Career","Projects","Paths","Cases","Radar"],"zh-CN":["远航","项目","航线","案例","雷达"]}
FAMILIES={"en":"Light Year Navigation Tangerine","zh-CN":"Light Year Navigation Brush"}
FONT_FILES={"en":"/home/type/navigation-tangerine.woff2","zh-CN":"/home/type/navigation-brush.woff"}

def route(r):
    u=urlparse(r.request.url)
    if u.hostname not in ("career.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=u.path
    if path=="/":path="/career/"
    elif path=="/zh/":path="/career/zh/"
    elif path.startswith(("/paths/","/projects/","/cases/","/jobs/","/evidence/","/files/","/media/")):path="/career"+path
    if path.endswith("/"):path+="index.html"
    p=ROOT/path.lstrip("/")
    if p.is_file():return r.fulfill(status=200,path=str(p),content_type=mimetypes.guess_type(str(p))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")

def version(relative):return sha256((ROOT/relative).read_bytes()).hexdigest()[:12]
def source_checks():
    pages=sorted((ROOT/"career").rglob("index.html"))
    assert len(pages)>=20
    for p in pages:
        s=p.read_text()
        assert len(re.findall(r'<header\b[^>]*\bdata-poetic-navigation\b',s))==1,p
        assert s.count('id="career-poetic-mast"')==1,p
        for f in ("career/career.css","home/poetic-navigation.css","home/poetic-navigation.js"):
            assert s.count("/"+f+"?v="+version(f))==1,(p,f)
        nav=re.search(r'<nav\b[^>]*\bid="voyage-nav".*?</nav>',s,re.S)[0]
        assert re.findall(r'href="([^"]+)"',nav)==DESTINATIONS,p
        assert nav.count('aria-current="page"')==1,p
    return pages

def verify_reading_edge(page,offset,menu=False):
    """Actual closed foreground edge; do not clip artwork or change layout."""
    page.wait_for_function("document.body.classList.contains('voyage-enhanced')")
    page.evaluate("document.activeElement.blur();window.scrollTo({top:0,behavior:'instant'})")
    page.wait_for_function("!document.querySelector('[data-career-reading-edge]')")
    sky=page.locator(".voyage-stage").bounding_box()
    mast=page.locator("#career-poetic-mast")
    page.evaluate("y=>window.scrollTo({top:y,behavior:'instant'})",offset)
    page.wait_for_function("!!document.querySelector('[data-career-reading-edge]')")
    assert mast.evaluate("e=>{const s=getComputedStyle(e);return s.backgroundColor==='rgba(0, 0, 0, 0)'&&s.backgroundImage==='none'&&s.boxShadow==='none'&&s.backdropFilter==='none'}")
    assert page.locator(".voyage-stage").bounding_box()==sky
    assert page.locator(".voyage-stage[data-career-reading-edge],#career-poetic-mast[data-career-reading-edge]").count()==0
    coord=page.locator("[data-career-reading-edge]").evaluate_all("""es=>es.map(e=>{const r=e.getBoundingClientRect(),edge=document.querySelector('#career-poetic-mast').getBoundingClientRect().bottom;return [r.top+parseFloat(e.style.getPropertyValue('--career-reading-cut')),Math.min(r.bottom,edge),getComputedStyle(e).clipPath]})""")
    assert coord and all(abs(a-b)<=1.1 and clip.startswith('inset(') for a,b,clip in coord),coord
    if page.locator("main.radar").count():
        assert page.locator("main.radar[data-career-reading-edge]").count()==0
        if page.evaluate("innerWidth>900") and offset>=630:
            assert abs(page.locator(".radar-controls").bounding_box()["y"]-mast.bounding_box()["height"])<=1.1
    if menu:
        y=page.evaluate("scrollY")
        page.locator("#voyage-menu").press("Enter")
        page.wait_for_function("document.body.classList.contains('poetic-menu-disclosed') && !document.querySelector('[data-career-reading-edge]')")
        assert page.locator("#voyage-nav").is_visible()
        assert page.locator("[data-poetic-menu-space]").count()==1
        page.keyboard.press("Escape")
        page.wait_for_function("!document.body.classList.contains('poetic-menu-disclosed') && !!document.querySelector('[data-career-reading-edge]')")
        assert page.locator("#voyage-nav").is_hidden() and page.locator("[data-poetic-menu-space]").count()==0
        assert abs(page.evaluate("scrollY")-y)<=1
        assert page.locator(".voyage-stage").bounding_box()==sky
    page.evaluate("document.activeElement.blur();window.scrollTo({top:0,behavior:'instant'})")
    page.wait_for_function("!document.querySelector('[data-career-reading-edge]')")
    assert page.locator(".voyage-stage").bounding_box()==sky

def verify_reader_focus(page):
    """Exercise a real case input, then synthetic native overlays in the local test DOM."""
    control=page.locator("#q-gmv")
    # A newly focused control behind the mast comes just into view.
    control.evaluate("e=>{document.activeElement.blur();const edge=document.querySelector('#career-poetic-mast').getBoundingClientRect().bottom;scrollTo({top:e.getBoundingClientRect().top+scrollY-edge/2,behavior:'instant'})}")
    page.wait_for_function("document.querySelector('main').hasAttribute('data-career-reading-edge')")
    control.evaluate("e=>e.focus({preventScroll:true})")
    page.wait_for_function("document.activeElement.id==='q-gmv' && document.activeElement.getBoundingClientRect().top>=document.querySelector('#career-poetic-mast').getBoundingClientRect().bottom+5")
    manual=control.evaluate("e=>{const edge=document.querySelector('#career-poetic-mast').getBoundingClientRect().bottom;scrollTo({top:e.getBoundingClientRect().top+scrollY-edge/2,behavior:'instant'});return scrollY}")
    page.wait_for_function("!document.querySelector('main').hasAttribute('data-career-reading-edge')")
    assert page.evaluate("scrollY")==manual and control.evaluate("e=>e===document.activeElement")
    control.evaluate("e=>e.blur()")
    page.wait_for_function("document.querySelector('main').hasAttribute('data-career-reading-edge')")
    assert page.evaluate("scrollY")==manual
    page.evaluate("""()=>{const d=document.createElement('dialog');d.id='test-reading-dialog';d.innerHTML='<button>Close</button>';document.querySelector('main').append(d);d.showModal()}""")
    page.wait_for_function("!document.querySelector('main').hasAttribute('data-career-reading-edge')")
    assert page.locator('#test-reading-dialog').is_visible()
    page.evaluate("()=>{const d=document.querySelector('#test-reading-dialog');d.close();d.remove();document.activeElement.blur();window.scrollTo({top:430,behavior:'instant'})}")
    page.wait_for_function("document.querySelector('main').hasAttribute('data-career-reading-edge')")
    page.evaluate("""()=>{const d=document.createElement('div');d.id='test-reading-popover';d.setAttribute('popover','manual');d.textContent='Test overlay';document.querySelector('main').append(d);d.showPopover()}""")
    page.wait_for_function("!document.querySelector('main').hasAttribute('data-career-reading-edge')")
    assert page.locator('#test-reading-popover').is_visible()
    # Removal before the queued toggle event bubbles must not leave clipping off.
    page.evaluate("()=>{const d=document.querySelector('#test-reading-popover');d.hidePopover();d.remove()}")
    page.wait_for_function("document.querySelector('main').hasAttribute('data-career-reading-edge')")
    page.evaluate("location.hash='debrief'")
    page.wait_for_function("document.querySelector('#debrief').getBoundingClientRect().top>=document.querySelector('#career-poetic-mast').getBoundingClientRect().bottom && document.querySelector('#debrief').getBoundingClientRect().top<innerHeight")
    page.evaluate("history.replaceState(null,'',location.pathname);document.activeElement.blur();window.scrollTo({top:0,behavior:'instant'})")
    page.wait_for_function("!document.querySelector('[data-career-reading-edge]')")

def inspect(page,relative,lang,width,font_loads):
    path="/" if relative=="index.html" else "/"+relative.removesuffix("index.html")
    if relative=="index.html" and lang=="zh-CN":path="/zh/"
    page.goto(HOST+path,wait_until="domcontentloaded")
    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('voyage-enhanced')")
    mast=page.locator("#career-poetic-mast")
    nav=mast.locator("#voyage-nav")
    menu=mast.locator("#voyage-menu")
    active=nav.locator("a[aria-current=page]")
    assert mast.count()==1 and nav.locator("a").all_text_contents()==LABELS[lang],(relative,lang,width)
    assert nav.locator("a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==DESTINATIONS
    assert active.count()==1
    assert mast.evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)' && getComputedStyle(e).backgroundImage==='none' && getComputedStyle(e).borderBottomWidth==='0px'"),(relative,lang,width,"opaque initial mast")
    if width<=900:
        assert menu.is_visible() and nav.is_hidden()
        menu.press("Enter")
        assert nav.is_visible() and menu.get_attribute("aria-expanded")=="true"
        assert mast.evaluate("e=>e.classList.contains('menu-open') && getComputedStyle(e).backgroundImage==='none' && getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'")
        assert nav.evaluate("e=>{const s=getComputedStyle(e);return s.backgroundImage==='none'&&s.backgroundColor==='rgba(0, 0, 0, 0)'&&s.boxShadow==='none'&&s.backdropFilter==='none'&&s.borderBottomWidth==='0px'}")
    else:
        assert nav.is_visible() and menu.is_hidden()
    page.evaluate("document.fonts.ready")
    fonts=nav.locator("a").evaluate_all("""es=>es.map(e=>({
      label:e.textContent,family:getComputedStyle(e).fontFamily,
      size:parseFloat(getComputedStyle(e).fontSize),border:getComputedStyle(e).borderBottomWidth,
      rect:e.getBoundingClientRect().toJSON()}))""")
    expected_size=25 if lang=="zh-CN" else 30
    if width<=900 and lang=="en":expected_size=29
    if width<=350:expected_size=24 if lang=="zh-CN" else 27
    if 901<=width<=1100:expected_size=24 if lang=="zh-CN" else 28
    assert all(FAMILIES[lang] in f["family"] and f["size"]==expected_size and f["rect"]["height"]>=43 and f["rect"]["left"]>=0 and f["rect"]["right"]<=width+1 and f["border"]=="0px" for f in fonts),(relative,lang,width,fonts)
    # Webfont must actually load rather than only appear as a CSS family.
    spec=f'{400 if lang=="zh-CN" else 700} {expected_size}px "{FAMILIES[lang]}"'
    loaded=page.evaluate("""async ([spec,labels])=>(await document.fonts.load(spec,labels)).map(f=>[f.family,f.status])""",[spec,"".join(LABELS[lang])])
    assert loaded and all(FAMILIES[lang] in x[0] and x[1]=="loaded" for x in loaded),(relative,lang,width,loaded)
    assert FONT_FILES[lang] in font_loads,(relative,lang,width,font_loads)
    assert active.evaluate("""e=>getComputedStyle(e).textDecorationLine==='none' && getComputedStyle(e,'::after').opacity==='1' && getComputedStyle(e,'::after').clipPath.startsWith('polygon')"""),(relative,lang,width,"missing active star")
    if width>900:
        target=nav.locator("a:not([aria-current])").first
        target.hover()
        assert target.evaluate("e=>getComputedStyle(e,'::after').opacity==='1'")
        page.mouse.move(2,100)
    # Preserve the actual menu behavior and keyboard closure.
    if width<=900:
        page.screenshot(path=str(OUT/f'{relative.replace("/", "_")}-{lang}-{width}-menu.png')) if relative in ('index.html','jobs/index.html','projects/profile/index.html','cases/margin/index.html') else None
        page.keyboard.press("Escape")
        assert nav.is_hidden() and menu.get_attribute("aria-expanded")=="false"
        assert menu.evaluate("e=>e===document.activeElement")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(relative,lang,width,"page overflow")
    if relative in ('index.html','jobs/index.html','projects/index.html','projects/profile/index.html','cases/margin/index.html','cases/business-performance/index.html'):
        page.screenshot(path=str(OUT/f'{relative.replace("/", "_")}-{lang}-{width}.png'))
    if page.evaluate("document.documentElement.scrollHeight > innerHeight+50"):
        page.evaluate("window.scrollTo(0,120)")
        page.wait_for_function("document.querySelector('#career-poetic-mast').classList.contains('scrolled')")
        assert mast.evaluate("e=>getComputedStyle(e).backgroundImage==='none' && getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)' && getComputedStyle(e).backdropFilter==='none' && getComputedStyle(e).borderBottomWidth==='0px' && getComputedStyle(e).boxShadow==='none'"),(relative,lang,width,"mast must remain transparent while scrolling")
        page.evaluate("window.scrollTo(0,0)")
        page.wait_for_function("!document.querySelector('#career-poetic-mast').classList.contains('scrolled')")
    if relative in ("index.html","jobs/index.html","cases/global-e-bridge/index.html","projects/profile/index.html") and width in (390,1440):
        offset={"index.html":228,"jobs/index.html":630,"cases/global-e-bridge/index.html":430,"projects/profile/index.html":390}[relative]
        verify_reading_edge(page,offset,menu=(width==390))
        if relative=="cases/global-e-bridge/index.html":verify_reader_focus(page)
    if relative=="jobs/index.html":
        jobs=json.loads((ROOT/"career-src/jobs.json").read_text())
        assert page.locator(".job-card").count()==len(jobs)
        page.locator("#job-state").select_option("all")
        page.locator("#job-search").fill("HAI Robotics")
        assert page.locator(".job-card:visible").count()>=1
        page.locator("#reset-jobs").click()

def run():
    pages=source_checks()
    OUT.mkdir(parents=True,exist_ok=True)
    representatives={'index.html','jobs/index.html','jobs/briefings/index.html','projects/index.html','projects/profile/index.html','paths/project/index.html','paths/market-development/index.html','cases/margin/index.html','cases/business-performance/index.html','cases/global-e-bridge/index.html','evidence/index.html'}
    count=0
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("CAREER_NAV_CHROMIUM","/usr/bin/google-chrome"),args=["--no-sandbox"])
        for lang in LABELS:
            for width in (1440,1024,768,390):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=768 else 844},locale=lang,reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];font_loads=set()
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.on("response",lambda response:font_loads.add(urlparse(response.url).path) if response.status==200 and "/home/type/navigation-" in response.url else None)
                for f in pages:
                    relative=f.relative_to(ROOT/"career").as_posix()
                    if relative=="zh/index.html":continue # native zh exercised from the canonical landing
                    if width!=1440 and relative not in representatives:continue
                    inspect(page,relative,lang,width,font_loads);count+=1
                assert not errors,errors
                ctx.close()
        browser.close()
    print(f'Career poetic navigation: {len(pages)} source pages, {count} bilingual real browser route/viewport combinations, loaded Brush/Tangerine, current/hover star, transparent scrolled mast, keyboard toggle and preserved radar filters.')
if __name__=="__main__":run()
