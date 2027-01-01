"""The approved shared navigation accent must use real local fonts, never fallback.

Run against the three opted-in native portal editions; existing test_portal.py
continues testing their links, motion, content, language, search and interaction.
"""
from pathlib import Path
from hashlib import sha256
import os
from playwright.sync_api import sync_playwright
from test_portal import serve, ROOT

OUT=Path(os.getenv("POETIC_NAV_SHOTS","/tmp/poetic-navigation"))
WIDTHS=(320,390,768,820,900,901,1024,1440)
HOSTS=("www","explore","projects")

def loaded_fonts(page,selector):
    session=page.context.new_cdp_session(page)
    try:
        session.send("DOM.enable")
        session.send("CSS.enable")
        root=session.send("DOM.getDocument")["root"]["nodeId"]
        links=session.send("DOM.querySelectorAll",{"nodeId":root,"selector":selector})["nodeIds"]
        return [session.send("CSS.getPlatformFontsForNode",{"nodeId":node})["fonts"] for node in links]
    finally:
        session.detach()

def check(page,host,width,lang):
    url="https://"+host+".light-year.space/"+("zh/" if lang=="zh" else "")
    page.goto(url)
    mast=page.locator("header[data-poetic-navigation]")
    nav=mast.locator("nav")
    page.wait_for_function("document.querySelector('header[data-poetic-navigation]')!==null")
    assert mast.evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)' && getComputedStyle(e).backgroundImage==='none' && getComputedStyle(e).borderBottomWidth==='0px'")
    assert mast.evaluate("e=>!e.classList.contains('scrolled')")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert nav.locator("a").count()=={"www":7,"explore":1,"projects":4}[host]
    assert page.locator("link[href*='/home/poetic-navigation.css']").get_attribute("href").endswith(sha256((ROOT/"home/poetic-navigation.css").read_bytes()).hexdigest()[:12])
    assert page.locator("script[src*='/home/poetic-navigation.js']").get_attribute("src").endswith(sha256((ROOT/"home/poetic-navigation.js").read_bytes()).hexdigest()[:12])
    if host=="www":
        assert mast.bounding_box()["height"]==(82 if width>1080 else 74 if width>760 else 66)
        menu=page.locator("#menu-toggle")
        if width<=900:
            assert menu.is_visible() and not nav.is_visible()
            menu.press("Enter")
            assert nav.is_visible() and menu.get_attribute("aria-expanded")=="true"
        else:
            assert not menu.is_visible() and nav.is_visible()
    else:
        assert nav.is_visible()
    page.evaluate("document.fonts.ready")
    family="Light Year Navigation Brush" if lang=="zh" else "Tangerine"
    expected="Light Year Navigation Brush" if lang=="zh" else "Light Year Navigation Tangerine"
    assert nav.locator("a").evaluate_all("(els,f)=>els.every(e=>getComputedStyle(e).fontFamily.includes(f))",expected)
    sizes=nav.locator("a").evaluate_all("els=>els.map(e=>parseFloat(getComputedStyle(e).fontSize))")
    assert min(sizes)>=22,(host,width,lang,sizes)
    if width==1440:
        assert sizes==([25]*len(sizes) if lang=="zh" else [30]*len(sizes)),(host,lang,sizes)
    if width>900:
        assert mast.evaluate("""m=>{const brand=m.querySelector('.brand,.blog-brand').getBoundingClientRect(),tools=m.querySelector('.tools,#blog-language').getBoundingClientRect(),links=[...m.querySelectorAll('nav a')].map(a=>a.getBoundingClientRect());return links.every(r=>r.left>=brand.right-1 && r.right<=tools.left+1)}"""),(host,width,lang)
    if host=="explore":
        assert page.locator(".walk-hero").evaluate("e=>Math.abs(e.getBoundingClientRect().top)<2")
    fonts=loaded_fonts(page,"header[data-poetic-navigation] nav a")
    assert len(fonts)==nav.locator("a").count()
    for f in fonts:
        custom=[x for x in f if x["isCustomFont"] and x["glyphCount"]>0]
        assert custom and any(family.lower() in x["familyName"].lower() for x in custom),(host,width,lang,f)
    assert nav.locator("a").evaluate_all("els=>els.every(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>=40&&r.left>=-1&&r.right<=innerWidth+1})")
    if width in (390,768,1440):
        page.screenshot(path=OUT/f"{host}-{lang}-{width}-top.png",animations="disabled")
    if host=="www" and width<=900:
        menu.press("Escape")
        assert not nav.is_visible() and menu.get_attribute("aria-expanded")=="false"
        assert menu.evaluate("e=>document.activeElement===e")
    if host=="projects":
        nav.locator('a[href="#finance"]').click()
        page.wait_for_function("location.hash==='#finance' && document.querySelector('.blog-nav a[href=\"#finance\"]').getAttribute('aria-current')==='location'")
    else:
        page.evaluate("window.scrollTo(0,650)")
        page.wait_for_function("document.querySelector('header[data-poetic-navigation]').classList.contains('scrolled')")
    page.wait_for_function("document.querySelector('header[data-poetic-navigation]').classList.contains('scrolled')")
    assert mast.evaluate("e=>getComputedStyle(e).backdropFilter==='none' && getComputedStyle(e).boxShadow==='none' && getComputedStyle(e).borderBottomWidth==='0px' && getComputedStyle(e).backgroundImage==='none' && getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'")
    assert mast.bounding_box()["y"]==0
    assert mast.evaluate("e=>getComputedStyle(e).borderBottomWidth==='0px'")
    current=nav.locator("[aria-current]")
    assert current.count()==1
    assert current.evaluate("e=>getComputedStyle(e,'::after').clipPath.includes('polygon') && getComputedStyle(e,'::after').opacity==='1'")
    if width in (390,768,1440):
        page.screenshot(path=OUT/f"{host}-{lang}-{width}-scrolled.png",animations="disabled")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

if __name__=="__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(**({"executable_path":os.environ["PORTAL_CHROMIUM"],"args":["--no-sandbox"]} if os.getenv("PORTAL_CHROMIUM") else {"channel":"chrome"}))
        for host in HOSTS:
            for lang in ("en","zh"):
                for width in WIDTHS:
                    page=browser.new_page(viewport={"width":width,"height":900},locale="zh-CN",reduced_motion="reduce")
                    page.set_default_timeout(7000);page.route("**/*",serve)
                    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                    check(page,host,width,lang)
                    assert not errors,errors
                    page.close()
                print(f"PASS {host}:{lang} all {len(WIDTHS)} widths",flush=True)
        browser.close()
