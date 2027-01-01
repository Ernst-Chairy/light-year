"""Browser regression for the published Solar Orrery URL and original science/workflow."""
import json, mimetypes, os
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("ORRERY_SHOTS", "/tmp/orrery-views"))
OUT.mkdir(parents=True, exist_ok=True)
ENTRY = "https://explore.light-year.space/orrery/"

def serve(route):
    url = urlparse(route.request.url)
    if url.hostname not in ("explore.light-year.space", "www.light-year.space"):
        return route.abort()
    path = url.path
    if url.hostname == "explore.light-year.space" and path in ("/", "/zh/"):
        path = "/explore" + path
    if path.endswith("/"):
        path += "index.html"
    file = (ROOT / path.lstrip("/")).resolve()
    if not file.is_relative_to(ROOT) or not file.is_file():
        return route.fulfill(status=404, body="Not found")
    return route.fulfill(path=file, content_type=mimetypes.guess_type(str(file))[0])

def pixels(page, selector):
    return page.locator(selector).evaluate("c=>c.toDataURL()")

def run():
    with sync_playwright() as p:
        options = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
        if os.environ.get("CHROMIUM_PATH"):
            options["executable_path"] = os.environ["CHROMIUM_PATH"]
        else:
            options["channel"]="chrome"
        browser = p.chromium.launch(**options)
        context = browser.new_context(viewport={"width":1440,"height":960},locale="en-US")
        context.route("**/*",serve)
        page=context.new_page()
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.goto(ENTRY+"?planet=5&date=2024-06-15")
        page.locator("#planets button").last.wait_for()
        assert page.locator("#name").inner_text()=="Saturn"
        assert page.locator("#date").input_value()=="2024-06-15"
        assert page.locator("#planets button").count()==8
        assert page.locator("#planet-details").evaluate("el=>el.open")
        assert page.locator("#mail").get_attribute("href")=="/postcards/?planet=5&date=2024-06-15"
        assert page.locator("#delay").inner_text()
        page.screenshot(path=OUT/"desktop-en.png")
        baseline=pixels(page,"#observatory-motion")
        page.wait_for_timeout(550)
        assert pixels(page,"#observatory-motion")!=baseline
        page.locator("#motion-control").click()
        baseline=pixels(page,"#observatory-motion")
        page.wait_for_timeout(380)
        assert pixels(page,"#observatory-motion")==baseline
        page.locator("#motion-control").click()
        # Planet focus visibly moves the actual orbital canvas; returns to whole-system scale.
        before=pixels(page,"#space")
        page.locator("#planets button").nth(0).click()
        page.wait_for_timeout(760)
        assert page.locator("#name").inner_text()=="Mercury"
        assert page.locator("#overview").is_visible()
        assert pixels(page,"#space")!=before
        focused=pixels(page,"#space")
        page.locator("#overview").click()
        page.wait_for_timeout(760)
        assert not page.locator("#overview").is_visible()
        assert pixels(page,"#space")!=focused
        page.locator("#planets button").nth(1).click()
        page.locator("#planets button").nth(3).click()
        assert page.evaluate("JSON.parse(localStorage.getItem('light-year.orrery.v1')).length")==3
        assert page.evaluate("Boolean(JSON.parse(localStorage.getItem('light-year.passport.v1')).orrery)")
        page.locator("[data-passport]").click()
        assert page.locator("dialog.passport-dialog").is_visible()
        assert page.locator("dialog .seal-row.earned").count()==1
        page.keyboard.press("Escape")
        # Preserve the original tilt, scale, drag, keyboard rotation and time controls.
        page.locator("#scale").click()
        assert "Proportional" in page.locator("#legend").inner_text()
        before=pixels(page,"#space")
        page.locator("#tilt").click()
        assert pixels(page,"#space")!=before
        b=page.locator("#space").bounding_box()
        before=pixels(page,"#space")
        page.mouse.move(b["x"]+b["width"]*.4,b["y"]+b["height"]*.52)
        page.mouse.down();page.mouse.move(b["x"]+b["width"]*.67,b["y"]+b["height"]*.52,steps=12);page.mouse.up()
        assert pixels(page,"#space")!=before
        before=pixels(page,"#space")
        page.locator("#space").focus();page.keyboard.press("ArrowRight")
        assert pixels(page,"#space")!=before
        page.locator("#date").fill("2025-07-01")
        page.locator("#date").dispatch_event("change")
        assert page.locator("#date").input_value()=="2025-07-01"
        page.locator("#speed").select_option("365")
        page.locator("#run").click();page.wait_for_timeout(400);page.locator("#run").click()
        assert page.locator("#date").input_value()!="2025-07-01"
        page.locator("#today").click()
        assert "Play" in page.locator("#run").inner_text()
        page.locator("#language").click()
        assert page.locator("html").get_attribute("lang")=="zh-CN"
        assert page.locator("#name").inner_text()=="火星"
        page.locator("#date").fill("2024-12-31");page.locator("#date").dispatch_event("change")
        assert page.locator("#mail").get_attribute("href")=="/postcards/?planet=3&date=2024-12-31"
        page.screenshot(path=OUT/"desktop-zh.png")
        for width,height,name in [(820,1180,"tablet"),(390,844,"mobile"),(320,720,"small")]:
            page.set_viewport_size({"width":width,"height":height})
            page.goto(ENTRY+"?planet=5&date=2024-06-15")
            page.locator("#planets button").last.wait_for()
            assert page.locator("html").get_attribute("lang")=="zh-CN"
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert page.locator("#space").bounding_box()["height"]>=320
            assert page.locator(".bar").evaluate("e=>e.offsetHeight")== (74 if width==820 else 66)
            if width<=760:
                assert not page.locator("#planet-details").evaluate("e=>e.open")
                page.locator("#planet-details summary").click()
                assert page.locator("#planet-details").evaluate("e=>e.open")
                page.locator("#planet-details summary").click()
                page.locator("#menu-toggle").click()
                assert page.locator("#navigation a:visible").count()==4
                page.keyboard.press("Escape")
                assert page.locator("#menu-toggle").get_attribute("aria-expanded")=="false"
            page.screenshot(path=OUT/(name+"-zh.png"))
            page.locator("#main").scroll_into_view_if_needed()
            assert page.locator(".observatory-sky").evaluate("e=>e.getBoundingClientRect().top") == 0
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_function("document.querySelector('#motion-control').getAttribute('aria-pressed')==='true'")
        before=pixels(page,"#observatory-motion");page.wait_for_timeout(380)
        assert pixels(page,"#observatory-motion")==before
        # Open an actual matching postcard entry after choosing a planet.
        page.set_viewport_size({"width":1440,"height":960})
        page.goto(ENTRY+"?planet=3&date=2024-12-31")
        page.locator("#mail").click()
        assert page.url.endswith("/postcards/?planet=3&date=2024-12-31")
        assert page.locator("body").get_attribute("data-lab")=="postcards"
        assert page.locator("html").get_attribute("lang")=="zh-CN"
        assert not errors,errors
        print("PASS native Explore entry, 8 planets, date/speed/play/tilt/scale/drag/keyboard, smooth focus/reset, three selections + passport stamp, postcard query & language, independent sky motion/pause/fixed art/reduced motion, 1440/820/390/320 layout, no JS errors")
        browser.close()
if __name__=="__main__": run()
