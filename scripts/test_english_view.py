"""Exercise the existing English course in real browser viewports; no content changes."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/english-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","directory":"lessons/","introduction":"lessons/introduction/","opinion":"lessons/opinion/","update":"lessons/project-update/","data":"lessons/data-brief/","quiz":"practice/","roadmap":"roadmap/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):
        return r.abort()
    path=url.path
    if path.startswith("/english/"):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    pages=list((ROOT/"learn/english").rglob("index.html"))
    assert len(pages)==8
    assert all('/learn/english/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/english/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("header nav a").count()==4
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"english-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":assert page.locator(".en-directory-card").count()==3
                    if name=="directory":assert page.locator(".en-directory-card").count()==4
                    if name in ("introduction","opinion","update","data"):
                        assert page.locator(".phrase-grid > div").count()==3
                        assert page.locator(".phrase-grid p[lang=en]").count()==3
                        page.locator(".task summary").click()
                        assert page.locator(".task details[open] p[lang=en]").is_visible()
                        if name=="introduction" and width in (390,820,1440):
                            page.locator(".task details").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"english-sample-{lang}-{width}.png"),animations="disabled")
                    if name=="data":
                        assert page.locator(".en-example tbody tr").count()==3
                        assert "120,000" in page.locator(".en-example table").inner_text()
                        assert page.locator(".en-check details").count()==3
                        page.locator(".en-check summary").nth(1).click()
                        assert "five percentage points" in page.locator(".en-check details[open] p[lang=en]").inner_text()
                        if width in (390,820,1440):
                            page.locator(".en-check details[open]").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"english-wording-{lang}-{width}.png"),animations="disabled")
                    if name=="quiz":
                        assert page.locator(".answers button").count()==4
                        page.locator(".answers button").first.click()
                        assert page.locator(".answers button.correct").count()==1
                        assert page.locator("#quiz-next").is_enabled()
                        page.locator("#quiz-next").click()
                        assert page.locator("#quiz-prev").is_enabled()
                        page.reload()
                        assert page.locator("#quiz-prev").is_enabled()
                        page.locator("#quiz-restart").click()
                        assert not page.locator("#quiz-prev").is_enabled()
                    if name=="roadmap":
                        assert page.locator('a[href*="learnenglish.britishcouncil.org"]').count()==1
                        assert page.locator('a[href*="ets.org"]').count()>=3
                        assert page.locator('a[href*="ielts.org"]').count()==1
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/english/")
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator("header nav a").nth(1).click()
                page.wait_for_url("**/english/lessons/")
                page.locator(".en-directory-card").first.click()
                page.wait_for_url("**/english/lessons/introduction/")
                assert page.locator(".phrase-grid").is_visible()
                ctx.close()
        browser.close()
    print("96 responsive bilingual checks; original lessons, samples, data exercise, quiz persistence, external resource links, and native navigation verified.")
if __name__=="__main__":run()
