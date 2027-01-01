"""Exercise the actual Learn mast, course strip and navigation fonts.

Public URL-shaped route fixture, repository assets only. CSS rendering is
checked through Chromium's platform-font inspection, not computed fallback.
"""
from pathlib import Path
from hashlib import sha256
from urllib.parse import urlsplit
from html.parser import HTMLParser
import mimetypes
import os
import re
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
HOST="https://learn.light-year.space"
OUT=Path(os.environ.get("LEARN_NAV_SHOTS","/tmp/learn-navigation"))
ASSETS=("poetic-navigation.css","learn-navigation.css","learn-navigation.js","poetic-navigation.js")
COURSES={"english":("lessons/data-brief/",4),"japanese":("practice/grammar/",5),
         "excel":("cleaning/",3),"sql":("analysis/",4),"python":("report/",4),
         "power-bi":("measures/",4),"project-management":("control/",3),
         "market-entry":("financial-model/",4),"non-life":("inference/bayes/prediction/",5)}
WIDTHS=(320,390,768,901,1440)

def serve(route):
    url=urlsplit(route.request.url)
    if url.hostname!="learn.light-year.space":
        return route.abort()
    path=url.path
    if path in ("/","/zh/"): path="/learn"+path
    elif not path.startswith(("/learn/","/home/","/lab/")): path="/learn"+path
    if path.endswith("/"):path+="index.html"
    file=(ROOT/path.lstrip("/")).resolve()
    if file.is_relative_to(ROOT) and file.is_file():
        return route.fulfill(path=str(file),content_type=mimetypes.guess_type(file)[0] or "application/octet-stream")
    return route.fulfill(status=404,body="Not found")

def rendered_fonts(page,selector):
    session=page.context.new_cdp_session(page)
    try:
        session.send("DOM.enable");session.send("CSS.enable")
        root=session.send("DOM.getDocument")["root"]["nodeId"]
        nodes=session.send("DOM.querySelectorAll",{"nodeId":root,"selector":selector})["nodeIds"]
        return [session.send("CSS.getPlatformFontsForNode",{"nodeId":node})["fonts"] for node in nodes]
    finally:session.detach()

def current_check(page,selector):
    # A parent route or the first nav option must never masquerade as current.
    assert page.locator(selector).evaluate_all(r"""es=>es.every(e=>{
      const u=new URL(e.href),norm=p=>p.replace(/^\/learn(?=\/|$)/,'').replace(/\/index\.html$/,'/').replace(/([^/])$/,'$1/')||'/';
      const same=u.host===location.host&&norm(u.pathname)===norm(location.pathname)&&(!u.hash||u.hash===location.hash);
      return !e.hasAttribute('aria-current') || (same && getComputedStyle(e,'::after').clipPath.includes('polygon'));
    })""")
    assert page.locator(selector+"[aria-current]").count()<=1

