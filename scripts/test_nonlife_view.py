"""Browser checks for the dedicated Non-life folio: real published files and existing controls."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/nonlife-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"/non-life/","directory":"/non-life/chapters/",
       "concept":"/non-life/models/frequency/","formulas":"/non-life/models/frequency/formulas/",
       "practice":"/non-life/models/frequency/practice/","lab":"/non-life/models/frequency/lab/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname!="learn.light-year.space":
        return r.abort()
    path=url.path
    if path.startswith("/non-life/"): path="/learn"+path
    if path.endswith("/"): path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file(): return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def assert_layout(page,name,lang,width):
    assert page.locator("html").get_attribute("lang")==lang
    assert page.locator("h1").is_visible()
    assert page.locator(".course-nav a").count()==5
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
    assert page.evaluate("getComputedStyle(document.body,'::before').position")== "fixed"
    assert page.locator('link[href="/learn/non-life/course.css?v=4"]').count()==1
    if name=="overview":
        assert page.locator(".unit-card").count()==4
        assert page.locator(".unit-card .note").first.is_visible()
    if name=="directory": assert page.locator(".module-row:visible").count()==12
    if name in ("concept","formulas","practice"):
        assert page.locator(".lesson-path a").count()==4
    if name in ("formulas","practice"):
        assert page.locator(".katex").count()>0
        assert page.locator(".lesson-path a").count()==4
        assert page.locator(".katex-mathml math").count()==page.locator(".katex").count()
        assert page.locator(".equation").evaluate_all("""els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')""")
    if name=="practice": assert page.locator(".practice-card").count()==3
    if name=="lab": assert page.locator("#graph-lambda svg").is_visible()
def run():
    assert len(list((ROOT/"learn/non-life").rglob("index.html")))==54
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                height=900 if width>=820 else 844
                ctx=browser.new_context(viewport={"width":width,"height":height},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert_layout(page,name,lang,width)
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"nonlife-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="directory":
                        page.locator("#search").fill("107")
                        assert page.locator(".module-row:visible").count()==1
                        assert page.locator("#bayes").is_visible()
                        page.locator("#search").fill("")
                        assert page.locator(".module-row:visible").count()==12
                        page.locator("#frequency input.done-check").check()
                        assert "1 / 12" in page.locator("#count").inner_text()
                        page.locator("#reset").click()
                        assert "0 / 12" in page.locator("#count").inner_text()
                    elif name=="formulas" and width in (390,820,1440):
                        page.locator(".equation").first.scroll_into_view_if_needed()
                        page.screenshot(path=str(OUT/f"nonlife-formula-detail-{lang}-{width}.png"),animations="disabled")
                    elif name=="practice":
                        page.locator(".practice-card summary").first.click()
                        assert page.locator(".practice-card details[open] .solution-body").first.is_visible()
                        assert page.locator(".practice-card details[open] output").first.inner_text().strip()
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                        if width in (390,820,1440):
                            page.locator(".practice-card details[open] .solution-body").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"nonlife-solution-{lang}-{width}.png"),animations="disabled")
                    elif name=="lab":
                        before=page.locator("#chart-lambda-out").inner_text()
                        page.locator("#chart-lambda").press("ArrowRight")
                        assert page.locator("#chart-lambda-out").inner_text()!=before
                        assert page.locator("#graph-lambda svg").is_visible()
                # Actual shared language control and route from overview through chapter.
                page.goto(HOST+PAGES["overview"])
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator(".course-nav a").nth(1).click()
                page.wait_for_url("**/non-life/chapters/")
                page.locator("#frequency .module-title").click()
                page.wait_for_url("**/non-life/models/frequency/")
                page.locator(".lesson-path a").nth(1).click()
                page.wait_for_url("**/non-life/models/frequency/formulas/")
                assert page.locator(".equation").count()>0
                ctx.close()
        browser.close()
    print("54-file family; 72 actual bilingual viewport page checks, local progress/search, language and navigation, static KaTeX and interactive chart/solution verified.")
if __name__=="__main__":run()
