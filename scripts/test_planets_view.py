"""Verify the original eight planet profiles and both observational experiments."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html, math
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/planet-views"); OUT.mkdir(exist_ok=True)
HOST="https://universe.light-year.space"
PLANETS=("mercury","venus","earth","mars","jupiter","saturn","uranus","neptune")
PAGES={"directory":"",**{name:name+"/" for name in PLANETS},"compare":"compare/","energy":"energy-balance/"}
PHOTO=("directory","earth","saturn","compare","energy")
EXPECTED=(4879,12104,12742,6779,139820,116460,50724,49244)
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
    assert len(list((ROOT/"universe/planets").rglob("index.html")))==11
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/planets/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator(".site-nav a").count()==6
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--planet-paper').trim()==='#dce8f6'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"universe/planets"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if name in PHOTO and width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"planet-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="directory":
                        assert page.locator("#planets-grid article").evaluate_all("es=>es.map(e=>e.id)")==list(PLANETS)
                        for group,number in (("rock",4),("gas",2),("ice",2),("all",8)):
                            page.locator(f'.planet-filter[data-filter="{group}"]').click()
                            assert page.locator("#planets-grid article:not([hidden])").count()==number
                        page.locator("#planet-search").fill("火星" if lang=="zh-CN" else "Mars")
                        assert page.locator("#planets-grid article:not([hidden])").count()==1
                        assert page.locator("#mars").is_visible()
                        page.locator("#planet-search").fill("zz-nonmatching-test")
                        assert page.locator("#planet-empty").is_visible()
                        page.locator("#planet-search").fill("")
                        assert page.locator("#planets-grid article:not([hidden])").count()==8
                        if width in (390,820,1440):
                            page.locator("#planets-grid").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-register-{lang}-{width}.png"),animations="disabled")
                        if width==390:
                            page.locator("#earth .profile-link").click()
                            assert page.url.endswith("/planets/earth/")
                    elif name in PLANETS:
                        assert page.locator(".atlas-planet-detail").get_attribute("id")==name
                        assert page.locator(".facts dd").count()==4
                        assert int(page.locator(".facts dd").first.inner_text().split(" ")[0].replace(",",""))==EXPECTED[PLANETS.index(name)]
                        assert page.locator(".deep-profile").evaluate("e=>e.open")
                        page.locator(".deep-profile summary").click()
                        assert not page.locator(".deep-profile").evaluate("e=>e.open")
                        page.locator(".deep-profile summary").click()
                        assert page.locator(".deep-profile").evaluate("e=>e.open")
                        box=page.locator(".planet-heading .orb").bounding_box()
                        assert abs(box["width"]-box["height"])<1
                        assert page.locator(".atlas-related a").count()>=2
                    elif name=="compare":
                        assert page.locator("#comparison tbody tr").count()==8
                        assert page.locator("#compare-diameter-a").inner_text()=="12,742"
                        assert page.locator("#compare-diameter-b").inner_text()=="6,779"
                        page.locator("#compare-a").select_option("jupiter")
                        page.locator("#compare-b").select_option("earth")
                        assert page.locator("#compare-diameter-a").inner_text()=="139,820"
                        assert page.locator("#compare-diameter-b").inner_text()=="12,742"
                        assert page.locator("#compare-au-a").inner_text()=="5.203"
                        assert page.locator("#compare-flux-b").inner_text()=="1"
                        a=page.locator("#compare-disk-a").bounding_box();b=page.locator("#compare-disk-b").bounding_box()
                        assert abs(b["width"]/a["width"]-12742/139820)<.004
                        assert abs(a["width"]-a["height"])<1 and abs(b["width"]-b["height"])<1
                        if width<=430:
                            sheet=page.locator("#comparison .table-wrap")
                            assert sheet.evaluate("e=>e.scrollWidth>e.clientWidth && getComputedStyle(e).overflowX==='auto'")
                            assert sheet.evaluate("e=>{e.scrollLeft=e.scrollWidth;return e.scrollLeft>0}")
                            sheet.evaluate("e=>e.scrollLeft=0")
                        if width in (390,820,1440):
                            page.locator("#compare-visual").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-compare-disks-{lang}-{width}.png"),animations="disabled")
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                        assert page.locator("#compare-diameter-a").inner_text()=="139,820"
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    else:
                        assert page.locator("#energy-data tbody tr").count()==4
                        assert page.locator(".energy-pair").count()==4
                        assert page.locator(".energy-geometry").is_visible()
                        assert page.locator(".energy-formula").count()==3
                        assert page.locator("#energy-temp").inner_text()=="255.1 K"
                        page.locator("#energy-planet").select_option("venus")
                        assert page.locator("#energy-albedo").input_value()=="0.77"
                        assert page.locator("#energy-temp").inner_text()=="226.6 K"
                        page.locator("#energy-albedo").fill("0.5")
                        temp=float(page.locator("#energy-temp").inner_text().split()[0])
                        assert abs(temp-((2601.3/4*.5)/5.670374419e-8)**.25)<.06
                        assert page.locator("#energy-reflected-bar").evaluate("e=>e.style.width")== "50%"
                        assert page.locator("#energy-absorbed-bar").evaluate("e=>e.style.width")== "50%"
                        page.locator("#energy-reset").click()
                        assert page.locator("#energy-temp").inner_text()=="226.6 K"
                        assert page.locator("#energy-albedo").input_value()=="0.77"
                        page.locator("#energy-planet").select_option("earth")
                        assert page.locator("#energy-temp").inner_text()=="255.1 K"
                        if width in (390,820,1440):
                            page.locator(".energy-lab").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-energy-lab-{lang}-{width}.png"),animations="disabled")
                            page.locator(".energy-derivation").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-energy-formulas-{lang}-{width}.png"),animations="disabled")
                            page.locator(".energy-pairs").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-energy-bars-{lang}-{width}.png"),animations="disabled")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width)
                if width==390:
                    for excluded in ("","worlds/","spaceflight/","settlement/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--planet-paper').trim()")
                ctx.close()
        browser.close()
    print("Planetary atlas: 132 native bilingual viewports; 8 original profiles, search/type filters, proportional disks and scientific energy controls preserved.")
if __name__=="__main__":run()
