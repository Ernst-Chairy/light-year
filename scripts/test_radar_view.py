"""Verify the original public job register, controls and briefs at bilingual viewport sizes."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/radar-views"); OUT.mkdir(exist_ok=True)
HOST="https://career.light-year.space"
PAGES={"radar":"jobs/","briefings":"jobs/briefings/","edition1":"jobs/briefings/2026-12-29/","edition2":"jobs/briefings/2026-12-30/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("career.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith("/jobs/") or path.startswith("/evidence/"):path="/career"+path
    if path=="/":path="/career/"
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    pages=list((ROOT/"career/jobs").rglob("index.html"))
    assert len(pages)==4
    assert all('/career/jobs/jobs.css' in f.read_text() for f in pages)
    original=(ROOT/"career/jobs/index.html").read_text(encoding="utf-8")
    ids=re.findall(r'<article id="([^"]+)" class="job-card"', original)
    assert len(ids)==len(set(ids))==54
    job_hrefs=[html.unescape(x) for x in re.findall(r'<a href="([^"]+)" data-en="(?:Employer listing / portal|Source / campaign notice)',original)]
    assert len(job_hrefs)==108
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("header nav a").count()==4
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"radar-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="radar":
                        assert page.locator(".job-card").count()==54
                        assert set(page.locator(".job-card").evaluate_all("els=>els.map(e=>e.id)"))==set(ids)
                        actual=page.locator(".job-actions a").evaluate_all("els=>els.map(e=>e.getAttribute('href'))")
                        assert sorted(actual)==sorted(job_hrefs)
                        assert page.locator("#job-search").input_value()==""
                        assert page.locator("#job-cat").input_value()=="all"
                        assert page.locator("#job-state").input_value()=="current"
                        assert page.locator("#job-order").input_value()=="deadline"
                        assert page.locator(".job-card:not([hidden])").count()==page.locator('.job-card:not([data-effective="closed"])').count()
                        order=page.locator(".job-card").evaluate_all("es=>es.map(e=>(e.dataset.deadline||'9999')+'|'+e.id)")
                        assert order==sorted(order)
                        if width in (390,820,1440):
                            page.locator(".job-card:not([hidden])").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"radar-record-{lang}-{width}.png"),animations="disabled")
                        page.locator("#job-state").select_option("all")
                        assert page.locator(".job-card:not([hidden])").count()==54
                        page.locator("#job-cat").select_option("overseas")
                        assert page.locator(".job-card:not([hidden])").count()==page.locator(".job-card[data-cat=overseas]").count()
                        assert page.locator(".job-card:not([hidden])").evaluate_all("es=>es.every(e=>e.dataset.cat==='overseas')")
                        page.locator("#job-cat").select_option("all")
                        page.locator("#job-order").select_option("recent")
                        checks=page.locator(".job-card").evaluate_all("es=>es.map(e=>e.dataset.checked)")
                        assert checks==sorted(checks,reverse=True)
                        for status in ("open","verify","closed"):
                            page.locator("#job-state").select_option(status)
                            assert page.locator(".job-card:not([hidden])").count()==page.locator(f".job-card[data-effective={status}]").count()
                        page.locator("#job-state").select_option("all")
                        page.locator("#job-search").fill("Roborock" if lang=="en" else "石头科技")
                        assert page.locator(".job-card:not([hidden])").count()==1
                        assert page.locator("#roborock-latam-gtm-2027").is_visible()
                        if width in (390,820,1440):
                            page.locator("#roborock-latam-gtm-2027").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"radar-filtered-{lang}-{width}.png"),animations="disabled")
                        page.locator("#job-search").fill("zz-nonmatching-test-zz")
                        assert page.locator("#job-empty").is_visible()
                        page.locator("#reset-jobs").click()
                        assert page.locator("#job-search").input_value()==""
                        assert page.locator("#job-cat").input_value()=="all"
                        assert page.locator("#job-state").input_value()=="current"
                        assert page.locator("#job-order").input_value()=="deadline"
                        assert page.locator("#job-search").evaluate("e=>document.activeElement===e")
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                        if width==390:
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                            assert page.locator(".job-card").count()==54
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    else:
                        f=ROOT/"career"/path/"index.html"
                        src=f.read_text(encoding="utf-8")
                        source_href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',src)]
                        actual_href=page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")
                        assert actual_href==source_href,(name,lang,width,actual_href,source_href)
                        if name=="briefings":
                            assert page.locator(".reader .resource-pair a").count()==2
                            if width==390:
                                page.locator(".reader .resource-pair a").first.click()
                                assert page.url.endswith("/jobs/briefings/2026-12-30/")
                        else:
                            headings=re.findall(r'<h2 data-en="([^"]+)">(.*?)</h2>',src,re.S)
                            assert len(headings)>=4
                            assert page.locator(".lesson h2").all_text_contents()==[html.unescape(x[0 if lang=="en" else 1]) for x in headings]
                            if width in (390,820,1440):
                                page.locator(".lesson").first.scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"radar-{name}-text-{lang}-{width}.png"),animations="disabled")
                ctx.close()
        browser.close()
    print("Career job radar: 48 actual viewport/page combinations; 54 original public records, 108 source links, all filters/sort/reset/language and original briefs verified.")
if __name__=="__main__":run()
