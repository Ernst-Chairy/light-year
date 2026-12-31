"""Verify the existing Japanese course family in actual browser viewports."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/japanese-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","directory":"lessons/","greetings":"lessons/greetings/","kana":"kana/","particles":"lessons/particles/","schedule":"lessons/daily-schedule/","quiz":"practice/","grammar":"practice/grammar/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):
        return r.abort()
    path=url.path
    if path.startswith("/japanese/"):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    pages=list((ROOT/"learn/japanese").rglob("index.html"))
    assert len(pages)==12, len(pages)
    assert all('/learn/japanese/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/japanese/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("header nav a").count()==5
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"japanese-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":assert page.locator(".jp-directory-card").count()==4
                    if name=="directory":assert page.locator(".jp-directory-card").count()==6
                    if name=="greetings":
                        assert page.locator(".phrase-grid > div").count()==4
                        page.locator(".dialogue summary").click()
                        assert page.locator(".dialogue details[open] p").is_visible()
                        assert page.locator('a[href*="irodori.jpf.go.jp"]').count()==1
                        if width in (390,820,1440):
                            page.locator(".dialogue details").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"japanese-dialogue-{lang}-{width}.png"),animations="disabled")
                    if name=="kana":
                        assert "あ" in page.locator("#kana-grid").inner_text()
                        page.locator("#kana-kata").click()
                        assert "ア" in page.locator("#kana-grid").inner_text()
                        page.locator("#kana-romaji").click()
                        assert page.locator("#kana-grid.hide-romaji").count()==1
                    if name in ("quiz","grammar"):
                        assert page.locator(".answers button").count()>0
                        page.locator(".answers button").first.click()
                        assert page.locator(".answers button.correct").count()==1
                        assert page.locator("#quiz-next").is_enabled()
                        page.locator("#quiz-next").click()
                        assert page.locator("#quiz-prev").is_enabled()
                        page.locator("#quiz-restart").click()
                        assert not page.locator("#quiz-prev").is_enabled()
                    if name=="schedule":
                        assert page.locator("#sch-play").is_visible()
                        assert page.locator("#sch-speed option").count()>=2
                        page.locator("#sch-speed").select_option(index=1)
                        page.locator("#sch-reveal").click()
                        assert page.locator("#sch-transcript").is_visible()
                        page.locator(".schedule-options button").first.click()
                        assert page.locator("#sch-next").is_enabled()
                        page.locator("#sch-next").click()
                        assert page.locator("#sch-next").is_disabled()
                        page.locator("#sch-reset").click()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/japanese/")
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator("header nav a").nth(2).click()
                page.wait_for_url("**/japanese/lessons/")
                page.locator(".jp-directory-card").first.click()
                page.wait_for_url("**/japanese/lessons/greetings/")
                assert page.locator(".phrase-grid").is_visible()
                ctx.close()
        browser.close()
    print("96 responsive bilingual routes, existing kana controls, original dialogues and quiz/schedule progression, audio controls and native navigation verified.")
if __name__=="__main__":run()
