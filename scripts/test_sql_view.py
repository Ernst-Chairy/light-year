"""Bilingual SQL folio screenshot and existing interactions in a real browser."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, subprocess, sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/sql-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","basics":"basics/","joins":"joins/","analysis":"analysis/"}
COUNTS={"basics":5,"joins":5,"analysis":6}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith("/sql/"):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    subprocess.run([sys.executable,str(ROOT/"scripts/test_sql_runner.py")],check=True)
    pages=list((ROOT/"learn/sql").rglob("index.html"))
    assert len(pages)==4
    assert all('/learn/sql/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/sql/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("header nav a").count()==4
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"sql-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":
                        assert page.locator(".route-card").count()==3
                        assert page.locator(".sql-schema>div").count()==6
                        assert page.locator(".sql-facts strong").all_text_contents()==["6","16","3"]
                    else:
                        assert page.locator(".query-sheet").count()==COUNTS[name]
                        for detail in page.locator(".query-sheet details").all():
                            detail.locator("summary").click()
                            assert detail.locator("pre code").is_visible()
                            assert detail.locator(".table-wrap").is_visible()
                            assert detail.locator(".formula,.table-wrap").evaluate_all("""els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')""")
                        first=page.locator(".query-sheet details").first
                        first.locator(".copy-sql").click()
                        page.wait_for_function("!!document.querySelector('.copy-feedback').dataset.state")
                        assert first.locator(".copy-feedback").get_attribute("data-state") in ("copied","manual")
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                        if width in (390,820,1440):
                            first.locator(".formula").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"sql-{name}-query-{lang}-{width}.png"),animations="disabled")
                            first.locator(".table-wrap").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"sql-{name}-result-{lang}-{width}.png"),animations="disabled")
                        if name=="basics":
                            assert page.locator("#read tbody tr").count()==5
                            assert "0" in page.locator("#self-overdue .result-count").inner_text()
                        elif name=="joins":
                            assert page.locator("#fanout tbody tr").inner_text().split()==["7","59000"]
                            assert page.locator("#left tbody tr").count()==5
                        elif name=="analysis":
                            assert page.locator("#reconcile tbody tr").inner_text().split()==["48000","31000","17000","48000","7000"]
                            assert page.locator("#running tbody tr").last.inner_text().split()==["5","2000","31000"]
                    if width==390 and name in ("overview","analysis"):
                        names=("rollout.sql","run_sql.py") if name=="overview" else ("answers.sql",)
                        for suffix in names:
                            with page.expect_download() as info:
                                page.locator(f'a[download][href$="{suffix}"]').click()
                            download=info.value
                            assert download.suggested_filename==suffix
                            assert download.path().read_bytes()==(ROOT/"learn/sql/files"/suffix).read_bytes()
                page.goto(HOST+"/sql/")
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator(".route-card a").first.click()
                page.wait_for_url("**/sql/basics/")
                assert page.locator(".query-sheet").count()==5
                page.locator('.excel-pager a[href$="joins/"]').click()
                page.wait_for_url("**/sql/joins/")
                assert page.locator(".query-sheet").count()==5
                ctx.close()
        browser.close()
    print("48 actual bilingual page checks; all 16 result disclosures, copy feedback, three byte-identical downloads, original SQLite read-only runner and language/navigation verified.")
if __name__=="__main__":run()
