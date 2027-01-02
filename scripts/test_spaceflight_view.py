"""Check the original civil spaceflight register and both real mission filters."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/flight-views"); OUT.mkdir(exist_ok=True)
HOST="https://universe.light-year.space"
PAGES={"directory":"","updates":"updates/","launchers":"launchers/","missions":"missions/","history":"history/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("universe.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith(("/planets/","/worlds/","/spaceflight/","/settlement/","/scale/","/sources/")):path="/universe"+path
    if path=="/":path="/universe/"
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def verify_mission_exhibit(page,lang,width):
    paint=page.locator(".mission-exhibit-paint")
    assert paint.count()==1 and paint.get_attribute("aria-hidden")=="true"
    assert paint.evaluate("e=>{const s=getComputedStyle(e);return s.position==='fixed'&&s.pointerEvents==='none'}")
    mode=page.evaluate("matchMedia('(orientation: portrait)').matches?'portrait':'landscape'")
    art="letters-to-stars-"+mode+".webp"
    bg=paint.evaluate("e=>getComputedStyle(e).backgroundImage")
    assert art in bg and ("letters-to-stars-landscape.webp" not in bg if mode=="portrait" else "letters-to-stars-portrait.webp" not in bg)
    image=page.evaluate(r"""async()=>{const e=document.querySelector('.mission-exhibit-paint');
      const url=getComputedStyle(e).backgroundImage.match(/url\(["']?([^"')]+)["']?\)/)[1];
      const i=new Image();i.src=url;await i.decode();return [i.naturalWidth,i.naturalHeight];
    }""")
    assert image==([1024,1536] if mode=="portrait" else [1672,941])
    assert page.evaluate("a=>performance.getEntriesByType('resource').filter(r=>r.name.includes('letters-to-stars-')).every(r=>r.name.includes(a))",art)
    assert page.locator(".mission-exhibit-name").inner_text()==("Letters to the Stars" if lang=="en" else "寄往星海")
    note=page.locator(".mission-art-note")
    assert note.is_visible() and "AI" in note.inner_text()
    assert ("not mission photography" if lang=="en" else "非任何任务实拍") in note.inner_text()
    assert page.locator(".mission-register-note").is_visible()
    assert page.locator(".mission-filter-count").all_text_contents()==["15","9","1","5"]
    assert page.locator(".mission-filter").evaluate_all("es=>es.every(e=>e.getBoundingClientRect().height>=44&&e.scrollWidth<=e.clientWidth+1)")
    assert page.locator(".mission-date").evaluate_all("es=>es.map(e=>e.childNodes[0].textContent)")==["2026-04","2026-07","2026-09","2026-10","2026-12","2026-12-09","2027","2028","2028","2028–34","~2029","2029","2029","2030","2031"]
    assert page.evaluate("""()=>{
        const es=[...document.querySelectorAll('header .brand,header #language,header .solar-motion,header .site-nav a')];
        const boxes=es.map(e=>e.getBoundingClientRect());
        return ['header[data-poetic-navigation]','.site-header','.site-nav'].every(s=>getComputedStyle(document.querySelector(s)).backgroundColor==='rgba(0, 0, 0, 0)')
           && boxes.every((a,i)=>boxes.slice(i+1).every(b=>Math.min(a.right,b.right)-Math.max(a.left,b.left)<=1||Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)<=1));
    }"""),(lang,width,"transparent and nonoverlapping nav")
    assert page.locator(".solar-motion").is_disabled()
    assert paint.evaluate("e=>getComputedStyle(e,'::before').animationName==='none'&&getComputedStyle(e,'::after').animationName==='none'")
    if width in (390,1440):
        bounds=paint.bounding_box()
        page.locator(".mission").last.scroll_into_view_if_needed()
        assert paint.bounding_box()==bounds
        page.evaluate("window.scrollTo(0,0)")
        page.emulate_media(reduced_motion="no-preference")
        page.wait_for_function("!document.querySelector('.solar-motion').disabled")
        toggle=page.locator(".solar-motion")
        if toggle.get_attribute("aria-pressed")=="true":toggle.click()
        page.wait_for_function("""()=>document.body.dataset.solarMotion==='running'
          && document.getAnimations().filter(a=>['mission-stellar-drift','mission-distant-light'].includes(a.animationName)).length===2""")
        page.evaluate("""async()=>{
          const effects=document.getAnimations().filter(a=>['mission-stellar-drift','mission-distant-light'].includes(a.animationName));
          await Promise.all(effects.map(a=>a.ready));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
        }""")
        frame="e=>['::before','::after'].map(p=>[getComputedStyle(e,p).transform,getComputedStyle(e,p).opacity])"
        initial=paint.evaluate(frame)
        page.wait_for_function("""initial=>{
          const e=document.querySelector('.mission-exhibit-paint');
          return ['::before','::after'].every((p,i)=>{const s=getComputedStyle(e,p);
            return s.transform!==initial[i][0]||s.opacity!==initial[i][1]});
        }""",arg=initial,timeout=8000)
        toggle.click()
        page.wait_for_function("""()=>{const effects=document.getAnimations().filter(a=>['mission-stellar-drift','mission-distant-light'].includes(a.animationName));
          return document.body.dataset.solarMotion==='paused'&&effects.length===2&&effects.every(a=>a.playState==='paused'&&!a.pending)}""")
        page.evaluate("""async()=>{await Promise.all(document.getAnimations().map(a=>a.ready));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}""")
        frozen=paint.evaluate(frame)
        page.evaluate("async()=>{for(let i=0;i<30;i++)await new Promise(requestAnimationFrame)}")
        assert toggle.get_attribute("aria-pressed")=="true" and paint.evaluate(frame)==frozen
        toggle.click()
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_function("document.querySelector('.solar-motion').disabled")
        assert paint.evaluate("e=>getComputedStyle(e,'::before').animationName==='none'&&getComputedStyle(e,'::after').animationName==='none'")
    print(f"Mission exhibit {lang} {width}: {mode} composition, chronological records and derived counts, transparent nav and accessible ambient motion",flush=True)

def run():
    assert len(list((ROOT/"universe/spaceflight").rglob("index.html")))==5
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/spaceflight/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    if name!="missions":assert page.locator(".mission-exhibit-paint").count()==0
                    assert page.locator(".site-nav a").count()==6
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--flight-paper').trim()==='#dce9f4'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"universe/spaceflight"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"flight-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="directory":
                        assert page.locator(".atlas-directory-four a").count()==4
                        assert page.locator(".tile-number").all_text_contents()==["01","02","03","04"]
                        if width==390:
                            page.locator('.atlas-directory-four a[href$="/launchers/"]').click()
                            assert page.url.endswith("/spaceflight/launchers/")
                    elif name=="updates":
                        assert page.locator(".update-card").count()==7
                        assert page.locator(".update-card time").all_text_contents()==re.findall(r'<time>(.*?)</time>',source)
                        assert page.locator(".update-card h3").all_text_contents()==[html.unescape(x) for x in re.findall(r'<h3>(.*?)</h3>',source)]
                        if width in (390,820,1440):
                            page.locator(".update-card").nth(2).scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"flight-updates-record-{lang}-{width}.png"),animations="disabled")
                    elif name=="launchers":
                        assert page.locator(".rocket").count()==14
                        assert page.locator(".rocket h3").all_text_contents()==[html.unescape(x) for x in re.findall(r'<h3>(.*?)</h3>',source)]
                        assert page.locator(".rocket .date").all_text_contents()==re.findall(r'<span class="date">(.*?)</span>',source)
                        for kind,n in (("test",5),("flight",9),("all",14)):
                            page.locator(f'.rocket-filter[data-filter="{kind}"]').click()
                            assert page.locator(".rocket:not([hidden])").count()==n
                            assert page.locator(f'.rocket-filter[data-filter="{kind}"]').get_attribute("aria-pressed")=="true"
                        page.locator("#rocket-search").fill("Electron")
                        assert page.locator(".rocket:not([hidden])").count()==1
                        if width in (390,820,1440):
                            page.locator(".rocket:not([hidden])").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"flight-launchers-filter-{lang}-{width}.png"),animations="disabled")
                        page.locator("#rocket-search").fill("zz-nonmatching-test")
                        assert page.locator("#rocket-empty").is_visible()
                        page.locator("#rocket-search").fill("")
                        assert page.locator(".rocket:not([hidden])").count()==14
                    else:
                        if name=="history":
                            item=".history-entry";button=".history-filter";key="history";field="destination";n=11;date=item+" time"
                        else:
                            verify_mission_exhibit(page,lang,width)
                            item=".mission";button=".mission-filter";key="mission";field="mission-status";n=15;date=item+" .mission-date"
                        assert page.locator(item).count()==n
                        assert page.locator(item+" h3").all_text_contents()==[html.unescape(x) for x in re.findall(r'<h3>(.*?)</h3>',source)]
                        if name=="history":
                            assert page.locator(date).all_text_contents()==re.findall(r'<time>(.*?)</time>',source)
                        else:
                            assert page.locator(date).evaluate_all("es=>es.map(e=>e.childNodes[0].textContent)")==re.findall(r'<div class="mission-date">([^<]+)<span',source)
                        categories=page.locator(button).evaluate_all(f"es=>es.map(e=>e.getAttribute('data-{key}'))")
                        for category in categories:
                            page.locator(f'{button}[data-{key}="{category}"]').click()
                            expected=n if category=="all" else page.locator(f'{item}[data-{field}="{category}"]').count()
                            assert page.locator(item+":not([hidden])").count()==expected
                            assert page.locator(f'{button}[data-{key}="{category}"]').get_attribute("aria-pressed")=="true"
                        chosen="outer" if name=="history" else "plan"
                        page.locator(f'{button}[data-{key}="{chosen}"]').click()
                        if width in (390,820,1440):
                            page.locator(item+":not([hidden])").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"flight-{name}-filtered-{lang}-{width}.png"),animations="disabled")
                        if width==390:
                            visible=page.locator(item+":not([hidden])").count()
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("en" if lang=="zh-CN" else "zh-CN"))
                            assert page.locator(item+":not([hidden])").count()==visible
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        page.locator(f'{button}[data-{key}="all"]').click()
                        assert page.locator(item+":not([hidden])").count()==n
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width)
                if width==390:
                    for excluded in ("","planets/","worlds/","settlement/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--flight-paper').trim()")
                ctx.close()
        browser.close()
    print("Spaceflight: 60 bilingual page/viewport combinations; 14 civilian launch records, seven updates, 15 mission and 11 history entries, original dates, links and all filters.")
if __name__=="__main__":run()
