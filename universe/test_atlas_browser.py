"""Run with: python universe/test_atlas_browser.py (Playwright Chromium installed)."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from pathlib import Path
import os
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=os.environ.get("ATLAS_CHROME") or None)
        page = browser.new_page(locale='zh-CN')
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(f"http://127.0.0.1:{server.server_port}/universe/zh/")
        root_url=f"http://127.0.0.1:{server.server_port}/universe/"
        assert page.locator(".atlas-tile").count()==6
        assert page.locator(".world-card,.rocket,.mission,.history-entry").count()==0
        assert page.locator(".atlas-cover img").evaluate("(img)=>img.complete && img.naturalWidth===1774 && img.naturalHeight===887")
        page.locator('a.atlas-tile[href="/universe/planets/"]').click()
        assert page.url==root_url+"planets/"
        assert page.locator(".world-card").count()==8
        assert page.locator(".profile-link").count()==8
        assert page.locator(".deep-profile").count()==0
        planets=["mercury","venus","earth","mars","jupiter","saturn","uranus","neptune"]
        assert page.locator("#planets-grid .observed-thumb img").count()==8
        assert page.locator("#planets-grid .orb").count()==0
        for image in page.locator("#planets-grid .observed-thumb img").all():
            image.scroll_into_view_if_needed()
            image.evaluate("(img)=>img.decode()")
            assert image.evaluate("(img)=>img.naturalWidth>0 && img.naturalHeight>0")
        page.evaluate("window.scrollTo(0,0)")
        for planet in planets:
            page.locator(f'.profile-link[href="/universe/planets/{planet}/"]').click()
            assert page.url==root_url+f"planets/{planet}/"
            assert page.locator(f"article#{planet}").count()==1
            assert page.locator(".deep-profile[open]").count()==1
            assert page.locator(".facts").count()==1
            image=page.locator(".observed-plate .plate-window img")
            image.evaluate("(img)=>img.decode()")
            assert image.evaluate("(img)=>img.naturalWidth>0 && img.naturalHeight>0")
            assert page.locator(".observed-plate .plate-credit").inner_text()
            assert page.locator(".observed-plate .plate-source").get_attribute("href").startswith("https://")
            assert page.locator(".observed-plate").get_attribute("data-world")==planet
            for lang in ("zh-CN","en"):
                assert page.locator("html").get_attribute("lang")==lang
                for width in (320,390,768,1440):
                    page.set_viewport_size({"width":width,"height":850})
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(planet,width,lang)
                    observed=image.evaluate("""img=>{
                        const i=img.getBoundingClientRect(),box=img.closest('.plate-window').getBoundingClientRect(),
                         cap=img.closest('figure').querySelector('figcaption').getBoundingClientRect();
                        return i.width<=box.width+1 && i.height<=box.height+1 && i.top>=box.top-1 &&
                         cap.top>=box.bottom && cap.width>0 && getComputedStyle(img).objectFit==='contain';
                    }""")
                    assert observed,(planet,width,lang,"observation image/caption geometry")
                page.locator("#language").click()
            page.set_viewport_size({"width":1280,"height":850})
            page.locator('.atlas-crumb a[href="/universe/planets/"]').click()
        page.goto(root_url+"planets/compare/")
        assert page.locator(".observed-plate,.observed-thumb").count()==0
        for w in [320, 390, 768, 1024, 1440]:
            page.set_viewport_size({"width": w, "height": 850})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), w
            a = page.locator("#compare-disk-a").bounding_box()["width"]
            b = page.locator("#compare-disk-b").bounding_box()["width"]
            assert abs(b/a - 6779/12742) < 0.025, (w,a,b)
        page.locator("#compare-b").select_option("jupiter")
        assert page.locator("#compare-diameter-b").inner_text() == "139,820"
        assert page.locator("#compare-flux-a").inner_text() == "1"
        page.locator("#language").click()
        assert page.locator("#compare-name-b").inner_text() == "Jupiter"
        page.goto(root_url+"planets/")
        page.locator('a[href="/universe/planets/energy-balance/"]').click()
        assert page.url==root_url+"planets/energy-balance/"
        assert page.locator("#energy-data tbody tr").count()==4
        assert page.locator(".energy-pair").count()==4
        assert page.locator("#energy-temp").inner_text()=="255.1 K"
        assert page.locator("#energy-abs").inner_text()=="240.2 W/m²"
        for planet,expected_a,expected_f,expected_t in [
            ("mercury","6.8%","2116.3 W/m²","439.5 K"),
            ("venus","77.0%","149.6 W/m²","226.6 K"),
            ("mars","25.0%","109.9 W/m²","209.8 K"),
            ("earth","29.4%","240.2 W/m²","255.1 K")]:
            page.locator("#energy-planet").select_option(planet)
            assert page.locator("#energy-albedo-value").inner_text()==expected_a
            assert page.locator("#energy-abs").inner_text()==expected_f
            assert page.locator("#energy-temp").inner_text()==expected_t
        page.locator("#energy-albedo").evaluate("(el)=>{el.value=0.5;el.dispatchEvent(new Event('input',{bubbles:true}))}")
        assert page.locator("#energy-albedo-value").inner_text()=="50.0%"
        assert page.locator("#energy-ref").inner_text()=="170.1 W/m²"
        assert page.locator("#energy-abs").inner_text()=="170.1 W/m²"
        assert page.locator("#energy-temp").inner_text()=="234.0 K"
        page.locator("#energy-reset").click()
        assert page.locator("#energy-temp").inner_text()=="255.1 K"
        assert page.locator("#energy-planet option:checked").inner_text()=="Earth"
        for language in ("en","zh-CN"):
            assert page.locator("html").get_attribute("lang")==language
            for width in (320,390,768,1440):
                page.set_viewport_size({"width":width,"height":850})
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(language,width,"Energy balance")
                if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
                    out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                    page.evaluate("window.scrollTo(0,0)")
                    page.screenshot(path=str(out/f"solar-energy-{language}-{width}.png"),animations="disabled")
                    page.locator(".energy-lab").screenshot(path=str(out/f"solar-energy-lab-{language}-{width}.png"),animations="disabled")
                    page.locator(".energy-derivation").screenshot(path=str(out/f"solar-energy-derivation-{language}-{width}.png"),animations="disabled")
                    page.locator(".energy-comparison").screenshot(path=str(out/f"solar-energy-chart-{language}-{width}.png"),animations="disabled")
            page.locator("#language").click()
        assert page.locator("#energy-planet option:checked").inner_text()=="Earth"
        page.goto(root_url+"spaceflight/launchers/")
        assert page.locator(".rocket").count()==14
        page.locator('.rocket-filter[data-filter="test"]').click()
        expected = page.locator('.rocket[data-status="test"]').count()
        assert expected > 0 and page.locator(".rocket:visible").count() == expected
        page.locator('.rocket-filter[data-filter="all"]').click()
        page.locator("#rocket-search").fill("Neutron")
        assert page.locator(".rocket:visible").count() == 1
        page.locator("#rocket-search").fill("unmatchable-phrase")
        assert page.locator("#rocket-empty").is_visible()
        page.goto(root_url+"worlds/moons/")
        assert page.locator(".satellite-card").count()==13
        page.locator('.moon-filter[data-moon="neptune"]').click()
        expected = page.locator('.satellite-card[data-primary="neptune"]').count()
        assert expected >= 1 and page.locator(".satellite-card:visible").count() == expected
        assert page.locator("#moon-triton").is_visible()
        page.goto(root_url+"worlds/")
        page.locator('a[href="/universe/worlds/ocean-worlds/"]').click()
        assert page.url==root_url+"worlds/ocean-worlds/"
        assert page.locator(".ocean-card").count()==4
        assert page.locator(".ocean-layer").count()==14
        assert page.locator(".ocean-card[data-evidence=contested] h3").inner_text()=="Titan"
        assert page.locator(".ocean-titan-facts strong").all_inner_texts()==["3–4 TW","Q ≈ 5"]
        assert page.locator(".ocean-mission").count()==3
        for width in (320,390,768,1440):
            page.set_viewport_size({"width":width,"height":850})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,"Ocean worlds")
            if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
                shots=Path(os.environ["NONLIFE_SCREENSHOTS"]);shots.mkdir(parents=True,exist_ok=True)
                page.screenshot(path=str(shots/f"solar-ocean-worlds-{width}.png"),animations="disabled")
                page.locator("#ocean-titan").screenshot(path=str(shots/f"solar-ocean-titan-{width}.png"),animations="disabled")
        page.locator("#language").click()
        assert page.locator("#ocean-titan h3").inner_text()=="土卫六"
        assert page.locator("#ocean-titan .ocean-evidence").inner_text()=="既有模型受挑战"
        page.locator("#language").click()
        page.locator('#ocean-titan a[href$="#moon-titan"]').click()
        assert page.locator("#moon-titan").is_visible()
        assert "2025 tidal study" in page.locator("#moon-titan").inner_text()
        page.goto(root_url+"#ocean-worlds")
        page.wait_for_url("**/universe/worlds/ocean-worlds/#ocean-worlds")
        assert page.locator("#ocean-worlds").is_visible()
        page.goto(root_url+"worlds/")
        page.locator('a[href="/universe/worlds/sun-weather/"]').click()
        assert page.url==root_url+"worlds/sun-weather/"
        assert page.locator(".sun-figure svg").is_visible()
        assert page.locator(".sun-phenomena article").count()==3
        assert page.locator("#sun-light").inner_text()=="8.32 min"
        assert page.locator("#sun-wind").inner_text()=="4.33 d"
        assert page.locator("#sun-hours").inner_text()=="103.89 h"
        assert page.locator("#sun-ratio").inner_text()=="749×"
        page.locator('[data-sun-speed="300"]').click()
        assert page.locator("#sun-wind").inner_text()=="5.77 d"
        assert page.locator("#sun-hours").inner_text()=="138.52 h"
        slow=page.locator("#sun-wind-bar").evaluate("(el)=>parseFloat(el.style.width)")
        page.locator('[data-sun-speed="800"]').click()
        assert page.locator("#sun-wind").inner_text()=="2.16 d"
        assert page.locator("#sun-hours").inner_text()=="51.94 h"
        assert page.locator("#sun-ratio").inner_text()=="375×"
        assert page.locator('[data-sun-speed="800"]').get_attribute("aria-pressed")=="true"
        assert page.locator("#sun-wind-bar").evaluate("(el)=>parseFloat(el.style.width)")<slow
        page.locator("#sun-speed").evaluate("(el)=>{el.value=500;el.dispatchEvent(new Event('input',{bubbles:true}))}")
        assert page.locator("#sun-wind").inner_text()=="3.46 d"
        assert page.locator("#sun-hours").inner_text()=="83.11 h"
        for language in ("en","zh-CN"):
            assert page.locator("html").get_attribute("lang")==language
            assert page.locator("#sun-speed").input_value()=="500"
            assert page.locator("#sun-wind").inner_text()=="3.46 d"
            for width in (320,390,768,1440):
                page.set_viewport_size({"width":width,"height":850})
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(language,width,"Solar weather")
                if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
                    shots=Path(os.environ["NONLIFE_SCREENSHOTS"]);shots.mkdir(parents=True,exist_ok=True)
                    page.evaluate("window.scrollTo(0,0)")
                    page.screenshot(path=str(shots/f"solar-weather-{language}-{width}.png"),animations="disabled")
                    page.locator(".sun-results").screenshot(path=str(shots/f"solar-weather-results-{language}-{width}.png"),animations="disabled")
            page.locator("#language").click()
        page.goto(root_url+"spaceflight/missions/")
        assert page.locator(".mission").count()==15
        page.locator('.mission-filter[data-mission="plan"]').click()
        expected = page.locator('.mission[data-mission-status="plan"]').count()
        assert expected >= 1 and page.locator(".mission:visible").count() == expected
        page.goto(root_url+"spaceflight/history/")
        assert page.locator(".history-entry").count()==11
        page.locator('.history-filter[data-history="small"]').click()
        expected = page.locator('.history-entry[data-destination="small"]').count()
        assert expected >= 1 and page.locator(".history-entry:visible").count() == expected
        page.goto(root_url+"spaceflight/updates/")
        assert page.locator(".update-card").count()==7
        page.goto(root_url+"#environments")
        page.wait_for_url("**/universe/settlement/environments/#environments")
        # Environment lesson: use the public reference table, not invented values.
        assert page.locator("#habitat-data tbody tr").count()==5
        assert page.locator("#habitat-graph .habitat-row").count()==5
        assert page.locator("#habitat-graph .habitat-point").count()==4
        assert page.locator('.habitat-row[data-world="moon"] .no-data').count()==1
        assert page.locator('.habitat-row[data-world="mars"] .habitat-measure').inner_text()=="0.636"
        moon=page.locator('.habitat-row[data-world="moon"] .habitat-world')
        moon.click()
        assert page.locator('.habitat-detail[data-world="moon"]').is_visible()
        assert page.locator('.habitat-detail:visible').count()==1
        assert moon.get_attribute("aria-pressed")=="true"
        page.locator('.habitat-metric[data-metric="gravity"]').click()
        assert page.locator("#habitat-graph .habitat-point").count()==5
        assert page.locator('.habitat-row[data-world="earth"] .habitat-measure').inner_text()=="1.00"
        assert page.locator('.habitat-row[data-world="titan"] .habitat-measure').inner_text()=="0.14"
        page.locator('.habitat-metric[data-metric="temperature"]').click()
        assert page.locator('.habitat-row[data-world="moon"] .habitat-range').count()==1
        assert page.locator('.habitat-row[data-world="moon"] .habitat-measure').inner_text()=="−173 / 127"
        assert "Temperature" in page.locator("#habitat-metric-title").inner_text().title()
        page.locator('.habitat-row[data-world="titan"] .habitat-world').click()
        assert "Titan" in page.locator('.habitat-detail:visible h3').inner_text()
        page.locator("#language").click()
        assert "土卫六" in page.locator('.habitat-detail:visible h3').inner_text()
        assert "温度" in page.locator("#habitat-metric-title").inner_text()
        for w in [320,390,768,1024,1440]:
            page.set_viewport_size({"width":w,"height":850})
            for metric in ("temperature","gravity","pressure"):
                page.locator(f'.habitat-metric[data-metric="{metric}"]').click()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(w,metric)
                assert page.locator("#habitat-graph .habitat-row").count()==5
        # Independent water ledger: stage values, both language modes, reset and narrow viewport.
        page.goto(root_url+"settlement/")
        page.locator('a[href="/universe/settlement/water-loop/"]').click()
        assert page.url==root_url+"settlement/water-loop/"
        assert page.locator("#water-total").inner_text()=="2,880 L"
        assert page.locator("#water-recovered").inner_text()=="2,822.4 L"
        assert page.locator("#water-makeup").inner_text()=="57.6 L"
        assert page.locator('#water-data tr[data-rate="94"] td').first.inner_text()=="172.8"
        page.locator("#water-crew").evaluate("(el)=>{el.value=8;el.dispatchEvent(new Event('input',{bubbles:true}))}")
        page.locator("#water-days").evaluate("(el)=>{el.value=360;el.dispatchEvent(new Event('input',{bubbles:true}))}")
        page.locator("#water-rate").select_option("93")
        assert page.locator("#water-total").inner_text()=="11,520 L"
        assert page.locator("#water-makeup").inner_text()=="806.4 L"
        assert page.locator('#water-data tr[data-rate="98"] td').first.inner_text()=="230.4"
        page.locator("#water-rate").select_option("0")
        assert page.locator("#water-makeup").inner_text()=="11,520 L"
        assert page.locator("#water-recovered").inner_text()=="0 L"
        page.locator("#water-reset").click()
        assert page.locator("#water-makeup").inner_text()=="57.6 L"
        for _ in range(2):
            language=page.locator("html").get_attribute("lang")
            for width in (320,390,768,1440):
                page.set_viewport_size({"width":width,"height":850})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(language,width,"water loop")
                assert page.locator("#water-data").evaluate("(el)=>el.scrollWidth<=el.parentElement.clientWidth+1"),(language,width,"Water ledger should not require horizontal scrolling")
                if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
                    out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                    page.locator(".water-lab").screenshot(path=str(out/f"solar-water-lab-{language}-{width}.png"),animations="disabled")
            page.locator("#language").click()
        assert page.locator("#water-makeup").inner_text()=="57.6 L"
        # Every true page is independently reachable. The old root has no long catalogue.
        import json
        manifest=json.loads((ROOT/"universe-src/manifest.json").read_text())
        for w in (390,1440):
            page.set_viewport_size({"width":w,"height":844 if w==390 else 900})
            for row in manifest["pages"]:
                path=row["slug"]+"/" if row["slug"] else ""
                assert page.goto(root_url+path).ok,path
                assert page.locator("h1").count()==1,path
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(w,path)
                if not path:
                    first=page.locator(".atlas-tile").first.bounding_box()
                    assert first["y"]<700,(w,path,first)
                    if w==390:assert first["y"]+first["height"]<=844,(w,path,first)
                if os.environ.get("NONLIFE_SCREENSHOTS") and path in ("","planets/","planets/earth/","spaceflight/","settlement/environments/"):
                    out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                    label=path.strip("/").replace("/","-") or "home"
                    page.screenshot(path=str(out/f"solar-{label}-{w}.png"),animations="disabled")
        page.goto(root_url+"zh/")
        page.locator("#language").click()
        assert page.locator("h1").inner_text()=="Solar Atlas"
        page.set_viewport_size({"width":320,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
        assert page.locator(".atlas-tile").first.bounding_box()["y"]<844
        page.locator("#language").click()
        page.goto(root_url+"#compare-lab")
        page.wait_for_url("**/universe/planets/compare/#compare-lab")
        assert page.locator("#compare-lab").is_visible()
        page.goto(root_url+"#moon-triton")
        page.wait_for_url("**/universe/worlds/moons/#moon-triton")
        assert page.locator("#moon-triton").is_visible()
        page.goto(root_url+"light-time/")
        assert page.locator(".light-row").count()==6
        assert page.locator("#one-way").inner_text()=="1.28 s"
        assert page.locator("#round-trip").inner_text()=="2.56 s"
        page.locator('.light-row[data-index="2"]').click()
        assert page.locator("#one-way").inner_text()=="8 min 19 s"
        assert page.locator("#round-trip").inner_text()=="16 min 38 s"
        page.locator('.light-row[data-index="5"]').click()
        assert page.locator("#one-way").inner_text()=="4.24 年"
        assert page.locator("#round-trip").inner_text()=="8.48 年"
        page.locator("#language").click()
        assert page.locator("#one-way").inner_text()=="4.24 yr"
        assert page.locator("#mars-one").inner_text()=="3 min 2 s"
        page.locator("#mars-distance").evaluate("(el)=>{el.value=400.2;el.dispatchEvent(new Event('input',{bubbles:true}))}")
        assert page.locator("#mars-one").inner_text()=="22 min 15 s"
        assert page.locator("#mars-two").inner_text()=="44 min 30 s"
        for w in [320,390,768,1024,1440]:
            page.set_viewport_size({"width":w,"height":850})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), w
            if os.environ.get("NONLIFE_SCREENSHOTS") and w in (390,1440):
                out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                page.screenshot(path=str(out/f"solar-light-time-{w}.png"),full_page=True,animations="disabled")
        page.reload()
        assert page.locator("html").get_attribute("lang")=="en"

        # The sky is decoration only: verify actual loaded heading glyphs, all
        # room assets, a fixed non-interactive scene, and the real pause state.
        room_art={"observatory":"observatory","planetary":"planetary","other-worlds":"other-worlds",
                  "exploration":"exploration","settlement":"settlement","archives":"archives","distance":"distance"}
        seen=set()
        for path in ["", "scale/", "planets/", "worlds/", "spaceflight/", "settlement/", "sources/", "light-time/"]:
            assert page.goto(root_url+path).ok
            room=page.locator("body").get_attribute("data-solar-room")
            seen.add(room)
            sky=page.locator(".solar-sky")
            assert sky.count()==1 and sky.get_attribute("aria-hidden")=="true"
            art=sky.evaluate("e=>getComputedStyle(e).backgroundImage")
            assert f"/universe/sky/{room_art[room]}.svg?v=" in art,(path,art)
            assert sky.evaluate("e=>getComputedStyle(e).position==='fixed' && getComputedStyle(e).pointerEvents==='none'")
            for lang in ("en","zh-CN"):
                if page.locator("html").get_attribute("lang")!=lang:page.locator("#language").click()
                page.evaluate("document.fonts.ready")
                family="Solar Atlas Brush" if lang=="zh-CN" else "Light Year Navigation Tangerine"
                loaded=page.locator("h1").evaluate("""async (e,f)=> {
                    const faces=await document.fonts.load('40px "'+f+'"',e.innerText);
                    return getComputedStyle(e).fontFamily.includes(f) && faces.length>0
                      && faces.every(face=>face.status==='loaded');
                }""",family)
                assert loaded,(path,lang,family)
                for w in (320,390,1440):
                    page.set_viewport_size({"width":w,"height":844 if w<600 else 900})
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(path,lang,w)
                    assert page.locator("h1").evaluate("""e=>{
                        const r=document.createRange();r.selectNodeContents(e);
                        return [...r.getClientRects()].every(b=>!b.width||(b.left>=-1&&b.right<=innerWidth+1));
                    }"""),(path,lang,w,"title")
                    assert page.locator(".solar-motion").evaluate("e=>e.getBoundingClientRect().width>=44&&e.getBoundingClientRect().height>=44")
        assert seen==set(room_art)
        page.goto(root_url+"worlds/")
        pause=page.locator(".solar-motion")
        if pause.get_attribute("aria-pressed")=="true":pause.click()
        assert pause.get_attribute("aria-pressed")=="false"
        sky=page.locator(".solar-sky")
        initial=sky.evaluate("e=>getComputedStyle(e,'::before').transform")
        # A loaded browser can defer compositing frames; require an actual
        # transform change within a bounded window, not a fixed subsecond delay.
        page.wait_for_function("(before)=>getComputedStyle(document.querySelector('.solar-sky'),'::before').transform!==before",arg=initial,timeout=10000)
        assert sky.evaluate("e=>getComputedStyle(e,'::before').transform")!=initial
        pause.click()
        assert pause.get_attribute("aria-pressed")=="true"
        page.wait_for_timeout(100)
        frozen=sky.evaluate("e=>getComputedStyle(e,'::before').transform")
        page.wait_for_timeout(350)
        assert sky.evaluate("e=>getComputedStyle(e,'::before').transform")==frozen
        page.goto(root_url+"planets/")
        assert page.locator(".solar-motion").get_attribute("aria-pressed")=="true"
        page.locator(".solar-motion").click()
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_function("document.querySelector('.solar-motion').disabled")
        assert page.locator(".solar-motion").is_disabled()
        assert page.locator(".solar-sky").evaluate("e=>getComputedStyle(e,'::before').animationName==='none'")
        page.emulate_media(reduced_motion="no-preference")
        page.wait_for_function("!document.querySelector('.solar-motion').disabled")
        assert page.locator(".solar-motion").is_enabled()
        assert not errors, errors
        browser.close()
        print("Solar Atlas v2: responsive sizes, comparisons, language and filters passed")
finally:
    server.shutdown()

