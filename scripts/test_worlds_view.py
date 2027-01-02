"""Verify the Other Worlds chapter's original diagrams, moon data and solar wind model."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html, math
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/world-views"); OUT.mkdir(exist_ok=True)
HOST="https://universe.light-year.space"
PAGES={"directory":"","moons":"moons/","ocean":"ocean-worlds/","sun":"sun-weather/","resonance":"moons/resonance/"}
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
    assert len(list((ROOT/"universe/worlds").rglob("index.html")))==5
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/worlds/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator(".site-nav a").count()==6
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--world-paper').trim()==='#dce5f6'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"universe/worlds"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"world-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="directory":
                        assert page.locator("#worlds .compact").count()==10
                        assert page.locator("#worlds .moon-panel article").count()==2
                        assert page.locator("#worlds>.atlas-quiet a").count()==3
                        if width==390:
                            page.locator('#worlds>.atlas-quiet a[href$="/moons/"]').click()
                            assert page.url.endswith("/worlds/moons/")
                    elif name=="moons":
                        ids=re.findall(r'<article class="card satellite-card" id="([^"]+)"',source)
                        assert len(ids)==13
                        assert page.locator(".satellite-card").evaluate_all("es=>es.map(e=>e.id)")==ids
                        facts=re.findall(r'<strong>([^<]+)</strong>',source)
                        assert page.locator(".moon-data strong").all_text_contents()==facts
                        scales=re.findall(r'--size:([0-9.]+)%;',source)
                        assert len(scales)==13
                        actual=page.locator(".moon-size span").evaluate_all("es=>es.map(e=>100*e.getBoundingClientRect().width/e.parentElement.getBoundingClientRect().width)")
                        assert all(abs(a-float(b))<.12 for a,b in zip(actual,scales))
                        for group,n in (("earth",1),("mars",2),("jupiter",4),("saturn",2),("uranus",2),("neptune",1),("pluto",1),("all",13)):
                            page.locator(f'.moon-filter[data-moon="{group}"]').click()
                            assert page.locator(".satellite-card:not([hidden])").count()==n
                            assert page.locator(f'.moon-filter[data-moon="{group}"]').get_attribute("aria-pressed")=="true"
                        if width in (390,820,1440):
                            page.locator("#moon-luna").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"world-moon-register-{lang}-{width}.png"),animations="disabled")
                            page.locator('.moon-filter[data-moon="jupiter"]').click()
                            page.locator("#moon-ganymede").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"world-moon-filter-{lang}-{width}.png"),animations="disabled")
                            page.locator('.moon-filter[data-moon="all"]').click()
                    elif name=="ocean":
                        assert page.locator(".ocean-card").count()==4
                        assert page.locator(".ocean-card").evaluate_all("es=>es.map(e=>e.dataset.evidence)")==["strong","sample","strong","contested"]
                        assert page.locator(".ocean-layer").evaluate_all("es=>es.map(e=>e.className.split(' ')[1])")==re.findall(r'class="ocean-layer ([^"]+)"',source)
                        assert page.locator(".ocean-legend .ocean-swatch").count()==6
                        assert page.locator(".ocean-column").count()==4
                        assert page.locator(".ocean-column").evaluate_all("es=>es.every(e=>e.getAttribute('aria-label').includes('not to scale'))")
                        assert page.locator(".ocean-mission").count()==3
                        assert page.locator("#ocean-titan .ocean-evidence").inner_text()==("Earlier model challenged" if lang=="en" else "既有模型受挑战")
                        if width in (390,820,1440):
                            page.locator("#ocean-europa").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"world-ocean-columns-{lang}-{width}.png"),animations="disabled")
                            page.locator("#ocean-titan").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"world-ocean-titan-{lang}-{width}.png"),animations="disabled")
                    elif name=="sun":
                        assert page.locator(".sun-figure svg").get_attribute("viewBox")=="0 0 520 420"
                        b=page.locator(".sun-figure svg").bounding_box()
                        assert abs(b["width"]/b["height"]-520/420)<.025
                        assert page.locator(".sun-layer-key li").count()==5
                        assert page.locator(".sun-facts>div").count()==4
                        assert page.locator(".sun-phenomena article").count()==3
                        assert page.locator("#sun-light").inner_text()=="8.32 min"
                        for speed,days,hours,ratio in (("300","5.77 d","138.52 h","999×"),("400","4.33 d","103.89 h","749×"),("800","2.16 d","51.94 h","375×")):
                            page.locator(f'[data-sun-speed="{speed}"]').click()
                            assert page.locator("#sun-speed").input_value()==speed
                            assert page.locator("#sun-wind").inner_text()==days
                            assert page.locator("#sun-hours").inner_text()==hours
                            assert page.locator("#sun-ratio").inner_text()==ratio
                            bar=page.locator("#sun-wind-bar").evaluate("e=>parseFloat(e.style.width)")
                            expected=100*math.log((149597870.7/int(speed))/60)/math.log(7*86400/60)
                            assert abs(bar-expected)<.011
                        page.locator("#sun-speed").fill("500")
                        assert page.locator("#sun-wind").inner_text()=="3.46 d"
                        page.locator('[data-sun-speed="400"]').click()
                        assert page.locator("#sun-wind").inner_text()=="4.33 d"
                        page.locator(".sun-reference summary").click()
                        assert page.locator("#sun-time-table tbody tr").count()==3
                        assert page.locator("#sun-time-table tbody td").all_text_contents()==["300","138.52","5.77","400","103.89","4.33","800","51.94","2.16"]
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                        assert page.locator("#sun-wind").inner_text()=="4.33 d"
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        if width in (390,820,1440):
                            page.locator(".sun-figure").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"world-sun-diagram-{lang}-{width}.png"),animations="disabled")
                            page.locator(".sun-control").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"world-sun-lab-{lang}-{width}.png"),animations="disabled")
                            page.locator(".sun-log-chart").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"world-sun-log-{lang}-{width}.png"),animations="disabled")
                    elif name=="resonance":
                        assert page.locator("[data-res-moon]").count()==4
                        assert page.locator("#res-play").is_disabled()
                        assert page.locator(".res-orbit-counts output").all_inner_texts()==["0.000","0.000","0.000","0.000"]
                        initial=page.locator("#res-io").get_attribute("transform")
                        page.locator("#res-time").fill("25")
                        assert page.locator(".res-orbit-counts output").all_inner_texts()==["1.000","0.500","0.250","0.107"]
                        assert page.locator("#res-europa").get_attribute("transform")!= "translate(176.57 250)"
                        page.locator("#res-one").click()
                        assert page.locator("#res-days").inner_text()=="7.15"
                        assert page.locator(".res-orbit-counts output").all_inner_texts()==["4.000","2.000","1.000","0.429"]
                        assert page.locator("#res-io").get_attribute("transform")==initial
                        page.locator("#res-model").select_option("periods")
                        assert page.locator(".res-orbit-counts output").all_inner_texts()==["4.044","2.015","1.000","0.429"]
                        assert page.locator("#res-io").get_attribute("transform")!=initial
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                        assert page.locator("#res-days").inner_text()=="7.15" and page.locator("#res-model").input_value()=="periods"
                        page.locator("#language").click();page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        page.locator("#res-reset").click();assert page.locator("#res-time").input_value()=="0"
                        if width in (390,1440):
                            page.emulate_media(reduced_motion="no-preference")
                            btn=page.locator("#res-play");btn.wait_for(state="visible")
                            btn.click();page.wait_for_function("Number(document.getElementById('res-time').value)>0")
                            assert btn.get_attribute("aria-pressed")=="true"
                            btn.click();frozen=page.locator("#res-time").input_value();page.wait_for_timeout(400)
                            assert page.locator("#res-time").input_value()==frozen and btn.get_attribute("aria-pressed")=="false"
                            page.emulate_media(reduced_motion="reduce");page.wait_for_function("document.getElementById('res-play').disabled");assert btn.is_disabled()
                            page.locator("#res-one").click()
                            page.locator(".res-stage").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"world-resonance-lab-{lang}-{width}.png"),animations="disabled")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width)
                if width==390:
                    for excluded in ("","planets/","spaceflight/","settlement/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--world-paper').trim()")
                ctx.close()
        # Static fallback retains the observed table and schematic without JS.
        for width in (390,1440):
            ctx=browser.new_context(viewport={"width":width,"height":900},java_script_enabled=False)
            ctx.route("**/*",route)
            page=ctx.new_page();page.goto(HOST+"/worlds/moons/resonance/")
            assert page.locator("[data-res-moon]").count()==4
            assert page.locator("#res-time").is_disabled() and page.locator("#res-play").is_disabled()
            assert page.locator("#res-map").is_visible()
            ctx.close()
        browser.close()
    print("Other Worlds: 60 bilingual page/viewport combinations; 13 source moons, four conceptual oceans, exact solar-wind and logarithmic comparison controls preserved, and four moons with real/ideal period controls.")
if __name__=="__main__":run()
