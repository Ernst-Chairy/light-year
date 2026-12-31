"""Validate every existing Power BI lesson, DAX source and slicer at bilingual viewport sizes."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes,zipfile,json,html,re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/powerbi-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","model":"model/","measures":"measures/","dashboard":"dashboard/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith("/power-bi/"):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    archive=ROOT/"learn/power-bi/files/powerbi-practice.zip"
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        expected=json.loads(z.read("expected.json"))
    src=(ROOT/"learn/power-bi/measures/index.html").read_text(encoding="utf-8")
    original=[html.unescape(x) for x in re.findall(r'<pre class="formula"[^>]*><code>(.*?)</code></pre>',src,re.S)]
    assert len(original)==8
    pages=list((ROOT/"learn/power-bi").rglob("index.html"))
    assert len(pages)==4
    assert all('/learn/power-bi/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/power-bi/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("header nav a").count()==4
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"powerbi-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":
                        assert page.locator(".route-card").count()==3
                        assert page.locator(".sql-facts strong").all_text_contents()==["48000","31000","3"]
                        if width==390:
                            with page.expect_download() as info:page.locator('a[download]').click()
                            assert info.value.path().read_bytes()==archive.read_bytes()
                    elif name=="model":
                        assert page.locator(".bi-model").is_visible()
                        page.locator("details summary").click()
                        assert page.locator("details strong").all_inner_texts()==["5","7","59000"]
                        if width in (390,820,1440):
                            page.locator(".bi-model").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"powerbi-model-detail-{lang}-{width}.png"),animations="disabled")
                    elif name=="measures":
                        panes=page.locator("pre.formula")
                        assert panes.count()==8
                        assert panes.locator("code").all_text_contents()==original
                        assert panes.evaluate_all("""els=>els.every(e=>getComputedStyle(e).whiteSpace==='pre' && getComputedStyle(e.querySelector('code')).whiteSpace==='pre' && e.getBoundingClientRect().right<=innerWidth+1)""")
                        if width<=390:
                            assert panes.evaluate_all("""els=>els.some(e=>e.scrollWidth>e.clientWidth+1)""")
                            assert panes.nth(6).evaluate("""e=>{e.scrollLeft=e.scrollWidth;return e.scrollLeft>0}""")
                            panes.nth(6).evaluate("e=>e.scrollLeft=0")
                        if width in (390,820,1440):
                            panes.last.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"powerbi-dax-{lang}-{width}.png"),animations="disabled")
                    elif name=="dashboard":
                        assert page.locator(".bi-chart").is_visible()
                        for state,values in expected.items():
                            page.locator("#status").select_option(state)
                            for key in ("budget","actual","forecast","delayed","done"):
                                assert page.locator("#"+key).inner_text()==f"{values[key]:,}"
                            assert page.locator("#ratio").inner_text()==f"{100*values['spend_ratio']:.1f}%"
                            assert page.locator("#evidence tr").count()==values["tasks"]
                            assert page.locator("#evidence .delayed-row").count()==values["delayed"]
                            assert page.locator("#bars .bi-task").count()==values["tasks"]
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                            if width in (390,820,1440) and state=="pending":
                                page.screenshot(path=str(OUT/f"powerbi-pending-{lang}-{width}.png"),animations="disabled")
                                page.locator(".bi-chart").scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"powerbi-chart-{lang}-{width}.png"),animations="disabled")
                                page.locator(".table-wrap").scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"powerbi-evidence-{lang}-{width}.png"),animations="disabled")
                        page.locator("#status").select_option("pending")
                        page.locator("#language").click()
                        assert page.locator("#status").input_value()=="pending"
                        assert page.locator("#forecast").inner_text()=="11,000"
                        page.locator("#language").click()
                        page.locator("#status").select_option("all")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/power-bi/")
                page.locator(".route-card a").first.click()
                page.wait_for_url("**/power-bi/model/")
                assert page.locator(".bi-model").is_visible()
                page.locator('.excel-pager a[href$="measures/"]').click()
                page.wait_for_url("**/power-bi/measures/")
                assert page.locator("pre.formula").count()==8
                ctx.close()
        browser.close()
    print("48 bilingual responsive page checks; all eight original DAX texts/indentation, real archive download, model reconciliation and all four actual dashboard filters with verified data.")
if __name__=="__main__":run()
