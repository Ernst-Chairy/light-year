"""Verify original project-delivery lessons and all scenario figures at bilingual viewport sizes."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/pm-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","planning":"planning/","control":"control/"}
EXPECTED={"baseline":(["9","0","48,000","7,000","0","48,000"],"2–6",9,3),
          "hold":(["12","2","48,000","7,000","8,000","56,000"],"2–9",12,3),
          "vendor":(["10","0","54,000","1,000","0","54,000"],"2–7",10,3),
          "training":(["12","2","50,000","5,000","8,000","58,000"],"2–9",12,1)}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith("/project-management/"):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    pages=list((ROOT/"learn/project-management").rglob("index.html"))
    assert len(pages)==3
    assert all('/learn/project-management/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/project-management/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("header nav a").count()==3
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"pm-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":
                        assert page.locator(".route-card").count()==2
                        assert page.locator(".pm-facts strong").all_text_contents()==["10","55,000","4,000"]
                        if width==390:
                            for suffix in ("tasks.csv","budget.csv","expenses.csv","risks.csv"):
                                with page.expect_download() as info:
                                    page.locator(f'a[download][href$="{suffix}"]').click()
                                assert info.value.path().read_bytes()==(ROOT/"pm-src"/suffix).read_bytes()
                    else:
                        assert page.locator("details").count()==3
                        for detail in page.locator("details").all():detail.locator("summary").click()
                        assert page.locator("details[open]").count()==3
                        src=(ROOT/"learn/project-management"/path/"index.html").read_text(encoding="utf-8")
                        original=[html.unescape(x) for x in re.findall(r'<pre class="formula"[^>]*><code>(.*?)</code></pre>',src,re.S)]
                        assert len(original)==2
                        assert page.locator("pre.formula code").all_text_contents()==original
                        assert page.locator("pre.formula").evaluate_all("""els=>els.every(e=>getComputedStyle(e).whiteSpace==='pre' && getComputedStyle(e.querySelector('code')).whiteSpace==='pre' && e.getBoundingClientRect().right<=innerWidth+1)""")
                        assert page.locator(".table-wrap").evaluate_all("""els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')""")
                        gantt=page.locator(".gantt-wrap")
                        assert gantt.is_visible()
                        if width<=390:
                            assert page.locator(".gantt-scroll-hint").is_visible()
                            assert gantt.evaluate("e=>e.scrollWidth>e.clientWidth")
                            assert gantt.evaluate("""e=>{e.scrollLeft=e.scrollWidth;return e.scrollLeft>0}""")
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                            gantt.evaluate("e=>e.scrollLeft=0")
                        if width in (390,820,1440):
                            page.locator("pre.formula").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"pm-{name}-formula-{lang}-{width}.png"),animations="disabled")
                            page.locator(".table-wrap").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"pm-{name}-table-{lang}-{width}.png"),animations="disabled")
                            gantt.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"pm-{name}-gantt-{lang}-{width}.png"),animations="disabled")
                        if name=="planning":
                            assert page.locator(".wbs-branch").count()==3
                            assert page.locator(".gantt-cell.critical").count()==9
                            assert page.locator(".gantt-cell.scheduled").count()==3
                            assert page.locator('[data-interval="B"]').inner_text()=="2–6"
                            if width in (390,820,1440):
                                page.locator(".wbs").scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"pm-wbs-{lang}-{width}.png"),animations="disabled")
                        else:
                            selector=page.locator("#pm-scenario")
                            keys=("finish","late","direct","headroom","loss","total")
                            for k,(vals,interval,crit,other) in EXPECTED.items():
                                selector.select_option(k)
                                assert [page.locator("#metric-"+x).inner_text() for x in keys]==vals
                                assert page.locator('[data-interval="B"]').inner_text()==interval
                                assert page.locator(".gantt-cell.critical").count()==crit
                                assert page.locator(".gantt-cell.scheduled").count()==other
                                if width in (390,820,1440) and k=="vendor":
                                    page.locator(".scenario-metrics").scroll_into_view_if_needed()
                                    page.screenshot(path=str(OUT/f"pm-vendor-{lang}-{width}.png"),animations="disabled")
                                    gantt.scroll_into_view_if_needed()
                                    page.screenshot(path=str(OUT/f"pm-vendor-gantt-{lang}-{width}.png"),animations="disabled")
                            selector.select_option("vendor")
                            page.locator("#language").click()
                            assert page.locator("html").get_attribute("lang")!=lang
                            assert selector.input_value()=="vendor" and page.locator("#metric-total").inner_text()=="54,000"
                            page.locator("#language").click()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/project-management/")
                page.locator(".route-card a").first.click()
                page.wait_for_url("**/project-management/planning/")
                assert page.locator(".wbs").is_visible()
                page.locator('.excel-pager a[href$="control/"]').click()
                page.wait_for_url("**/project-management/control/")
                assert page.locator("#pm-scenario").is_visible()
                ctx.close()
        browser.close()
    print("36 bilingual responsive page checks, original four downloads, all WBS/Gantt rows, exact formulas and four decision scenarios verified.")
if __name__=="__main__":run()
