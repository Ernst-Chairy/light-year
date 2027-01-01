"""Closed Learn mast reading edge: real local browser, public URL-shaped routes."""
import os
from pathlib import Path
from hashlib import sha256
from playwright.sync_api import sync_playwright
from test_learn_poetic_navigation import serve, HOST

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get("LEARN_EDGE_SHOTS","/tmp/learn-edge-views"))
ROUTES=("/", "/japanese/lessons/directions/", "/english/lessons/listen-retell/",
        "/non-life/inference/bayes/prediction/")
WIDTHS=(390,1440)

def check_empty_mast(page):
    assert page.locator("header.library-mast").evaluate("""e=>{
      const s=getComputedStyle(e);return s.backgroundColor==='rgba(0, 0, 0, 0)'&&
      s.backgroundImage==='none'&&s.backdropFilter==='none'&&s.boxShadow==='none'&&
      s.borderBottomWidth==='0px'&&s.position==='sticky'}""")
    assert page.locator(".library-sky").evaluate("e=>getComputedStyle(e).position==='fixed'&&getComputedStyle(e).clipPath==='none'")

def check_anchor(page,selector,selected):
    page.locator(selector).click()
    page.wait_for_function("""id=>{const e=document.getElementById(id);
      return e&&e.getBoundingClientRect().top>=document.querySelector('.library-mast').getBoundingClientRect().bottom-1}""",arg=selected)
    assert page.evaluate("location.hash")=="#"+selected

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    for path in (ROOT/"learn").rglob("*.html"):
        text=path.read_text()
        for asset in ("learn-navigation.css","learn-navigation.js"):
            version=sha256((ROOT/"home"/asset).read_bytes()).hexdigest()[:12]
            assert text.count("/home/"+asset+"?v="+version)==1,path
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROME_PATH","/usr/bin/google-chrome"),args=["--no-sandbox"])
        for lang in ("en","zh"):
            for width in WIDTHS:
                page=browser.new_page(viewport={"width":width,"height":844 if width==390 else 900},
                    locale="zh-CN" if lang=="zh" else "en-US",reduced_motion="reduce")
                page.set_default_timeout(10000)
                page.route("**/*",serve)
                errors=[];page.on("pageerror",lambda exc:errors.append(str(exc)))
                for route in ROUTES:
                    actual="/zh/" if route=="/" and lang=="zh" else route
                    page.goto(HOST+actual)
                    page.locator("header.library-mast").wait_for()
                    assert page.locator("html").get_attribute("lang").startswith(lang)
                    page.evaluate("document.fonts.ready")
                    page.wait_for_function("document.querySelector('#library-menu').hasAttribute('aria-expanded')")
                    assert not page.locator("[data-learn-reading-edge]").count()
                    check_empty_mast(page)
                    slug=route.strip("/").split("/")[-1] if route!="/" else "library"
                    page.screenshot(path=OUT/f"{slug}-{lang}-{width}-top.png",animations="disabled")
                    page.evaluate("scrollTo({top:420,behavior:'instant'})")
                    page.wait_for_function("document.querySelector('[data-learn-reading-edge]')")
                    check_empty_mast(page)
                    # Every clipped element ends its cut precisely at the mast
                    # edge. Below it the original foreground remains hit-testable.
                    assert page.locator("[data-learn-reading-edge]").evaluate_all("""els=>els.every(e=>{
                      const r=e.getBoundingClientRect(),cut=parseFloat(e.style.getPropertyValue('--learn-reading-cut'));
                      return Math.abs(r.top+cut-Math.min(r.bottom,document.querySelector('.library-mast').getBoundingClientRect().bottom))<2&&
                        getComputedStyle(e).clipPath!=='none'})""")
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                    if route=="/":
                        assert page.locator(".library-landscape").evaluate("e=>!e.closest('[data-learn-reading-edge]')")
                    page.screenshot(path=OUT/f"{slug}-{lang}-{width}-scroll.png",animations="disabled")
                    if width==390:
                        page.locator("#library-menu").press("Enter")
                        page.wait_for_function("document.body.classList.contains('poetic-menu-disclosed')&&!document.querySelector('[data-learn-reading-edge]')")
                        check_empty_mast(page)
                        assert page.locator("#library-nav").is_visible()
                        assert page.locator("#library-nav").evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'")
                        assert page.locator("[data-poetic-menu-space]").evaluate("e=>e.getBoundingClientRect().height>0")
                        page.screenshot(path=OUT/f"{slug}-{lang}-{width}-open.png",animations="disabled")
                        page.locator("#library-menu").press("Escape")
                        page.wait_for_function("document.querySelector('[data-learn-reading-edge]')&&!document.body.classList.contains('poetic-menu-disclosed')")
                        assert page.locator("#library-menu").evaluate("e=>document.activeElement===e")
                        assert abs(page.evaluate("scrollY")-420)<2
                    if route=="/":
                        # The actual native bookmark link scrolls to a visible target.
                        if width==390:page.locator("#library-menu").click()
                        check_anchor(page,'#library-nav a[href="#bookmarks"]','bookmarks')
                        page.locator("#saved-shelf summary").focus()
                        page.keyboard.press("Space")
                        assert page.locator("#saved-shelf").get_attribute("open") is None
                        page.keyboard.press("Space")
                        assert page.locator("#saved-shelf").get_attribute("open") is not None
                    elif "directions" in route:
                        target=page.locator('button[data-route-choice="7"]').first
                        # New keyboard focus that would fall under the mast is
                        # revealed once, rather than stealing the reading position.
                        target.evaluate("""e=>{const r=e.getBoundingClientRect();
                          scrollBy({top:r.top-12,behavior:'instant'});e.focus({preventScroll:true})}""")
                        page.wait_for_function("""()=>{const e=document.activeElement;
                          return e.matches('button[data-route-choice="7"]')&&e.getBoundingClientRect().top>=document.querySelector('.library-mast').getBoundingClientRect().bottom}""")
                        page.keyboard.press("Space")
                        assert target.get_attribute("aria-pressed")=="true"
                        # Manual scrolling across an already focused control leaves
                        # both the native scroll position and that control exposed.
                        target.evaluate("""e=>scrollBy({top:e.getBoundingClientRect().top-12,behavior:'instant'})""")
                        page.wait_for_timeout(100)
                        assert target.evaluate("e=>document.activeElement===e&&!e.closest('[data-learn-reading-edge]')")
                        assert 8<=target.bounding_box()["y"]<=16
                        page.locator("h1").evaluate("e=>{document.activeElement.blur();scrollTo({top:0,behavior:'instant'})}")
                        page.wait_for_function("!document.querySelector('[data-learn-reading-edge]')")
                        page.goto(HOST+route+"#direction-sources")
                        page.wait_for_function("document.getElementById('direction-sources').getBoundingClientRect().top>=document.querySelector('.library-mast').getBoundingClientRect().bottom-1")
                        assert page.locator("#direction-sources").is_visible()
                        if lang=="en" and width==390:
                            # Top-layer UI remains readable even if a future
                            # lesson uses a native modal or popover.
                            page.evaluate("""()=>{scrollTo({top:420,behavior:'instant'});
                              const box=document.createElement('dialog');box.id='test-edge-dialog';
                              box.innerHTML='<button type="button">Temporary native dialog</button>';
                              document.querySelector('main').append(box);box.showModal()}""")
                            page.wait_for_function("document.querySelector('#test-edge-dialog').open&&!document.querySelector('main[data-learn-reading-edge]')")
                            assert page.locator("#test-edge-dialog button").is_visible()
                            page.keyboard.press("Escape")
                            page.wait_for_function("!document.querySelector('#test-edge-dialog').open")
                            page.evaluate("document.querySelector('#test-edge-dialog').remove();document.activeElement.blur();scrollTo({top:420,behavior:'instant'})")
                            page.wait_for_function("document.querySelector('main[data-learn-reading-edge]')")
                            page.evaluate("""()=>{const box=document.createElement('div');box.id='test-edge-popover';
                              box.setAttribute('popover','manual');box.textContent='Temporary native popover';
                              document.querySelector('main').append(box);box.showPopover()}""")
                            page.wait_for_function("document.querySelector('#test-edge-popover:popover-open')&&!document.querySelector('main[data-learn-reading-edge]')")
                            assert page.locator("#test-edge-popover").is_visible()
                            page.evaluate("document.querySelector('#test-edge-popover').hidePopover()")
                            page.wait_for_function("document.querySelector('main[data-learn-reading-edge]')")
                            page.evaluate("document.querySelector('#test-edge-popover').remove()")
                    elif "listen-retell" in route:
                        page.locator(".retell-read").first.focus()
                        page.keyboard.press("Space")
                        assert page.locator(".retell-read").first.get_attribute("aria-expanded")=="true"
                        page.locator(".retell-review summary").first.focus()
                        page.keyboard.press("Space")
                        assert page.locator(".retell-review").first.get_attribute("open") is not None
                    else:
                        assert page.locator(".katex").count()>5
                    page.evaluate("document.activeElement.blur();scrollTo({top:0,behavior:'instant'})")
                    page.wait_for_function("!document.querySelector('[data-learn-reading-edge]')")
                    check_empty_mast(page)
                assert not errors,errors
                print(f"Learn reading edge {lang} {width}: top, scroll, focus, menu, anchor, native quiz/read controls passed",flush=True)
                page.close()
        # Older/no clip-path implementation: no enhancement and no dependency.
        page=browser.new_page(viewport={"width":390,"height":844},locale="en-US")
        page.add_init_script("""const real=CSS.supports.bind(CSS);
          CSS.supports=(...args)=>args[0]==='clip-path'?false:real(...args)""")
        page.route("**/*",serve)
        page.goto(HOST+"/japanese/lessons/directions/")
        page.locator("header.library-mast").wait_for()
        page.evaluate("scrollTo({top:420,behavior:'instant'})")
        page.wait_for_timeout(200)
        assert not page.locator("[data-learn-reading-edge]").count()
        page.locator('button[data-route-choice="7"]').first.click()
        assert page.locator('button[data-route-choice="7"]').first.get_attribute("aria-pressed")=="true"
        page.close()
        # Native no-JS pages keep their authored content and links. The reading
        # enhancement is not required to access the answers or any course route.
        page=browser.new_page(java_script_enabled=False,viewport={"width":390,"height":844})
        page.route("**/*",serve)
        page.goto(HOST+"/japanese/lessons/directions/")
        assert page.locator("[data-learn-reading-edge]").count()==0
        page.locator(".direction-answer summary").first.click()
        assert page.locator(".direction-answer").first.get_attribute("open") is not None
        assert page.locator("nav a").count()>4
        page.close()
        browser.close()
    print("Learn reading edge: 16 actual bilingual views, transparent closed/open mast, fixed uncut sky, anchor/focus/manual scroll and no-JS fallback passed.")

if __name__=="__main__":run()
