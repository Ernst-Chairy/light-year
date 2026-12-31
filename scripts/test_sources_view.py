"""Check original astronomical resource register and editorial record."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/sources-views"); OUT.mkdir(exist_ok=True)
HOST="https://universe.light-year.space"
PAGES={"directory":""}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("universe.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith(("/planets/","/worlds/","/spaceflight/","/settlement/","/scale/","/sources/")):path="/universe"+path
    if path=="/":path="/universe/"
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    assert len(list((ROOT/"universe/sources").rglob("index.html")))==1
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/sources/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator(".site-nav a").count()==6
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--source-paper').trim()==='#e1e8f4'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"universe/sources"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"sources-{name}-{lang}-{width}.png"),animations="disabled")
                    assert page.locator(".source-list a").count()==13
                    assert page.locator(".source-list a").evaluate_all("es=>es.every(e=>e.target==='_blank'&&e.rel.includes('noopener')&&e.rel.includes('noreferrer'))")
                    assert page.locator(".source-list a").evaluate_all("es=>es.every(e=>e.getBoundingClientRect().height>=44&&e.scrollWidth<=e.clientWidth+1)")
                    assert page.locator(".atlas-log p strong").all_text_contents()==["2026-12-30 · v2.3","2026-12-30 · v2.2","2026-12-29 · v2.1","2026-12-29 · v2","2026-12-29 · v1"]
                    assert "2026-12-29" in page.locator("#sources .note").inner_text()
                    if width in (390,820,1440):
                        page.locator(".atlas-log").scroll_into_view_if_needed()
                        page.screenshot(path=str(OUT/f"sources-log-{lang}-{width}.png"),animations="disabled")
                    if width==390:
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr("en" if lang=="zh-CN" else "zh-CN"))
                        assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        page.locator('.atlas-log a[href$="/worlds/sun-weather/"]').click()
                        assert page.url.endswith("/worlds/sun-weather/")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--source-paper').trim()")
                if width==390:
                    for excluded in ("","planets/","worlds/","spaceflight/","settlement/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--source-paper').trim()")
                ctx.close()
        browser.close()
    print("Sources: 12 bilingual viewport combinations, 13 original reference URLs, 5 editorial records, original language and chapter navigation.")
if __name__=="__main__":run()
