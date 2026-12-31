"""Verify the original public job register, controls and briefs at bilingual viewport sizes."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html, json
from datetime import datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/radar-views"); OUT.mkdir(exist_ok=True)
HOST="https://career.light-year.space"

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
    jobs=json.loads((ROOT/"career-src/jobs.json").read_text(encoding="utf-8"))
    expected={j["id"]:j for j in jobs}
    assert jobs and len(expected)==len(jobs), "Source IDs must be unique"
    dates=sorted(p.stem for p in (ROOT/"career-src/briefings").glob("*.json"))
    assert dates and len(set(dates))==len(dates)
    pages=list((ROOT/"career/jobs").rglob("index.html"))
    expected_paths={"index.html","briefings/index.html",*(f"briefings/{day}/index.html" for day in dates)}
    assert {str(f.relative_to(ROOT/"career/jobs")) for f in pages}==expected_paths
    # Exercise both historical bookends and the most recent edition, without making
    # the mobile smoke check grow linearly as daily briefs accumulate.
    editions=sorted(set(dates[:2]+dates[-1:]))
    PAGES={"radar":"jobs/","briefings":"jobs/briefings/",**{f"edition-{d}":f"jobs/briefings/{d}/" for d in editions}}
    assert all('/career/jobs/jobs.css' in f.read_text() for f in pages)
    original=(ROOT/"career/jobs/index.html").read_text(encoding="utf-8")
    ids=re.findall(r'<article id="([^"]+)" class="job-card"', original)
    assert len(ids)==len(set(ids))==len(expected) and set(ids)==set(expected)
    job_hrefs=[html.unescape(x) for x in re.findall(r'<a href="([^"]+)" data-en="(?:Employer listing / portal|Source / campaign notice)',original)]
    assert len(job_hrefs)==2*len(expected)
    assert sorted(job_hrefs)==sorted(j[k] for j in jobs for k in ("url","evidence"))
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
                        assert page.locator(".job-card").count()==len(expected)
                        rendered=page.locator(".job-card").evaluate_all("""els=>els.map(e=>({
                            id:e.id, category:e.dataset.cat, state:e.dataset.state,
                            deadline:e.dataset.deadline, checked:e.dataset.checked,
                            effective:e.dataset.effective,
                            links:[...e.querySelectorAll('.job-actions a')].map(a=>a.getAttribute('href'))
                        }))""")
                        actual_ids=[r["id"] for r in rendered]
                        assert len(actual_ids)==len(set(actual_ids))==len(expected) and set(actual_ids)==set(expected)
                        today=datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat()
                        for record in rendered:
                            source=expected[record["id"]]
                            assert record["category"]==source["category"]
                            assert record["state"]==source["status"]
                            assert record["deadline"]==(source["deadline"] or "")
                            assert record["checked"]==source["checked"]
                            assert record["links"]==[source["url"],source["evidence"]]
                            effective="closed" if source["status"]=="closed" or (source["deadline"] and source["deadline"]<today) else source["status"]
                            assert record["effective"]==effective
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
                        assert page.locator(".job-card:not([hidden])").count()==len(expected)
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
                        term="roborock" if lang=="en" else "石头科技"
                        matches={j["id"] for j in jobs if term in " | ".join([*j["company"],*j["title"],*j["location"],*j["requirements"],*j["skills"]]).lower()}
                        actual_matches=page.locator(".job-card:not([hidden])").evaluate_all("es=>es.map(e=>e.id)")
                        assert set(actual_matches)==matches and len(actual_matches)==len(matches)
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
                            assert page.locator(".job-card").count()==len(expected)
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    else:
                        f=ROOT/"career"/path/"index.html"
                        src=f.read_text(encoding="utf-8")
                        source_href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',src)]
                        actual_href=page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")
                        assert actual_href==source_href,(name,lang,width,actual_href,source_href)
                        if name=="briefings":
                            assert page.locator(".reader .resource-pair a").count()==len(dates)
                            assert page.locator(".reader .resource-pair a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==[f"/career/jobs/briefings/{day}/" for day in reversed(dates)]
                            if width==390:
                                page.locator(".reader .resource-pair a").first.click()
                                assert page.url.endswith(f"/jobs/briefings/{dates[-1]}/")
                        else:
                            headings=re.findall(r'<h2 data-en="([^"]+)">(.*?)</h2>',src,re.S)
                            assert len(headings)>=4
                            assert page.locator(".lesson h2").all_text_contents()==[html.unescape(x[0 if lang=="en" else 1]) for x in headings]
                            if width in (390,820,1440):
                                page.locator(".lesson").first.scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"radar-{name}-text-{lang}-{width}.png"),animations="disabled")
                ctx.close()
        browser.close()
    print(f"Career job radar: {12*len(PAGES)} actual viewport/page combinations; {len(expected)} source-matched public records, {2*len(expected)} source links, all filters/sort/reset/language and briefs verified.")
if __name__=="__main__":run()
