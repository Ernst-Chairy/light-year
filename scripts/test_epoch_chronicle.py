"""Check all historical chronology records, bilingual search, filters and source navigation."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html, math
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/chronicle-views"); OUT.mkdir(exist_ok=True)
HOST="https://epoch.light-year.space"
PAGES={"index":"","revolution":"revolution/","restoration":"restoration/","nations":"nations/","global-capital":"global-capital/","great-war":"great-war/","fragile-peace":"fragile-peace/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("epoch.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith(("/chronicle/","/dossiers/","/method/","/sources/","/zh/")):path="/epoch"+path
    if path=="/":path="/epoch/"
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/chronicle/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator(".mast nav a").count()==5
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--chron-paper').trim()==='#eee4d2'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"epoch/chronicle"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"chronicle-{name}-{lang}-{width}.png"),animations="disabled")
                    ids=re.findall(r'<article class="entry" id="([^"]+)"',source)
                    assert page.locator(".entry").evaluate_all("es=>es.map(e=>e.id)")==ids
                    assert page.locator(".date a").all_text_contents()==re.findall(r'<div class="date"><a[^>]*>([^<]+)</a>',source)
                    if name=="index":
                        assert len(ids)==66 and page.locator(".era").count()==6
                        assert page.locator(".era-btn").count()==7
                        for era in ("0","1","2","3","4","5","all"):
                            b=page.locator(f'.era-btn[data-era="{era}"]')
                            b.click()
                            expected=len(ids) if era=="all" else page.locator(f'.entry[data-era="{era}"]').count()
                            assert page.locator(".entry:not([hidden])").count()==expected
                            assert b.get_attribute("aria-pressed")=="true"
                        page.locator("#region").select_option("japan")
                        expected=page.locator('.entry[data-regions~="japan"]').count()
                        assert page.locator(".entry:not([hidden])").count()==expected
                        page.locator("#theme").select_option("economy")
                        expected=page.locator('.entry[data-regions~="japan"][data-theme="economy"]').count()
                        assert page.locator(".entry:not([hidden])").count()==expected
                        page.locator("#search").fill("1873")
                        assert page.locator(".entry:not([hidden])").evaluate_all("es=>es.map(e=>e.id)")==["e64"]
                        if width in (390,820,1440):
                            page.locator("#e64").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"chronicle-filter-{lang}-{width}.png"),animations="disabled")
                        if width==390:
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("en" if lang=="zh-CN" else "zh-CN"))
                            assert page.locator(".entry:not([hidden])").evaluate_all("es=>es.map(e=>e.id)")==["e64"]
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        page.locator("#search").fill("not-a-historical-record-xyz")
                        assert page.locator("#empty").is_visible()
                        assert page.locator(".entry:not([hidden])").count()==0
                        page.locator("#reset").click()
                        assert page.locator(".entry:not([hidden])").count()==66
                        if width==390:
                            page.locator("#e01 .entry-open a").click()
                            assert page.url.endswith("/chronicle/revolution/#e01")
                            assert page.locator("#e01 .lens").is_visible()
                    else:
                        assert page.locator(".entry .lens").count()==len(ids)
                        assert page.locator(".entry .references a").count()==len(re.findall(r'<a[^>]+target="_blank"',source))
                        if width in (390,820,1440) and name in ("revolution","global-capital"):
                            page.locator(".entry").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"chronicle-{name}-record-{lang}-{width}.png"),animations="disabled")
                        if width==390:
                            lastid=ids[-1]
                            page.locator("#"+lastid+" .date a").click()
                            assert page.url.endswith("#"+lastid)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width)
                if width==390:
                    for excluded in ("","dossiers/","method/","sources/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--chron-paper').trim()")
                ctx.close()
        browser.close()
    print("Chronicle: 84 bilingual page/viewport combinations; all 66 original indexed records and six era readers; search, era/region/theme filters, reset, native bilingual switching, dated entry deep links and source invariants.")
if __name__=="__main__":run()
