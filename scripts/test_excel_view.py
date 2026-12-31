"""Real browser checks for the existing Excel learning guide."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, zipfile, csv
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/excel-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","cleaning":"cleaning/","analysis":"analysis/","resources":"resources/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith("/excel/"):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    pages=list((ROOT/"learn/excel").rglob("index.html"))
    assert len(pages)==4
    assert all('/learn/excel/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/excel/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("header nav a").count()==3
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"excel-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":
                        assert page.locator(".route-card").count()==2
                        page.locator("details summary").first.click()
                        assert page.locator('details[open] a[download]').is_visible()
                        if width==390:
                            for suffix in ("commercial-excel-practice.xlsx","commercial-excel-reference.xlsx","orders.csv"):
                                with page.expect_download() as info:
                                    page.locator(f'a[download][href$="{suffix}"]').first.click()
                                download=info.value
                                assert download.suggested_filename==suffix
                                if suffix.endswith(".xlsx"):
                                    with zipfile.ZipFile(download.path()) as z:
                                        assert "xl/workbook.xml" in z.namelist()
                                        assert len([n for n in z.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")])==9
                                else:
                                    with open(download.path(),encoding="utf-8-sig",newline="") as f:assert len(list(csv.reader(f)))==14
                    if name in ("cleaning","analysis"):
                        assert page.locator(".formula").count()>=3
                        assert page.locator(".table-wrap").count()>=1
                        assert page.locator(".formula,.table-wrap").evaluate_all("""els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')""")
                        page.locator("details summary").first.click()
                        assert page.locator("details[open]").count()>=1
                        if width in (390,820,1440):
                            page.locator(".formula").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"excel-{name}-formula-{lang}-{width}.png"),animations="disabled")
                            page.locator(".table-wrap").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"excel-{name}-table-{lang}-{width}.png"),animations="disabled")
                            page.locator("details[open]").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"excel-{name}-answer-{lang}-{width}.png"),animations="disabled")
                    if name=="analysis":
                        assert page.locator(".bar-row").count()==2
                        assert page.locator(".bar-row strong").evaluate_all("""els=>els.every(e=>getComputedStyle(e).whiteSpace==='nowrap')""")
                    if name=="resources":
                        assert page.locator(".study-room").count()>=1
                        page.locator("details summary").first.click()
                        assert page.locator("details[open]").count()>=1
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/excel/")
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator(".route-card a").first.click()
                page.wait_for_url("**/excel/cleaning/")
                assert page.locator(".formula").count()>=3
                page.locator("header nav a").nth(2).click()
                page.wait_for_url("**/excel/analysis/")
                page.locator("details").filter(has=page.locator(".margin-visual")).locator("summary").click()
                assert page.locator(".margin-visual").is_visible()
                ctx.close()
        browser.close()
    print("48 responsive bilingual page checks; original Excel formulas and tables, disclosure, local XLSX and CSV downloads, language and navigation verified.")
if __name__=="__main__":run()