def check(page,route,lang,width,subcount=None,shot=None):
    page.goto(HOST+route)
    mast=page.locator("header[data-poetic-navigation].library-mast")
    mast.wait_for()
    assert page.locator("html").get_attribute("lang").startswith(lang)
    def paint(e):
        return e.evaluate("""e=>{const s=getComputedStyle(e);return {color:s.backgroundColor,image:s.backgroundImage,border:s.borderBottomWidth,filter:s.backdropFilter,shadow:s.boxShadow}}""")
    empty={"color":"rgba(0, 0, 0, 0)","image":"none","border":"0px","filter":"none","shadow":"none"}
    assert paint(mast)==empty,(route,lang,width,paint(mast))
    assert mast.evaluate("""e=>{const s=getComputedStyle(e);return s.backgroundColor==='rgba(0, 0, 0, 0)'&&s.backgroundImage==='none'&&s.borderBottomWidth==='0px'&&s.backdropFilter==='none'}"""),route
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(route,lang,width)
    assert page.locator("#language").is_visible()
    nav=mast.locator("#library-nav")
    assert nav.locator("a").count()==(5 if route.startswith("/career-roadmap/") else 3),route
    sub=page.locator(".course-subnav[data-poetic-navigation] .course-nav")
    if subcount:
        assert sub.locator("a").count()==subcount
        assert sub.evaluate("e=>getComputedStyle(e).borderBottomWidth==='0px'")
    else:
        assert sub.count()==0
    menu=page.locator("#library-menu")
    if width<=900:
        assert menu.is_visible() and not nav.is_visible(),route
        assert paint(nav)==empty,(route,lang,width,paint(nav))
        menu.press("Enter");assert nav.is_visible() and menu.get_attribute("aria-expanded")=="true"
        assert paint(mast)==empty,(route,lang,width,paint(mast))
        assert paint(nav)["color"]!="rgba(0, 0, 0, 0)",(route,lang,width,paint(nav))
    else:
        assert nav.is_visible() and not menu.is_visible()
    page.evaluate("document.fonts.ready")
    main_sel="header[data-poetic-navigation] #library-nav a"
    sub_sel=".course-subnav[data-poetic-navigation] .course-nav a"
    expected="Light Year Navigation Brush" if lang=="zh" else "Light Year Navigation Tangerine"
    for selector in (main_sel,sub_sel) if subcount else (main_sel,):
        links=page.locator(selector)
        assert links.evaluate_all("(es,f)=>es.every(e=>getComputedStyle(e).fontFamily.includes(f))",expected),(route,lang,width)
        for fonts in rendered_fonts(page,selector):
            custom=[f for f in fonts if f["isCustomFont"] and f["glyphCount"]>0]
            assert custom and any(("Brush" if lang=="zh" else "Tangerine").lower() in f["familyName"].lower() for f in custom),(route,lang,width,fonts)
        current_check(page,selector)
    assert nav.locator("a").evaluate_all("es=>es.every(e=>{let r=e.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&r.height>=40})"),(route,width)
    if subcount:
        # The original scrolling row stays local, with keyboard-focusable
        # offscreen links, never widening the complete page.
        assert sub.locator("a").evaluate_all("es=>es.every(e=>e.getBoundingClientRect().height>=40)")
        assert sub.evaluate("e=>getComputedStyle(e).overflowX==='auto'")
        if width<=650:
            sub.locator("a").last.focus()
            assert sub.locator("a").last.evaluate("e=>{const r=e.getBoundingClientRect(),p=e.parentElement.getBoundingClientRect();return document.activeElement===e&&r.left<p.right&&r.right>p.left}")
            sub.evaluate("e=>e.scrollLeft=0")
    if shot:page.screenshot(path=OUT/(shot+"-top.png"),animations="disabled")
    if width<=900:
        menu.press("Escape");assert not nav.is_visible() and menu.get_attribute("aria-expanded")=="false"
        assert menu.evaluate("e=>document.activeElement===e")
    page.evaluate("scrollTo(0,Math.min(500,document.documentElement.scrollHeight-innerHeight))")
    if page.evaluate("scrollY>32"):
        page.wait_for_function("document.querySelector('header[data-poetic-navigation]').classList.contains('scrolled')")
        assert mast.evaluate("""e=>{const s=getComputedStyle(e);return s.backgroundColor==='rgba(0, 0, 0, 0)'&&s.backgroundImage==='none'&&s.borderBottomWidth==='0px'&&s.backdropFilter==='none'&&s.boxShadow==='none'}"""),(route,lang,width)
        assert paint(mast)==empty,(route,lang,width,paint(mast))
        assert mast.locator("#library-nav a").first.evaluate("e=>getComputedStyle(e).textShadow!='none'")
        if os.getenv("LEARN_NAV_FOCUSED"):
            print(f"{lang} {width} {route} top/scroll computed {paint(mast)}",flush=True)
        if shot:page.screenshot(path=OUT/(shot+"-scrolled.png"),animations="disabled")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    # Legacy source rules themselves must now be transparent, not merely
    # defeated by a later cascade override.
    for path in (ROOT/"learn").rglob("*.css"):
        if "katex" in str(path):continue
        source=path.read_text()
        assert not re.search(r'\.library-mast\s*\{[^}]*background:#071531ef',source),path
        for rule in re.findall(r'\.library-mast(?: nav)?\s*\{[^}]+\}',source):
            if "background:" in rule:
                assert "background:transparent" in rule and "backdrop-filter:blur" not in rule, (path,rule)
    pages=list((ROOT/"learn").rglob("*.html"));assert len(pages)==105
    for page in pages:
        source=page.read_text()
        assert not re.search(r'\.library-mast\s*\{[^}]*background:#071531ef',source),page
        assert source.count(" data-poetic-navigation>")==1,page
        for asset in ASSETS:
            version=sha256((ROOT/"home"/asset).read_bytes()).hexdigest()[:12]
            assert source.count("/home/"+asset+"?v="+version)==1,page
    executable=os.environ.get("LEARN_CHROMIUM","/usr/bin/google-chrome")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=executable,args=["--no-sandbox"])
        # Both languages on the native entry and its roadmap, with the exact
        # library menu and current section; course-specific nav on every family.
        for lang in ("en","zh"):
            for width in ((390,1440) if os.getenv("LEARN_NAV_FOCUSED") else WIDTHS):
                page=browser.new_page(viewport={"width":width,"height":900},locale="zh-CN" if lang=="zh" else "en-US",reduced_motion="reduce")
                page.set_default_timeout(8000);page.route("**/*",serve)
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                root="/zh/" if lang=="zh" else "/"
                shot_width=width in (390,1440)
                check(page,root,lang,width,shot=f"library-{lang}-{width}" if shot_width else None)
                # Bookmark and catalogue navigation uses actual native hash
                # destinations, no new bookmarks or external activity.
                page.goto(HOST+root)
                if width<=900:page.locator("#library-menu").click()
                page.locator('#library-nav a[href="#bookmarks"]').click()
                page.wait_for_url("**/#bookmarks")
                page.wait_for_function("""document.querySelector('#library-nav a[href="#bookmarks"]').getAttribute("aria-current")==="location" """)
                assert page.locator('#library-nav a[href="#bookmarks"]').get_attribute("aria-current")=="location"
                assert page.locator("#library-nav [aria-current]").count()==1
                check(page,"/career-roadmap/week-1/",lang,width,shot=f"roadmap-{lang}-{width}" if shot_width else None)
                for course,(child,count) in COURSES.items():
                    if os.getenv("LEARN_NAV_FOCUSED") and course not in ("non-life","market-entry"):continue
                    route="/"+course+"/"+child
                    # 320, 901 and 1440 test fit/overflow on all families;
                    # intermediate widths exercise the longest course labels.
                    if width not in (320,901,1440) and course not in ("non-life","project-management","market-entry"):continue
                    check(page,route,lang,width,count,shot=f"{course}-{lang}-{width}" if shot_width else None)
                    if width==1440:
                        # Real visible navigation to course overview; verify
                        # exact destination and active marker, not a guessed URL.
                        page.locator(".course-subnav .course-nav a").first.click()
                        page.wait_for_url("**/"+course+"/")
                        assert page.locator(".course-subnav .course-nav [aria-current='page']").count()==1
                        assert page.locator("header[data-poetic-navigation]").count()==1
                        assert page.locator("html").get_attribute("lang").startswith(lang)
                assert not errors,errors
                page.close()
            print(f"PASS {lang}: "+("focused library, roadmap, non-life and market-entry scroll/menu checks at 390/1440" if os.getenv("LEARN_NAV_FOCUSED") else "native library, roadmap, nine course families at 320/390/768/901/1440"),flush=True)
        browser.close()
    print("105 exact Learn pages carry one opt-in and the four matching assets; actual custom rendered glyphs, responsive nav, active stars, keyboard menu and route controls verified.")
if __name__=="__main__":run()
