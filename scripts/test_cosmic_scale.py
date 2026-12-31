"""Check original cosmic distances, scale geometry, and light-time calculations."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html, math
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/cosmic-views"); OUT.mkdir(exist_ok=True)
HOST="https://universe.light-year.space"
PAGES={"scale":"scale/","light":"light-time/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("universe.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith(("/light-time/","/planets/","/worlds/","/spaceflight/","/settlement/","/scale/","/sources/")):path="/universe"+path
    if path=="/":path="/universe/"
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
                    page.goto(HOST+"/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator(".site-nav a").count()==(6 if name=="scale" else 4)
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--cosmic-paper').trim()==='#e2ecf8'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"universe"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"cosmic-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="scale":
                        assert page.locator(".orbit-strip a").count()==8
                        assert page.locator(".orbit-strip small").all_text_contents()==["0.387 AU","0.723 AU","1 AU","1.524 AU","5.203 AU","9.537 AU","19.19 AU","30.07 AU"]
                        assert page.locator(".orbit-strip a").evaluate_all("es=>es.every(e=>e.getBoundingClientRect().height>=44&&e.scrollWidth<=e.clientWidth+1)"),(lang,width,page.locator(".orbit-strip a").evaluate_all("es=>es.map(e=>[e.innerText,e.clientWidth,e.scrollWidth,e.clientHeight])"))
                        if width==390:
                            page.locator('#scale a[href$="/light-time/"]').click()
                            assert page.url.endswith("/light-time/")
                    else:
                        assert page.locator(".light-row").count()==6
                        assert page.locator(".light-axis span").all_text_contents()==["1 s","100 s","10,000 s","10⁶ s","10⁸ s"]
                        assert page.locator("#one-way").inner_text()=="1.28 s"
                        assert page.locator("#round-trip").inner_text()=="2.56 s"
                        c=299792.458
                        distances=[384400,54600000,149597870.7,400200000,4500000000,4.24*365.25*86400*c]
                        for i,dist in enumerate(distances):
                            row=page.locator(f'.light-row[data-index="{i}"]')
                            pos=row.locator(".light-track").evaluate("e=>parseFloat(e.style.getPropertyValue('--position'))")
                            assert abs(pos-math.log10(dist/c)/8.2*100)<1e-6
                            row.click()
                            assert row.get_attribute("aria-pressed")=="true"
                            assert page.locator("#one-way").inner_text()==row.locator(".time").inner_text()
                        assert page.locator("#distance-value").inner_text()=="≈ 4.01 × 10¹³ km"
                        assert page.locator("#one-way").inner_text()==("4.24 yr" if lang=="en" else "4.24 年")
                        assert page.locator("#round-trip").inner_text()==("8.48 yr" if lang=="en" else "8.48 年")
                        if width in (390,820,1440):
                            page.locator(".light-chart").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"cosmic-proxima-{lang}-{width}.png"),animations="disabled")
                        assert page.locator("#mars-one").inner_text()=="3 min 2 s"
                        assert page.locator("#mars-two").inner_text()=="6 min 4 s"
                        page.locator("#mars-distance").press("End")
                        assert page.locator("#mars-value").inner_text()=="400.2"
                        assert page.locator("#mars-one").inner_text()=="22 min 15 s"
                        assert page.locator("#mars-two").inner_text()=="44 min 30 s"
                        if width in (390,820,1440):
                            page.locator(".light-mars").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"cosmic-mars-{lang}-{width}.png"),animations="disabled")
                        if width==390:
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("en" if lang=="zh-CN" else "zh-CN"))
                            assert page.locator("#round-trip").inner_text()==("8.48 yr" if lang=="zh-CN" else "8.48 年")
                            assert page.locator("#mars-value").inner_text()=="400.2"
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        page.locator("#mars-distance").press("Home")
                        page.locator('.light-row[data-index="0"]').click()
                        assert page.locator("#mars-value").inner_text()=="54.6"
                        assert page.locator("#round-trip").inner_text()=="2.56 s"
                        assert page.locator("#sources li a").count()==5
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width)
                if width==390:
                    for excluded in ("","planets/","worlds/","spaceflight/","settlement/","sources/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--cosmic-paper').trim()")
                ctx.close()
        browser.close()
    print("Cosmic scale: 24 bilingual page/viewport combinations; eight source distances, six exact logarithmic points and bilingual light-time outputs, original Mars slider extremes and five source links.")
if __name__=="__main__":run()
