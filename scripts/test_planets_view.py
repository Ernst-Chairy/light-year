"""Verify the original eight planet profiles and both observational experiments."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html, math, os, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/planet-views"); OUT.mkdir(exist_ok=True)
HOST="https://universe.light-year.space"
PLANETS=("mercury","venus","earth","mars","jupiter","saturn","uranus","neptune")
PAGES={"directory":"",**{name:name+"/" for name in PLANETS},"compare":"compare/","energy":"energy-balance/","seasons":"seasons/"}
PHOTO=("directory","earth","saturn","compare","energy","seasons")
EXPECTED=(4879,12104,12742,6779,139820,116460,50724,49244)
OBSERVED=json.loads((ROOT/"universe-src/observed-plates.json").read_text())["planets"]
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
    assert len(list((ROOT/"universe/planets").rglob("index.html")))==12
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("CHROME_PATH","/usr/bin/google-chrome"),args=["--no-sandbox"])
        focused=os.environ.get("SOLAR_VIEW_SCOPE")=="seasons"
        for lang in ("en","zh-CN"):
            for width in ((390,1440) if focused else (320,390,430,820,1440,1920)):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    if focused and name not in ("directory","seasons"):continue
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
                        thumbs=page.locator("#planets-grid .observed-thumb img")
                        assert thumbs.count()==8
                        for key,thumb in zip(PLANETS,thumbs.all()):
                            thumb.scroll_into_view_if_needed();thumb.evaluate("i=>i.decode()")
                            assert thumb.evaluate("i=>[i.naturalWidth,i.naturalHeight]")==[OBSERVED[key]["small"]["width"],OBSERVED[key]["small"]["height"]]
                        page.evaluate("window.scrollTo(0,0)")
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
                            page.goto(HOST+"/planets/",wait_until="domcontentloaded")
                            page.locator('a[href="/universe/planets/seasons/"]').click()
                            assert page.url.endswith("/planets/seasons/")
                            assert page.locator("#season-fraction").inner_text()=="64.2%"
                    elif name in PLANETS:
                        assert page.locator(".atlas-planet-detail").get_attribute("id")==name
                        assert page.locator(".facts dd").count()==4
                        assert int(page.locator(".facts dd").first.inner_text().split(" ")[0].replace(",",""))==EXPECTED[PLANETS.index(name)]
                        assert page.locator(".deep-profile").evaluate("e=>e.open")
                        page.locator(".deep-profile summary").click()
                        assert not page.locator(".deep-profile").evaluate("e=>e.open")
                        page.locator(".deep-profile summary").click()
                        assert page.locator(".deep-profile").evaluate("e=>e.open")
                        # Photographic archive frames preserve the complete original
                        # field (including Saturn's rings), not a forced square orb.
                        plate=page.locator(".planet-heading .observed-plate")
                        img=plate.locator("img")
                        img.evaluate("(i)=>i.decode()")
                        assert plate.get_attribute("data-world")==name
                        rec=OBSERVED[name]
                        assert img.evaluate("(i)=>[i.naturalWidth,i.naturalHeight]")==[rec["large"]["width"],rec["large"]["height"]]
                        assert plate.locator(".plate-source").get_attribute("href")==rec["source"]
                        assert rec["credit"] in plate.locator(".plate-credit").inner_text()
                        assert img.evaluate("""i=>{
                            const a=i.getBoundingClientRect(),b=i.closest('.plate-window').getBoundingClientRect(),
                            c=i.closest('figure').querySelector('figcaption').getBoundingClientRect();
                            return a.width<=b.width+1 && a.height<=b.height+1 &&
                                c.top>=b.bottom && getComputedStyle(i).objectFit==='contain';
                        }"""),(name,lang,width)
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
                    elif name=="energy":
                        # This one room has independently painted dawns, explicitly
                        # not observations of named worlds or physical measurements.
                        paint=page.locator(".energy-exhibit-paint")
                        assert paint.count()==1 and paint.get_attribute("aria-hidden")=="true"
                        assert paint.evaluate("e=>getComputedStyle(e).position==='fixed'&&getComputedStyle(e).pointerEvents==='none'")
                        mode="portrait" if page.evaluate("matchMedia('(orientation: portrait)').matches") else "landscape"
                        art=f"sunlight-ledger-{mode}.webp"
                        assert art in paint.evaluate("e=>getComputedStyle(e).backgroundImage")
                        assert page.locator('link[rel="preload"][as="image"][href*="sunlight-ledger-"]').count()==2
                        page.wait_for_function("a=>performance.getEntriesByType('resource').some(r=>r.name.includes(a))",arg=art)
                        assert page.evaluate("a=>performance.getEntriesByType('resource').filter(r=>r.name.includes('sunlight-ledger-')).every(r=>r.name.includes(a))",art)
                        assert page.locator(".solar-sky").evaluate("e=>getComputedStyle(e).backgroundImage==='none'")
                        note=page.locator(".energy-visual-note")
                        assert note.is_visible() and "AI" in note.inner_text()
                        assert ("Not an observation" if lang=="en" else "非任何命名天体") in note.inner_text()
                        assert page.locator(".energy-title-phrase:visible").count()==2
                        assert page.locator(".energy-title-phrase:visible").evaluate_all("""els=>els.every(e=>{
                            const r=document.createRange();r.selectNodeContents(e);
                            const rects=[...r.getClientRects()].filter(b=>b.width>0);
                            return rects.every(b=>b.left>=-1&&b.right<=innerWidth+1)
                              && rects.every(b=>Math.abs(b.top-rects[0].top)<1);
                        })"""),(lang,width,"title geometry")
                        assert page.evaluate("""()=>{
                          const es=[...document.querySelectorAll('header .brand,header #language,header .solar-motion,header .site-nav a')];
                          const boxes=es.map(e=>e.getBoundingClientRect());
                          return ['header[data-poetic-navigation]','.site-header','.site-nav'].every(s=>getComputedStyle(document.querySelector(s)).backgroundColor==='rgba(0, 0, 0, 0)')
                            && boxes.every((a,i)=>boxes.slice(i+1).every(b=>Math.min(a.right,b.right)-Math.max(a.left,b.left)<=1||Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)<=1));
                        }"""),(lang,width,"transparent and nonoverlapping nav")
                        assert page.locator("#energy-exhibit-index-label").inner_text()==("Exhibit guide" if lang=="en" else "观测手记")
                        index=page.locator(".energy-exhibit-index a")
                        assert index.evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["#energy-ledger","#energy-derivation","#energy-comparison","#energy-references"]
                        assert index.evaluate_all("es=>es.every(e=>e.getBoundingClientRect().height>=44&&e.scrollWidth<=e.clientWidth+1)")
                        assert page.locator(".solar-motion").is_disabled()
                        assert paint.evaluate("e=>getComputedStyle(e,'::before').animationName==='none'&&getComputedStyle(e,'::after').animationName==='none'")
                        # Both tracks for every world still measure from the same zero
                        # and use the original percentages on a shared 0–800 K axis.
                        assert page.locator(".energy-axis span").all_text_contents()==["0 K","400 K","800 K"]
                        pairs=page.locator(".energy-track>span")
                        assert pairs.count()==8
                        assert pairs.evaluate_all("""els=>els.every(e=>{
                            const w=e.parentElement.getBoundingClientRect().width, v=e.getBoundingClientRect().width, f=parseFloat(e.style.getPropertyValue('--width'))/100;
                            return w>0&&Math.abs(v/w-f)<.012&&e.scrollWidth<=e.clientWidth+1;
                        })"""),(lang,width,"quantitative bars")
                        assert page.locator(".energy-track").evaluate_all("""els=>els.every(e=>{
                            const first=els[0].getBoundingClientRect(),r=e.getBoundingClientRect();
                            return Math.abs(first.left-r.left)<1&&Math.abs(first.width-r.width)<1;
                        })""")
                        if width in (390,1440):
                            bounds=paint.bounding_box()
                            for id in ("energy-ledger","energy-derivation","energy-comparison","energy-references"):
                                page.locator(f'.energy-exhibit-index a[href="#{id}"]').click()
                                page.wait_for_url("**/#"+id)
                                page.wait_for_function("id=>{const b=document.getElementById(id).getBoundingClientRect();return b.top>=-2&&b.top<innerHeight}",arg=id)
                                assert paint.bounding_box()==bounds
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                            assert page.url.endswith("#energy-references")
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                            page.emulate_media(reduced_motion="no-preference")
                            page.wait_for_function("!document.querySelector('.solar-motion').disabled")
                            toggle=page.locator(".solar-motion")
                            if toggle.get_attribute("aria-pressed")=="true":toggle.click()
                            page.wait_for_function("""()=>{
                                const e=document.querySelector('.energy-exhibit-paint');
                                return document.body.dataset.solarMotion==='running'&&getComputedStyle(e,'::before').animationPlayState==='running'
                                  && getComputedStyle(e,'::after').animationPlayState==='running';
                            }""")
                            page.evaluate("""async()=>{
                                const effects=document.getAnimations().filter(a=>['sunlight-breath','sunlight-scattering'].includes(a.animationName));
                                if(effects.length!==2)throw Error('Both artistic animations required');
                                await Promise.all(effects.map(a=>a.ready));
                                await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                            }""")
                            frame="e=>['::before','::after'].map(p=>[getComputedStyle(e,p).transform,getComputedStyle(e,p).opacity])"
                            initial=paint.evaluate(frame)
                            page.wait_for_function("""initial=>{
                                const e=document.querySelector('.energy-exhibit-paint');
                                return ['::before','::after'].every((p,i)=>{
                                    const s=getComputedStyle(e,p);return s.transform!==initial[i][0]||s.opacity!==initial[i][1];
                                });
                            }""",arg=initial,timeout=8000)
                            toggle.click()
                            page.wait_for_function("""()=>{
                                const e=document.querySelector('.energy-exhibit-paint');
                                return document.body.dataset.solarMotion==='paused'
                                  && getComputedStyle(e,'::before').animationPlayState==='paused'
                                  && getComputedStyle(e,'::after').animationPlayState==='paused';
                            }""")
                            page.evaluate("""async()=>{
                                const effects=document.getAnimations().filter(a=>['sunlight-breath','sunlight-scattering'].includes(a.animationName));
                                await Promise.all(effects.map(a=>a.ready));
                                await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                            }""")
                            page.wait_for_function("""()=>{const effects=document.getAnimations().filter(a=>['sunlight-breath','sunlight-scattering'].includes(a.animationName));return effects.length===2&&effects.every(a=>a.playState==='paused'&&!a.pending)}""")
                            frozen=paint.evaluate(frame)
                            page.evaluate("async()=>{for(let i=0;i<12;i++)await new Promise(requestAnimationFrame)}")
                            assert toggle.get_attribute("aria-pressed")=="true" and paint.evaluate(frame)==frozen
                            toggle.click()
                            page.emulate_media(reduced_motion="reduce")
                            page.wait_for_function("document.querySelector('.solar-motion').disabled")
                            assert paint.evaluate("e=>getComputedStyle(e,'::before').animationName==='none'&&getComputedStyle(e,'::after').animationName==='none'")
                        print(f"Energy exhibit {lang} {width}: exact {mode} art, title, transparent nav, shared 0–800 K axis, real indexed ambient pause",flush=True)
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
                        if width in (390,1440):
                            # Every reference and albedo endpoint uses the same model,
                            # including zero reflected flux and 95% reflectivity.
                            for world,S,A in (("mercury",9082.7,.068),("venus",2601.3,.77),("earth",1361.,.294),("mars",586.2,.25)):
                                page.locator("#energy-planet").select_option(world)
                                slider=page.locator("#energy-albedo")
                                for v in (0,.5,.95):
                                    slider.fill(str(v))
                                    actual=lambda id:float(page.locator(id).inner_text().split()[0].replace(",","").replace("−","-"))
                                    f=S/4; refl=f*v; absorption=f*(1-v); t=(absorption/5.670374419e-8)**.25
                                    for selector,value in (("#energy-in",f),("#energy-ref",refl),("#energy-abs",absorption),("#energy-temp",t),("#energy-celsius",t-273.15)):
                                        assert abs(actual(selector)-value)<.052,(lang,width,world,v,selector)
                                    assert page.locator("#energy-reflected-bar").evaluate("e=>parseFloat(e.style.width)")==v*100
                                    assert abs(page.locator("#energy-absorbed-bar").evaluate("e=>parseFloat(e.style.width)")-(1-v)*100)<.001
                                    assert page.locator(".energy-flux strong").evaluate_all("es=>es.every(e=>e.scrollWidth<=e.clientWidth+1)")
                                page.locator("#energy-reset").click()
                                assert abs(float(slider.input_value())-A)<.0001
                            page.locator("#energy-planet").select_option("earth")
                            assert page.locator("#energy-temp").inner_text()=="255.1 K"
                        if width in (390,820,1440):
                            page.locator(".energy-lab").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-energy-lab-{lang}-{width}.png"),animations="disabled")
                            page.locator(".energy-derivation").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-energy-formulas-{lang}-{width}.png"),animations="disabled")
                            page.locator(".energy-pairs").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-energy-bars-{lang}-{width}.png"),animations="disabled")
                    elif name=="seasons":
                        assert page.locator("#season-data tbody tr").count()==8
                        assert page.locator("#season-fraction").inner_text()=="64.2%"
                        assert page.locator("#season-hours").inner_text()=="15.4 h"
                        assert page.locator("#season-quarter").inner_text()=="91.30 d"
                        assert page.locator("#season-curve").get_attribute("d").startswith("M")
                        assert "/universe/planets/seasons/seasons.js" in page.locator('script[src*="seasons.js?v="]').get_attribute("src")
                        if width<=430:
                            table=page.locator(".season-table-wrap")
                            assert table.evaluate("e=>e.scrollWidth>e.clientWidth && getComputedStyle(e).overflowX==='auto'")
                            table.evaluate("e=>e.scrollLeft=e.scrollWidth")
                            assert table.evaluate("e=>e.scrollLeft>0")
                        if width in (390,1440):
                            controls=page.locator(".season-instrument")
                            controls.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-seasons-lab-{lang}-{width}.png"),animations="disabled")
                            world=page.locator("#season-world");lat=page.locator("#season-lat");season=page.locator("#season-angle")
                            # Earth: hemisphere symmetry, exact poles/equinox, and tangent threshold.
                            lat.fill("-45")
                            assert page.locator("#season-fraction").inner_text()=="35.8%"
                            lat.fill("90")
                            assert page.locator("#season-fraction").inner_text()=="100.0%"
                            assert page.locator("#season-hours").inner_text()=="24.0 h"
                            page.locator('[data-season-angle="270"]').click()
                            assert page.locator("#season-fraction").inner_text()=="0.0%"
                            page.locator('[data-season-angle="0"]').click()
                            assert page.locator("#season-fraction").inner_text()==("不定义" if lang=="zh-CN" else "Undefined")
                            assert page.locator("#season-hours").inner_text()=="—"
                            assert not page.locator("#season-dot").is_visible()
                            assert "NaN" not in page.locator("#season-curve").get_attribute("d")
                            # At the opposite pole the winter solstice is fully illuminated.
                            lat.fill("-90");season.fill("270")
                            assert page.locator("#season-fraction").inner_text()=="100.0%"
                            # A 360° angle is the next equinox, not another solstice.
                            season.fill("360")
                            assert page.locator("#season-fraction").inner_text()==("不定义" if lang=="zh-CN" else "Undefined")
                            lat.fill("0")
                            for key in PLANETS:
                                world.select_option(key)
                                assert page.locator("#season-fraction").inner_text()=="50.0%"
                                if key in ("mercury","venus"):
                                    assert page.locator("#season-hours").inner_text()=="—"
                            world.select_option("uranus");lat.fill("15");season.fill("90")
                            assert page.locator("#season-fraction").inner_text()=="100.0%"
                            assert page.locator("#season-tilt").inner_text()=="82.2°"
                            assert page.locator("#season-quarter").inner_text()=="7,647.25 d"
                            controls.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"planet-seasons-uranus-{lang}-{width}.png"),animations="disabled")
                            world.select_option("venus")
                            assert page.locator("#season-tilt").inner_text()=="2.6°"
                            assert page.locator("#season-hours").inner_text()=="—"
                            # The content language can switch without losing scenario selection.
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                            assert world.input_value()=="venus" and lat.input_value()=="15" and season.input_value()=="90"
                            assert page.locator("#season-tilt").inner_text()=="2.6°"
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                            page.locator('.season-case[data-planet="mars"]').click()
                            assert world.input_value()=="mars" and lat.input_value()=="70" and season.input_value()=="90"
                            assert page.locator("#season-fraction").inner_text()=="100.0%"
                            page.locator("#season-reset").click()
                            assert page.locator("#season-fraction").inner_text()=="64.2%"
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width)
                if width==390 and not focused:
                    for excluded in ("","worlds/","spaceflight/","settlement/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--planet-paper').trim()")
                ctx.close()
        browser.close()
    print("Planetary atlas: "+("focused seasons and directory in four bilingual viewports" if focused else "144 native bilingual viewports")+"; original profile/search/energy controls and seasonal geometry verified.")
if __name__=="__main__":run()
