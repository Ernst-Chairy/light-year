"""Verify Career's original pathways, synthetic cases and ephemeral evidence checklist."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/desk-views"); OUT.mkdir(exist_ok=True)
HOST="https://career.light-year.space"
PAGES={"project":"paths/project/","management":"paths/management/","bi":"paths/bi/","finance":"paths/finance/","margin":"cases/margin/","rollout":"cases/rollout/","evidence":"evidence/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("career.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith(("/paths/","/cases/","/jobs/","/evidence/","/files/")):path="/career"+path
    if path=="/":path="/career/"
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--desk-paper').trim()==='#eadfcb'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"career"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"desk-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="evidence":
                        assert page.locator("#count").inner_text()=="0 / 4"
                        assert page.locator("#checks input").count()==4
                        for route_name in ("project","management","bi","finance"):
                            page.locator("#track").select_option(route_name)
                            assert page.locator("#checks input").count()==4
                            page.locator("#checks input").nth(0).check()
                            assert page.locator("#count").inner_text()=="1 / 4"
                            assert page.locator("#progress").evaluate("e=>e.value===1 && e.max===4")
                        if width in (390,820,1440):
                            page.locator(".lab-work").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"desk-evidence-checked-{lang}-{width}.png"),animations="disabled")
                        page.locator("#track").select_option("project")
                        assert page.locator("#count").inner_text()=="1 / 4"
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                        assert page.locator("#count").inner_text()=="1 / 4"
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        page.locator("#clear").click()
                        assert page.locator("#count").inner_text()=="0 / 4"
                        assert page.locator("#checks input:checked").count()==0
                        page.locator("#checks input").first.check()
                        page.reload(wait_until="domcontentloaded")
                        assert page.locator("#count").inner_text()=="0 / 4"
                    else:
                        h2=re.findall(r'<h2\s+data-en="([^"]+)">(.*?)</h2>',source,re.S)
                        assert page.locator(".lesson h2").all_text_contents()==[html.unescape(x[0 if lang=="en" else 1]) for x in h2]
                        if width==390:
                            for link in page.locator("a[download]").all():
                                path=link.get_attribute("href")
                                with page.expect_download() as info:link.click()
                                assert info.value.path().read_bytes()==(ROOT/path.lstrip("/")).read_bytes(),path
                        if name in ("margin","rollout"):
                            sheet=page.locator(".sheet")
                            expected_rows=4 if name=="margin" else 5
                            assert page.locator(".sheet tbody tr").count()==expected_rows
                            assert page.locator(".sheet tbody td").all_text_contents()==[html.unescape(v) for v in re.findall(r'<td>(.*?)</td>',source,re.S)]
                            assert sheet.evaluate("e=>getComputedStyle(e).overflowX==='auto' && e.getBoundingClientRect().right<=innerWidth+1")
                            if name=="margin" and width<=430:
                                assert sheet.evaluate("e=>e.scrollWidth>e.clientWidth")
                                assert sheet.evaluate("e=>{e.scrollLeft=e.scrollWidth;return e.scrollLeft>0}")
                                sheet.evaluate("e=>e.scrollLeft=0")
                            if width in (390,820,1440):
                                sheet.scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"desk-{name}-table-{lang}-{width}.png"),animations="disabled")
                            if name=="margin":
                                selector="#price";output="#margin-result";expected={"95":["21,000","5,100","24.29%","0"],"98":["21,360","5,460","25.56%","360"],"100":["21,600","5,700","26.39%","600"]};default="95";selected="98"
                            else:
                                selector="#recovery";output="#rollout-result";expected={"hold":["12","48,000","7,000","8,000","56,000"],"vendor":["10","54,000","1,000","0","54,000"],"training":["12","50,000","5,000","8,000","58,000"]};default="hold";selected="vendor"
                            for v,numbers in expected.items():
                                page.locator(selector).select_option(v)
                                result=page.locator(output).inner_text()
                                assert all(n in result for n in numbers),(v,result,numbers)
                            page.locator(selector).select_option(selected)
                            result=page.locator(output).inner_text()
                            if width in (390,820,1440):
                                page.locator(".lab-form").scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"desk-{name}-decision-{lang}-{width}.png"),animations="disabled")
                            page.locator(".lab-form button[type=reset]").click()
                            assert page.locator(selector).input_value()==default
                            page.wait_for_function("([sel,vals])=>vals.every(v=>document.querySelector(sel).textContent.includes(v))",arg=[output,expected[default]])
                        elif width==390:
                            a=page.locator(".reader .lesson a.step-link").first
                            target=a.get_attribute("href")
                            a.click()
                            assert page.url.endswith(target.replace("/career",""))
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                if width==390:
                    for unaffected in ("","jobs/","jobs/briefings/"):
                        page.goto(HOST+"/"+unaffected,wait_until="domcontentloaded")
                        assert page.evaluate("!getComputedStyle(document.body).getPropertyValue('--desk-paper').trim()")
                ctx.close()
        browser.close()
    print("Career inner desk: 84 bilingual page/viewport combinations, six original downloads, unchanged data and all simulated decisions, local-only checklists.")
if __name__=="__main__":run()
