"""Actual shared poetic primary-navigation regression for both web atlases."""
import mimetypes, os, re, json
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get("ATLAS_NAV_SHOTS","/tmp/atlas-nav-views"));OUT.mkdir(parents=True,exist_ok=True)

def route(r):
    u=urlsplit(r.request.url);host=u.hostname.split(".")[0];path=u.path
    if host not in ("universe","epoch"):return r.abort()
    if not path.startswith(("/home/","/universe/","/epoch/")):path="/"+host+path
    if path.endswith("/"):path+="index.html"
    f=(ROOT/path.lstrip("/")).resolve()
    if f.is_relative_to(ROOT) and f.is_file():return r.fulfill(path=f,content_type=mimetypes.guess_type(path)[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")

def check(page,host,slug,lang,width,shots=False):
    url=f"https://{host}.light-year.space/"+slug
    response=page.goto(url,wait_until="domcontentloaded");assert response.status==200,url
    page.wait_for_function("document.documentElement.lang === "+repr(lang))
    page.evaluate("document.fonts.ready")
    mast=page.locator('header[data-poetic-navigation="atlas"]')
    assert mast.count()==1
    links=mast.locator("nav a")
    expected=4 if slug=="light-time/" else 6 if host=="universe" else 5
    assert links.count()==expected,(url,links.count())
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(url,lang,width)
    font="Light Year Navigation Brush" if lang=="zh-CN" else "Light Year Navigation Tangerine"
    assert page.evaluate("(f)=>Array.from(document.fonts).some(x=>x.family.replaceAll('\"','')===f && x.status==='loaded')",font),(url,font)
    assert mast.evaluate("(e)=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)' && getComputedStyle(e).borderBottomWidth==='0px'"),url
    boxes=links.evaluate_all("""es=>es.map(e=>{let r=e.getBoundingClientRect(),s=getComputedStyle(e);return {x:r.x,y:r.y,right:r.right,bottom:r.bottom,w:r.width,h:r.height,font:s.fontFamily,size:parseFloat(s.fontSize),scroll:e.scrollWidth,client:e.clientWidth}})""")
    for i,b in enumerate(boxes):
        assert font in b['font'] and b['size']>=21 and b['h']>=43 and b['scroll']<=b['client']+2 and b['x']>=-1 and b['right']<=width+1,(url,lang,width,i,b)
        for a in boxes[:i]:
            assert not(b['x'] < a['right']-1 and b['right'] > a['x']+1 and b['y'] < a['bottom']-1 and b['bottom'] > a['y']+1),(url,width,lang,b,a)
    if shots:
        name=slug.strip('/').replace('/','-') or "home"
        page.screenshot(path=str(OUT/f"{host}-{name}-{lang}-{width}.png"),animations="disabled")
    if slug not in ("","zh/","light-time/","scale/"):
        assert mast.locator("nav a[aria-current=page]").count()==1
    links.first.focus()
    assert page.evaluate("document.activeElement===document.querySelector('header[data-poetic-navigation] nav a')")
    if width==390 and slug=="planets/":
        page.locator('.planet-filter[data-filter="rock"]').click()
        assert page.locator('#planets-grid article:not([hidden])').count()==4
        page.locator('.planet-filter[data-filter="all"]').click()
        assert page.locator('#planets-grid article:not([hidden])').count()==8
    if width==390 and host=="epoch" and slug=="chronicle/":
        page.locator('#search').fill("1873")
        assert page.locator('.entry:not([hidden])').evaluate_all("es=>es.map(e=>e.id)")==["e64"]
        page.locator('#reset').click()
        assert page.locator('.entry:not([hidden])').count()==66
    if width==390 and slug not in ("","zh/"):
        page.locator('#language').click()
        page.wait_for_function("document.documentElement.lang === "+repr("en" if lang=="zh-CN" else "zh-CN"))
        page.locator('#language').click()
        page.wait_for_function("document.documentElement.lang === "+repr(lang))
    page.evaluate("window.scrollTo(0,Math.min(120,document.documentElement.scrollHeight-innerHeight))")
    if page.evaluate("scrollY>32"):
        page.wait_for_function("document.querySelector('header[data-poetic-navigation]').classList.contains('scrolled')")
        assert mast.evaluate("e=>{const s=getComputedStyle(e);return s.backgroundColor==='rgba(0, 0, 0, 0)'&&s.backgroundImage==='none'&&s.boxShadow==='none'&&s.backdropFilter==='none'&&s.borderBottomWidth==='0px'}"),url

def check_solar_fallback(browser):
    # Font fetch failure (or a first layout before font download) must not
    # widen the page or overlap a neighbouring primary navigation cell.
    for lang in ("en","zh-CN"):
        for width in (320,390):
            ctx=browser.new_context(viewport={"width":width,"height":844},locale=lang,reduced_motion="reduce")
            ctx.route("**/*",lambda r: r.abort() if "/home/type/navigation-" in r.request.url else route(r))
            page=ctx.new_page()
            for slug in ("planets/","worlds/","spaceflight/","settlement/","scale/","sources/"):
                page.goto("https://universe.light-year.space/"+slug,wait_until="domcontentloaded")
                page.wait_for_function("document.documentElement.lang === "+repr(lang))
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(slug,lang,width,"initial fallback")
                page.evaluate("document.fonts.ready")
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(slug,lang,width,"fallback")
                assert page.locator(".site-nav a").evaluate_all("es=>es.every(e=>e.scrollWidth<=e.clientWidth+1 && e.getBoundingClientRect().height>=43)"),(slug,lang,width)
            ctx.close()
    print("Solar: 24 native fallback-font renders, no page overflow or clipped primary labels.",flush=True)

def run():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH","/usr/bin/google-chrome"),args=["--no-sandbox","--disable-dev-shm-usage"])
        cases={"universe":("planets/","worlds/","spaceflight/","settlement/","sources/","scale/","light-time/"),"epoch":("chronicle/","dossiers/","method/","sources/")}
        for host,slugs in cases.items():
            for lang in ("en","zh-CN"):
                for width in (320,390,820,1440):
                    ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale=lang,reduced_motion="reduce")
                    ctx.route("**/*",route);page=ctx.new_page();page.on("pageerror",lambda e:print("PAGE ERROR",e))
                    for slug in (("zh/" if lang=="zh-CN" else ""),)+slugs:
                        check(page,host,slug,lang,width,width in (390,820,1440) and slug in ("","zh/","planets/","light-time/","chronicle/","dossiers/"))
                    ctx.close()
                print(host,lang,"representative widths passed",flush=True)
        check_solar_fallback(browser)
        browser.close()
    print("Both web atlases retain all primary links, native language behavior, filter/reset and loaded poetic fonts across 104 renders.")
if __name__=="__main__":run()
