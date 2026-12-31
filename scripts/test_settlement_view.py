"""Check existing settlement evidence and both educational experiments."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/settlement-views"); OUT.mkdir(exist_ok=True)
HOST="https://universe.light-year.space"
PAGES={"directory":"","environments":"environments/","water":"water-loop/"}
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
    assert len(list((ROOT/"universe/settlement").rglob("index.html")))==3
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/settlement/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator(".site-nav a").count()==6
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--settle-paper').trim()==='#dcece9'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"universe/settlement"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"settlement-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="directory":
                        assert page.locator(".future").count()==4
                        assert page.locator(".evidence strong").all_text_contents()==["98%","122 g","Moon","Mars"]
                        assert page.locator(".hazards li").count()==5
                        if width==390:
                            page.locator('.atlas-quiet a[href$="/environments/"]').click()
                            assert page.url.endswith("/settlement/environments/")
                    elif name=="environments":
                        assert page.locator("#habitat-data tbody tr").count()==5
                        assert page.locator("#habitat-data tbody tr").evaluate_all("es=>es.map(e=>[e.dataset.pressure,e.dataset.gravity,e.dataset.temperature])")==[["101.3","1","15"],["","0.17","-173,127"],["0.636","0.38","-65"],["9200","0.90","464"],["146","0.14","-179"]]
                        assert page.locator(".habitat-row").count()==5
                        assert page.locator('.habitat-row[data-world="moon"] .no-data').count()==1
                        page.locator('.habitat-metric[data-metric="temperature"]').click()
                        assert page.locator('.habitat-row[data-world="moon"] .habitat-measure').inner_text()=="−173 / 127"
                        assert page.locator('.habitat-row[data-world="moon"] .habitat-range').count()==1
                        page.locator('.habitat-row[data-world="moon"] button').click()
                        assert page.locator('.habitat-detail[data-world="moon"]').is_visible()
                        assert page.locator(".habitat-detail:visible").count()==1
                        if width in (390,820,1440):
                            page.locator(".habitat-graph").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"settlement-moon-temperature-{lang}-{width}.png"),animations="disabled")
                        page.locator('.habitat-metric[data-metric="gravity"]').click()
                        assert page.locator('.habitat-row[data-world="moon"] .habitat-measure').inner_text()=="0.17"
                        if width==390:
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("en" if lang=="zh-CN" else "zh-CN"))
                            assert page.locator('.habitat-detail[data-world="moon"]').is_visible()
                            assert page.locator('.habitat-metric[data-metric="gravity"]').get_attribute("aria-pressed")=="true"
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        ref=page.locator(".habitat-reference")
                        ref.locator("summary").click()
                        assert not ref.locator("table").is_visible()
                        ref.locator("summary").click()
                        assert ref.locator("table").is_visible()
                        if width<550:assert ref.locator(".table-wrap").evaluate("e=>e.scrollWidth>e.clientWidth")
                        page.locator('.habitat-metric[data-metric="pressure"]').click()
                        page.locator('.habitat-row[data-world="mars"] button').click()
                    else:
                        assert page.locator("#water-total").inner_text()=="2,880 L"
                        assert page.locator("#water-recovered").inner_text()=="2,822.4 L"
                        assert page.locator("#water-makeup").inner_text()=="57.6 L"
                        page.locator("#water-crew").press("End")
                        page.locator("#water-days").press("End")
                        page.locator("#water-rate").select_option("94")
                        assert page.locator("#water-daily").inner_text()=="32 L/day"
                        assert page.locator("#water-total").inner_text()=="11,520 L"
                        assert page.locator("#water-recovered").inner_text()=="10,828.8 L"
                        assert page.locator("#water-makeup").inner_text()=="691.2 L"
                        assert page.locator("#water-loss-bar").evaluate("e=>e.style.width")=="6%"
                        assert page.locator("#water-data tbody tr").count()==4
                        assert page.locator(".energy-flux strong").evaluate_all("es=>es.every(e=>e.scrollWidth<=e.clientWidth+1)")
                        if width in (390,820,1440):
                            page.locator(".energy-flux").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"settlement-ledger-{lang}-{width}.png"),animations="disabled")
                            page.locator(".water-flow").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"settlement-loop-{lang}-{width}.png"),animations="disabled")
                        page.locator("#water-reset").click()
                        assert page.locator("#water-rate").input_value()=="98"
                        assert page.locator("#water-total").inner_text()=="2,880 L"
                        assert page.locator("#water-makeup").inner_text()=="57.6 L"
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width)
                if width==390:
                    for excluded in ("","planets/","worlds/","spaceflight/","sources/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--settle-paper').trim()")
                ctx.close()
        browser.close()
    print("Settlement: 36 bilingual page/viewport combinations; existing evidence records, five original environments and educational water ledger calculations/reset.")
if __name__=="__main__":run()
