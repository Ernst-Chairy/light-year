"""Render only checked-out public assets, with the same URL layout as Pages."""
import json
import mimetypes
import os
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.getenv("PORTAL_SHOTS", "/tmp/portal-views"))
WIDTHS = (360, 390, 430, 768, 820, 1024, 1440, 1920)
HOSTS = {"www", "explore", "projects"}


def serve(route):
    url = urlparse(route.request.url)
    host = url.hostname.split(".")[0]
    if host not in HOSTS or url.hostname != f"{host}.light-year.space":
        return route.abort()
    path = url.path
    if host in ("projects", "explore") and path in ("/", "/zh/"):
        path = f"/{host}{path}"
    if path.endswith("/"):
        path += "index.html"
    file = (ROOT / path.lstrip("/")).resolve()
    if not file.is_relative_to(ROOT) or not file.is_file():
        return route.fulfill(status=404, body="Not found")
    mime = "application/atom+xml" if path == "/atom.xml" else mimetypes.guess_type(path)[0]
    return route.fulfill(path=file, content_type=mime)


def check_scroll_companions(browser):
    """Fresh network requests, native orientation selection, cover and motion."""
    for key, name in (("www","home"),("explore","explore"),("projects","projects")):
        for lang in ("","zh/"):
            for w,h in ((1440,900),(1280,720),(1024,768),(390,844)):
                page=browser.new_page(viewport={"width":w,"height":h},
                                      reduced_motion="no-preference")
                page.set_default_timeout(6500)
                page.route("**/*",serve)
                requests=[]
                page.on("request",lambda req:requests.append(urlparse(req.url).path)
                        if "scroll" in req.url and ".webp" in req.url else None)
                page.goto(f"https://{key}.light-year.space/{lang}")
                img=page.locator("#night-backdrop img")
                actual=img.evaluate("async i=>{await i.decode();return [i.naturalWidth,i.naturalHeight,i.currentSrc]}")
                path=f"/home/art/{name}-scroll-wide.webp" if w>h else "/home/art/night-scroll.webp"
                assert actual[:2]==([1672,941] if w>h else [793,1983]),(key,lang,w,actual)
                assert urlparse(actual[2]).path==path and requests==[path],(key,lang,w,requests)
                box=img.bounding_box()
                assert abs(box["width"]/box["height"]-actual[0]/actual[1])<.015
                assert box["width"]>=w and box["height"]>=h,(key,lang,w,box)
                page.wait_for_function("document.querySelector('#night-backdrop').dataset.progress!==undefined")
                y0=img.bounding_box()["y"]
                page.evaluate("scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'})")
                page.wait_for_function("Number(document.querySelector('#night-backdrop').dataset.progress)>.8")
                box=img.bounding_box()
                assert box["x"]<=0 and box["x"]+box["width"]>=w-1
                assert box["y"]<=0 and box["y"]+box["height"]>=h-1
                assert 0<y0-box["y"]<=(33 if w>h else 5000),(key,lang,w,y0,box)
                field=page.locator("#night-atmosphere")
                before=field.evaluate("e=>e.toDataURL()")
                page.wait_for_function("before=>document.querySelector('#night-atmosphere').toDataURL()!==before",arg=before)
                page.locator("#starlight-switch").click()
                assert page.locator("#starlight-switch").get_attribute("aria-pressed")=="false"
                page.wait_for_function("document.querySelector('#night-backdrop').dataset.progress==='0.000'")
                page.wait_for_timeout(100)
                before=field.evaluate("e=>e.toDataURL()")
                page.wait_for_timeout(150)
                assert field.evaluate("e=>e.toDataURL()")==before
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                print(f"  {key} {lang or 'en'} {w}x{h}: {actual[:2]} {box['width']:.0f}x{box['height']:.0f}",flush=True)
                page.close()
        # A fresh reduced-motion preference disables the entire scene by default.
        page=browser.new_page(viewport={"width":1440,"height":900},reduced_motion="reduce")
        page.route("**/*",serve)
        page.goto(f"https://{key}.light-year.space/")
        assert page.locator("#starlight-switch").get_attribute("aria-pressed")=="false"
        page.wait_for_function("document.querySelector('#night-backdrop').dataset.progress==='0.000'")
        before=page.locator("#night-atmosphere").evaluate("e=>e.toDataURL()")
        page.wait_for_timeout(150)
        assert page.locator("#night-atmosphere").evaluate("e=>e.toDataURL()")==before
        page.close()
    print("Three native landscape companions and unchanged portrait art: 24 bilingual viewport/network/motion checks, three reduced-motion checks.",flush=True)


def check_home(page):
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.locator('.project').count()==4
    assert page.locator('.destination').count()==3
    assert page.evaluate("""() => ['featured','explore','projects','journal'].every((id,i,a) => !i || document.getElementById(a[i-1]).compareDocumentPosition(document.getElementById(id)) & Node.DOCUMENT_POSITION_FOLLOWING)""")
    assert page.locator('#learning,.desk-links').count()==0
    # The same published index produces the server-rendered Home journal shelf.
    assert page.locator('#journal .section-links a').count()==1
    assert page.locator("#posts .post").first.get_attribute("data-zh-href")
    assert page.locator('#posts .post').count()==3
    assert page.locator('#posts .post:first-child h3').evaluate("e=>getComputedStyle(e).color==='rgb(216, 181, 119)'")
    assert page.locator('#posts .post:not(:first-child) h3').evaluate_all("els=>els.every(e=>getComputedStyle(e).color==='rgb(226, 207, 167)')")
    assert page.locator('#posts .post:not(:first-child) p').evaluate_all("els=>els.every(e=>e.textContent.trim()&&getComputedStyle(e).display!=='none'&&getComputedStyle(e).color==='rgb(220, 226, 238)'&&e.getBoundingClientRect().height>0)")
    page.mouse.click(15,180)
    assert page.locator('.pointer-starlight').count()==0

    assert page.locator('#night-backdrop img').evaluate("i=>i.decode().then(()=>i.naturalWidth===793 && i.naturalHeight===1983)")
    assert page.locator('#night-backdrop').get_attribute('data-progress') in (None,'0.000')
    assert page.locator('#starlight-switch').get_attribute('aria-pressed')=='false'
    slider = page.locator('#orbit-time')
    assert slider.is_enabled()
    point = page.locator('[data-orbit-point="2"]')
    previous = point.get_attribute('cx')
    slider.fill('45' if slider.input_value()!='45' else '60')
    chosen = slider.input_value()
    assert point.get_attribute('cx') != previous
    assert chosen in page.locator('#orbit-day').inner_text()
    page.reload()
    assert slider.input_value() == chosen
    assert chosen in page.locator('#orbit-day').inner_text()
    assert page.locator('.landscape').evaluate("e=>getComputedStyle(e).transform")== 'none'
    page.evaluate('scrollTo(0,0)')
    page.locator("#open-search").click()
    for query in ("万国图志", "Lost Land"):
        page.fill("#query", query)
        suffix='' if page.locator("html").get_attribute("lang")=="en" else 'zh/'
        assert page.locator(f'#matches a[href="https://atlas.light-year.space/{suffix}"]').count() == 1
    # Each of the ten actual Learn entries is searchable in either language,
    # without inventing separate edition URLs for the shared course reader.
    learn_queries = (
        ("excel", "商业分析 Excel", "Excel for commercial analysis"),
        ("sql", "SQL 经营分析实战", "SQL for business analysis"),
        ("python", "Python 经营分析实战", "Python for business analysis"),
        ("power-bi", "Power BI 经营分析实战", "Power BI for business analysis"),
        ("project-management", "海外项目管理实战", "Managing an overseas rollout"),
        ("market-entry", "东南亚市场进入：证据实验室", "Southeast Asian market entry: evidence lab"),
        ("english", "自然英语", "English in practice"),
        ("japanese", "日语入门", "Japanese foundations"),
        ("career-roadmap", "四周求职技能路线", "Four weeks towards commercial competence"),
    )
    is_english = page.locator("html").get_attribute("lang") == "en"
    for route, zh_title, en_title in learn_queries:
        url = f"https://learn.light-year.space/{route}/"
        target = (ROOT / "learn" / route / "index.html").read_text()
        assert f'data-title-zh="{zh_title}"' in target and f'data-title-en="{en_title}"' in target
        for query in (zh_title, en_title):
            page.fill("#query", query)
            link = page.locator(f'#matches a[href="{url}"]')
            assert link.count() == 1, (query, url)
            assert link.locator("span").inner_text().startswith(en_title if is_english else zh_title)
    for query, route in (("Excel", "excel"), ("SQL", "sql"), ("Python", "python"),
                         ("PowerBI", "power-bi"), ("项目管理", "project-management"),
                         ("市场进入", "market-entry"), ("English", "english"),
                         ("日语", "japanese"), ("学习路线", "career-roadmap"),
                         ("非寿险", "non-life")):
        page.fill("#query", query)
        assert page.locator(f'#matches a[href="https://learn.light-year.space/{route}/"]').count() == 1
    # Published Career readers and the job radar must be discoverable as distinct
    # destinations in both language editions, not silently resolve to Learn labs.
    career_queries = (
        ("jobs/", "2027 校招岗位雷达", "2027 graduate job radar"),
        ("jobs/briefings/", "校招日报", "Graduate job briefings"),
        ("cases/business-performance/", "跨境业务经营分析", "Cross-border business performance"),
        ("cases/market-entry-project/", "东南亚市场进入与海外项目管理", "Southeast Asia market entry"),
    )
    for route, zh_title, en_title in career_queries:
        url = f"https://career.light-year.space/{route}"
        assert (ROOT / "career" / route / "index.html").is_file()
        for query in (zh_title, en_title):
            page.fill("#query", query)
            link = page.locator(f'#matches a[href="{url}"]')
            assert link.count() == 1, (query, url)
            assert link.locator("span").inner_text().startswith(en_title if is_english else zh_title)
    page.fill("#query", "真实数据")
    for route in ("cases/business-performance/", "cases/market-entry-project/"):
        assert page.locator(f'#matches a[href="https://career.light-year.space/{route}"]').count() == 1
    page.fill("#query", "Excel")
    search_edition = "en" if is_english else "zh"
    page.screenshot(path=OUT / f"home-search-excel-390-{search_edition}.png", animations="disabled")
    page.set_viewport_size({"width": 1440, "height": 900})
    page.fill("#query", "项目管理")
    page.screenshot(path=OUT / f"home-search-project-management-1440-{search_edition}.png", animations="disabled")
    page.set_viewport_size({"width": 390, "height": 844})
    page.fill("#query", "Excel for commercial analysis")
    page.keyboard.press("ArrowDown")
    assert page.locator('#matches a[href="https://learn.light-year.space/excel/"]').evaluate("a=>document.activeElement===a")
    page.keyboard.press("ArrowUp")
    assert page.locator("#query").evaluate("e=>document.activeElement===e")
    page.fill("#query", "Hello World")
    assert page.locator('#matches a[href="https://journal.light-year.space/2025/03/12/hello-world/"]').count() == 1
    page.fill("#query", "浮生录")
    assert page.locator("#matches a").count()
    page.keyboard.press("Escape")
    assert not page.locator("#finder").is_visible()
    page.locator("#menu-toggle").click()
    assert page.locator("#navigation").is_visible()
    edition = "en" if page.locator("html").get_attribute("lang") == "en" else "zh"
    page.screenshot(path=OUT / f"home-navigation-390-{edition}.png", animations="disabled")
    page.locator("#menu-toggle").click()
    play=page.locator('#orbit-play')
    play.click()
    assert play.get_attribute('aria-pressed')=='true'
    previous=slider.input_value()
    page.wait_for_function("previous => document.querySelector('#orbit-time').value !== previous",arg=previous)
    play.click()
    assert play.get_attribute('aria-pressed')=='false'
    previous=slider.input_value()
    page.wait_for_timeout(280)
    assert slider.input_value()==previous
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")


def check_motion(browser):
    page=browser.new_page(locale='en-US',viewport={'width':1440,'height':900},reduced_motion='no-preference')
    page.route("**/*",serve)
    page.goto("https://www.light-year.space/")
    page.mouse.click(40,180)
    page.wait_for_function("document.querySelector('#night-atmosphere').dataset.responseCount==='1'")
    pulse=page.locator('.pointer-starlight')
    assert pulse.count()==1
    assert pulse.evaluate("e=>getComputedStyle(e).pointerEvents")=='none'
    box=pulse.bounding_box()
    assert abs(box['x']+box['width']/2-40)<3 and abs(box['y']+box['height']/2-180)<3
    page.wait_for_timeout(180)
    page.screenshot(path=OUT/'home-click-star.png',animations='allow')
    page.mouse.click(48,240)
    page.mouse.click(56,300)
    assert page.locator('.pointer-starlight.with-meteor').count()==1
    page.wait_for_timeout(180)
    page.screenshot(path=OUT/'home-click-meteor.png',animations='allow')
    page.wait_for_function("document.querySelectorAll('.pointer-starlight').length===0")
    page.mouse.move(200,250)
    page.wait_for_function("Math.abs(parseFloat(document.querySelector('.hero').style.getPropertyValue('--hero-x'))) > 5")
    page.mouse.move(1200,330)
    page.wait_for_function("parseFloat(document.querySelector('.hero').style.getPropertyValue('--hero-x')) > 5")
    page.locator('.scroll-cue').click()
    page.wait_for_function("window.scrollY > 100")
    page.wait_for_function("parseFloat(document.querySelector('.hero').style.getPropertyValue('--hero-scroll')) > 10")
    assert page.locator('#starlight-switch').get_attribute('aria-pressed')=='true'
    page.evaluate("scrollTo({top:Math.round(document.getElementById('projects').getBoundingClientRect().top+scrollY-100),behavior:'instant'})")
    page.wait_for_function("Number(document.querySelector('#night-backdrop').dataset.progress) > .1")
    picture=page.locator('#night-backdrop img')
    box=picture.bounding_box()
    assert abs(box['width']/box['height']-1672/941)<.015
    assert picture.evaluate("i=>i.naturalWidth===1672 && i.naturalHeight===941 && i.currentSrc.includes('/home-scroll-wide.webp')")
    field=page.locator('#night-atmosphere')
    before=field.evaluate("e=>e.toDataURL()")
    page.wait_for_function("before=>document.querySelector('#night-atmosphere').toDataURL()!==before",arg=before)
    page.locator('#starlight-switch').click()
    assert page.locator('#starlight-switch').get_attribute('aria-pressed')=='false'
    page.mouse.click(40,300)
    assert page.locator('.pointer-starlight').count()==0
    before=field.evaluate("e=>e.toDataURL()")
    page.wait_for_timeout(180)
    assert field.evaluate("e=>e.toDataURL()")==before
    page.locator('#starlight-switch').click()
    assert page.locator('#starlight-switch').get_attribute('aria-pressed')=='true'
    page.close()
    tablet=browser.new_page(locale='zh-CN',viewport={'width':820,'height':1180},has_touch=True,is_mobile=True,reduced_motion='no-preference')
    tablet.route("**/*",serve)
    tablet.goto("https://www.light-year.space/zh/")
    tablet.touchscreen.tap(24,210)
    tablet.wait_for_function("document.querySelector('#night-atmosphere').dataset.responseCount==='1'")
    assert tablet.locator('.pointer-starlight').count()==1
    tablet.wait_for_timeout(160)
    tablet.screenshot(path=OUT/'home-tablet-touch-star.png',animations='allow')
    tablet.locator('.scroll-cue').tap()
    tablet.wait_for_function("window.scrollY > 100")
    tablet.wait_for_function("parseFloat(document.querySelector('.hero').style.getPropertyValue('--hero-scroll')) > 10")
    tablet.set_viewport_size({'width':820,'height':850})
    tablet.goto("https://www.light-year.space/zh/")
    tablet.locator('#night-backdrop img').evaluate("i=>i.decode()")
    # Actual viewport photographs of the art beside each room, with natural scroll parallax.
    for room in ('featured','projects','journal'):
        tablet.evaluate("(room)=>scrollTo({top:Math.round(document.getElementById(room).getBoundingClientRect().top+scrollY-88),behavior:'instant'})",room)
        tablet.wait_for_timeout(180)
        tablet.screenshot(path=OUT/f"artwork-tablet-{room}.png",animations="allow")
    tablet.evaluate("scrollTo({top:Math.round(document.querySelector('#explore').getBoundingClientRect().top+scrollY-100),behavior:'instant'})")
    tablet.wait_for_function("Number(document.querySelector('#night-backdrop').dataset.progress) > 0")
    tablet.wait_for_function("document.querySelector('#night-atmosphere').dataset.meteorActive==='true'")
    count=int(tablet.locator('#night-atmosphere').get_attribute('data-meteor-count'))
    # Record the actual changing canvas in one fixed viewport, not screenshots of successive scroll offsets.
    for frame in range(14):
        tablet.screenshot(path=OUT/f"home-motion-{frame:02d}.png",animations="allow")
        tablet.wait_for_timeout(90)
    tablet.wait_for_function("document.querySelector('#night-atmosphere').dataset.meteorActive==='false'",timeout=6000)
    tablet.wait_for_function("n=>Number(document.querySelector('#night-atmosphere').dataset.meteorCount)>n",arg=count,timeout=8000)
    tablet.locator('#orbit-play').tap()
    assert tablet.locator('#orbit-play').get_attribute('aria-pressed')=='true'
    before=tablet.locator('#orbit-time').input_value()
    tablet.wait_for_function("previous => document.querySelector('#orbit-time').value !== previous",arg=before)
    tablet.locator('#orbit-play').tap()
    assert tablet.locator('#orbit-play').get_attribute('aria-pressed')=='false'
    tablet.close()


def check_project_motion(browser):
    page=browser.new_page(locale='en-US',viewport={'width':1440,'height':900},reduced_motion='no-preference')
    page.route("**/*",serve)
    page.goto("https://projects.light-year.space/")
    assert page.locator('#night-backdrop img').evaluate("i=>i.decode().then(()=>i.naturalWidth===1672 && i.naturalHeight===941 && i.currentSrc.includes('/projects-scroll-wide.webp'))")
    page.mouse.click(26,180)
    page.wait_for_function("document.querySelector('#night-atmosphere').dataset.responseCount==='1'")
    assert page.locator('.pointer-starlight').count()==1
    page.wait_for_timeout(170)
    page.screenshot(path=OUT/'projects-click-star.png',animations='allow')
    page.locator('nav a[href="#finance"]').click()
    page.wait_for_function("location.hash==='#finance'")
    assert page.locator('nav a[href="#finance"]').get_attribute('aria-current')=='location'
    page.wait_for_function("Number(document.querySelector('#night-backdrop').dataset.progress)>.2")
    page.screenshot(path=OUT/'projects-scrolled-1440.png',animations='allow')
    page.wait_for_function("Number(document.querySelector('#night-atmosphere').dataset.meteorCount)>=1")
    # Review each artwork in a stationary, actually scrolled viewport rather
    # than a full-page capture that only paints the fixed sky in its first screen.
    for cat,name in (("science","orbit"),("history","clock"),("finance","capital"),("worldbuilding","compass")):
        page.evaluate("(cat)=>scrollTo({top:Math.max(0,Math.round(document.querySelector('#'+cat).getBoundingClientRect().top+scrollY-85)),behavior:'instant'})",arg=cat)
        sel=f'#{cat} .exhibit-motion'
        page.wait_for_function("(s)=>getComputedStyle(document.querySelector(s)).animationPlayState==='running'",arg=sel)
        assert page.locator(sel).evaluate("e=>getComputedStyle(e).animationName")==f'exhibit-{name}'
        page.locator(f'#{cat} .project h3').hover()
        page.wait_for_timeout(500)
        page.screenshot(path=OUT/f'gallery-{cat}-1440.png',animations='allow')
    page.locator('#starlight-switch').click()
    assert page.locator('#starlight-switch').get_attribute('aria-pressed')=='false'
    assert page.locator('.exhibit-motion').evaluate_all("els=>els.every(e=>getComputedStyle(e).animationPlayState==='paused')")
    page.close()
    tablet=browser.new_page(locale='zh-CN',viewport={'width':820,'height':1180},has_touch=True,is_mobile=True,reduced_motion='no-preference')
    tablet.route("**/*",serve)
    tablet.goto("https://projects.light-year.space/zh/")
    tablet.touchscreen.tap(16,185)
    tablet.wait_for_function("document.querySelector('#night-atmosphere').dataset.responseCount==='1'")
    tablet.wait_for_timeout(170)
    tablet.screenshot(path=OUT/'projects-tablet-star.png',animations='allow')
    tablet.evaluate("scrollTo({top:Math.round(document.querySelector('#history').getBoundingClientRect().top+scrollY-85),behavior:'instant'})")
    tablet.wait_for_function("getComputedStyle(document.querySelector('#history .exhibit-motion')).animationPlayState==='running'")
    tablet.screenshot(path=OUT/'gallery-tablet-zh.png',animations='allow')
    tablet.close()


def check_explore_motion(browser):
    page=browser.new_page(locale='en-US',viewport={'width':1440,'height':900},reduced_motion='no-preference')
    page.route("**/*",serve)
    page.goto("https://explore.light-year.space/")
    assert page.locator('#night-backdrop img').evaluate("i=>i.decode().then(()=>i.naturalWidth===1672 && i.naturalHeight===941 && i.currentSrc.includes('/explore-scroll-wide.webp'))")
    page.evaluate("document.fonts.ready")
    page.mouse.click(20,150)
    page.wait_for_function("document.querySelector('#night-atmosphere').dataset.responseCount==='1'")
    page.wait_for_timeout(150)
    page.screenshot(path=OUT/'explore-hero-star-1440.png',animations='allow')
    page.locator('.walk-cue').click()
    page.wait_for_function("scrollY>200")
    page.wait_for_function("Number(document.querySelector('#night-backdrop').dataset.progress)>.1")
    page.evaluate("scrollTo({top:Math.round(document.querySelector('.walk-scenes').getBoundingClientRect().top+scrollY-80),behavior:'instant'})")
    page.wait_for_function("document.querySelector('.walk-scenes').getBoundingClientRect().top<140")
    page.locator('.walk-scene').first.locator('.walk-node').hover()
    assert page.locator('.walk-scene').first.evaluate("e=>e.classList.contains('near-star')")
    page.wait_for_timeout(500)
    page.screenshot(path=OUT/'explore-scene-1440.png',animations='allow')
    page.locator('#starlight-switch').click()
    assert page.locator('#starlight-switch').get_attribute('aria-pressed')=='false'
    # Test future capacity in the ephemeral review browser only. No fake
    # links/content or test controls are ever committed to the public page.
    page.evaluate("""() => {
      const list=document.querySelector('.walk-scenes'), original=[...list.querySelectorAll('.walk-scene')];
      original.forEach(item=>{const copy=item.cloneNode(true);copy.removeAttribute('href');copy.removeAttribute('data-destination');copy.setAttribute('aria-hidden','true');list.append(copy)});
    }""")
    page.wait_for_function("document.querySelector('.walk-scenes').dataset.trailNodes==='8'")
    assert page.locator('.walk-trail path').get_attribute('d').count(' C ')==9
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.evaluate("""() => {const list=document.querySelector('.walk-scenes');[...list.querySelectorAll('.walk-scene')].slice(0,3).forEach(item=>{const copy=item.cloneNode(true);copy.removeAttribute('href');copy.removeAttribute('data-destination');copy.setAttribute('aria-hidden','true');list.append(copy)})}""")
    page.wait_for_function("document.querySelector('.walk-scenes').dataset.trailNodes==='11'")
    assert page.locator('.walk-trail path').get_attribute('d').count(' C ')==12
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert page.locator('.walk-scene').last.locator('img').bounding_box()['width']<390
    page.close()
    tablet=browser.new_page(locale='zh-CN',viewport={'width':820,'height':1180},has_touch=True,is_mobile=True,reduced_motion='no-preference')
    tablet.route("**/*",serve)
    tablet.goto("https://explore.light-year.space/zh/")
    tablet.touchscreen.tap(16,150)
    tablet.wait_for_function("document.querySelector('#night-atmosphere').dataset.responseCount==='1'")
    tablet.wait_for_timeout(180)
    tablet.screenshot(path=OUT/'explore-tablet-star.png',animations='allow')
    tablet.locator('.walk-cue').tap()
    tablet.wait_for_function("scrollY>200")
    tablet.evaluate("scrollTo({top:Math.round(document.querySelector('.walk-scenes').getBoundingClientRect().top+scrollY-80),behavior:'instant'})")
    tablet.wait_for_function("scrollY>=Math.min(document.documentElement.scrollHeight-innerHeight, Math.round(document.querySelector('.walk-scenes').getBoundingClientRect().top+scrollY-80))-2")
    tablet.wait_for_timeout(1000)
    tablet.screenshot(path=OUT/'explore-tablet-scroll.png',animations='allow')
    # The existing three actual experiences are reachable; the portal links
    # preserve the original URLs and the browser language preference.
    tablet.locator('.walk-scene[data-destination="orrery"]').tap()
    tablet.wait_for_url('https://explore.light-year.space/orrery/')
    assert tablet.locator('body').get_attribute('data-lab')=='orrery'
    tablet.close()

def check_about_motion(browser):
    page = browser.new_page(locale="en-US", reduced_motion="no-preference")
    page.route("**/*", serve)
    for width,height in ((1440,900),(1280,800),(1024,768),(390,844)):
        page.set_viewport_size({"width":width,"height":height})
        page.goto("https://www.light-year.space/about/")
        page.wait_for_function("document.querySelector('.about-nightscape').dataset.ready==='true'")
        bg=page.locator(".about-nightscape")
        assert bg.get_attribute("data-artwork")==("landscape" if width>height else "portrait")
        assert page.locator(".about-nightscape img").evaluate("i=>Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height-i.naturalWidth/i.naturalHeight)<.02")
        canvas=page.locator("#night-atmosphere")
        island=page.locator("#about-island-motion")
        before=bg.bounding_box()
        page.evaluate("window.scrollTo(0,document.body.scrollHeight)")
        assert page.locator(".about-portrait").evaluate("e=>e.getBoundingClientRect().bottom<0")
        assert bg.bounding_box()==before
        assert page.locator(".blog-header").evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)' && getComputedStyle(e).backgroundImage==='none' && getComputedStyle(e).boxShadow==='none' && getComputedStyle(e).backdropFilter==='none'")
        # The original shared Home meteor/twinkle engine is actually alive.
        page.wait_for_function("Number(document.querySelector('#night-atmosphere').dataset.meteorCount)>=1")
        sample="e=>e.toDataURL()"
        first=canvas.evaluate(sample)
        leaf_first=island.evaluate(sample)
        art=page.locator(".about-nightscape img")
        flow=art.evaluate("e=>getComputedStyle(e).translate")
        glow=bg.evaluate("e=>getComputedStyle(e,'::before').opacity")
        page.wait_for_timeout(1300)
        assert canvas.evaluate(sample)!=first
        assert island.evaluate(sample)!=leaf_first
        assert art.evaluate("e=>getComputedStyle(e).translate")!=flow
        assert bg.evaluate("e=>getComputedStyle(e,'::before').opacity")!=glow
        page.screenshot(path=OUT/f"about-background-{width}-a.png")
        page.wait_for_timeout(1100)
        page.screenshot(path=OUT/f"about-background-{width}-b.png")
        page.locator("#about-motion").evaluate("b=>b.click()")
        assert bg.get_attribute("data-motion")=="paused"
        still=canvas.evaluate(sample)
        leaf_still=island.evaluate(sample)
        page.wait_for_timeout(800)
        assert canvas.evaluate(sample)==still
        assert island.evaluate(sample)==leaf_still
        assert art.evaluate("e=>getComputedStyle(e).animationPlayState")=="paused"
        assert bg.evaluate("e=>getComputedStyle(e,'::before').animationPlayState")=="paused"
        page.locator("#about-motion").evaluate("b=>b.click()")
        assert bg.get_attribute("data-motion")=="playing"
        page.wait_for_timeout(250)
        assert canvas.evaluate(sample)!=still
        assert island.evaluate(sample)!=leaf_still
        # A blank tap generates the same Home diffraction star, no navigation.
        page.mouse.click(6,height//2)
        assert page.locator(".pointer-starlight").count()==1
        assert int(canvas.get_attribute("data-response-count"))>=1
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_function("document.querySelector('.about-nightscape').dataset.motion==='paused'")
        assert art.evaluate("e=>getComputedStyle(e).animationName")=="none"
        page.emulate_media(reduced_motion="no-preference")
    page.close()
    print("About fixed original star painting, actual Home meteors/click feedback, drifting nebula, pause and reduced motion on desktop and mobile.",flush=True)

def check_edition(page, key, lang):
    host = "www" if key == "about" else key
    origin = f"https://{host}.light-year.space/"
    suffix = "about/" if key == "about" else ""
    url = origin + lang + suffix
    page.goto(url + "?ref=preview")
    page.evaluate("document.fonts.ready")
    page.evaluate("""async () => {
      const images = [...document.images];
      images.forEach(img => img.loading = 'eager');
      await Promise.all(images.map(img => img.decode()));
    }""")
    assert page.locator("html").get_attribute("lang") == ("zh-Hans" if lang else "en")
    assert page.locator('link[rel="canonical"]').get_attribute("href") == url
    if key == "projects":
        assert page.locator("nav a").count()==4
        for cat,host in (("science","universe"),("history","epoch"),("finance","finance"),("worldbuilding","atlas")):
            assert page.locator(f'nav a[href="#{cat}"]').count()==1
            assert page.locator(f'#{cat} .project[href="https://{host}.light-year.space/{lang}"]').count()==1
        assert page.locator('footer a').count()==0
        assert page.locator('#project-gallery-style').count()==1
        assert page.locator('#project-gallery-script').count()==1
        assert page.locator('.exhibit-motif').count()==4
        assert page.locator('.exhibit-motif').evaluate_all("els=>els.every(e=>e.getAttribute('aria-hidden')==='true' && getComputedStyle(e).pointerEvents==='none')")
        assert page.locator('.exhibit-motion').evaluate_all("els=>els.every(e=>getComputedStyle(e).animationName==='none')")
        assert page.locator('#projects .project h3').evaluate_all("els=>els.map(e=>getComputedStyle(e).color)")==['rgb(215, 232, 255)','rgb(240, 199, 151)','rgb(224, 226, 244)','rgb(234, 210, 164)']

    elif key == "explore":
        assert page.locator('nav a').count()==1
        assert page.locator('footer a').count()==0
        assert page.locator('.walk-scene').count()==4
        assert page.locator('.walk-hero img').get_attribute('src')=='/home/art/light-year.webp'
        assert page.locator('.walk-scene').evaluate_all("els=>els.map(e=>e.dataset.destination)")==['orrery','harbor','postcards','matchday']
        assert page.locator('.walk-scene').evaluate_all("els=>els.every(e=>e.href===`https://explore.light-year.space/${e.dataset.destination}/${e.dataset.destination==='matchday'&&document.documentElement.lang==='zh-Hans'?'zh/':''}`)")
        assert page.locator('#explore-walk-style').count()==1 and page.locator('#explore-walk-script').count()==1
        page.wait_for_function("document.querySelector('.walk-scenes').dataset.trailNodes==='4'")
        assert page.locator('.walk-trail path').get_attribute('d').count(' C ')==5
    else:
        assert page.locator("nav a").count() == 7
        for room in ("learn", "career"):
            assert page.locator(f'nav a[href="https://{room}.light-year.space/{lang}"]').count() == 1
        if key == "www":assert page.locator('footer a').count()==0
    if key == "about":
        assert page.locator('#about-room-style').text_content().strip()==(ROOT/'about/about.css').read_text().strip()
        assert page.locator('link[href*="/about/about.css"]').count()==0
        assert page.locator('h1').inner_text()==("你好，我是 Isaac。" if lang else "Hello, I’m Isaac.")
        assert page.locator('.about-cover blockquote').text_content()==("希望有一天，我也能像光一样走得那么远。" if lang else "I hope one day I can travel as far as light.")
        quote_font="LY Running Script" if lang else "LY Chancery"
        assert page.locator('.about-cover blockquote').evaluate("(e,f)=>getComputedStyle(e).fontFamily.includes(f)",quote_font)
        assert page.locator('.about-world>p:not(.eyebrow)').evaluate("(e,f)=>getComputedStyle(e).fontFamily.includes(f)",quote_font)
        assert not page.locator('.about-copy:not(.about-world)>p:not(.eyebrow)').first.evaluate("e=>getComputedStyle(e).fontFamily.includes('LY Running Script')")
        assert page.locator('.about-copy').count()==3
        assert page.locator('.about-career-link').get_attribute('href')=='https://career.light-year.space/projects/profile/'
        assert page.locator('.about-career-link img').evaluate("async i=>{await i.decode();return i.naturalWidth===900&&i.naturalHeight===600&&i.src.includes('/about/career-departure.webp?v=')}")
        assert page.locator('.about-nightscape img').evaluate("i=>matchMedia('(orientation:landscape)').matches ? i.naturalWidth===1672 && i.naturalHeight===941 && i.currentSrc.includes('/about/moonlit-island-wide.webp?v=') : i.naturalWidth===1024 && i.naturalHeight===1536 && i.currentSrc.includes('/about/moonlit-island.webp?v=')")
        page.wait_for_function("document.querySelector('.about-nightscape').dataset.ready==='true'")
        assert page.locator('.about-nightscape').get_attribute('data-motion')=='paused'
        assert page.locator('.about-portrait img').evaluate("i=>i.naturalWidth>0 && i.src.endsWith('/about/isaac-avatar.webp')")
        assert page.locator('.about-atlas img').evaluate("i=>i.naturalWidth>0 && i.src.includes('/home/art/lost-land-atlas-cover.webp')")
        assert page.locator('.about-first').get_attribute('href')=='https://journal.light-year.space/2025/03/12/First-Day/'
        assert page.locator('.about-atlas').get_attribute('href')==f'https://atlas.light-year.space/{lang}'
        assert page.locator('footer a').count()==0
        assert page.locator('footer').inner_text().strip()==page.evaluate("'© '+new Date().getFullYear()+' Isaac Cheney'")
        assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
        assert page.locator('.about-cover').evaluate("e=>getComputedStyle(e).backgroundImage")=='none'
        assert page.locator('.about-portrait img').evaluate("e=>getComputedStyle(e).animationName")=='none'
    for width in ((320,*WIDTHS) if key == "about" else WIDTHS):
        page.set_viewport_size({"width": width, "height": 850})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (url, width, page.evaluate("() => [...document.querySelectorAll('body *')].filter(e=>{let r=e.getBoundingClientRect();return r.width>0&&(r.right>innerWidth+1||r.left< -1)&&!e.closest('#night-backdrop,#night-atmosphere,svg')}).slice(0,10).map(e=>[e.tagName,e.className,Math.round(e.getBoundingClientRect().right)])"))
        if key == "www":
            # The Home display layer uses genuinely loaded local script fonts,
            # not a simulated font name or a screenshot of text.
            expected_title="Light Year Navigation Tangerine"
            heading_face="Light Year Home Script" if lang else expected_title
            assert page.locator('#site-title').evaluate("(e,f)=>getComputedStyle(e).fontFamily.includes(f)",expected_title)
            assert page.locator('.wish').evaluate("(e,f)=>getComputedStyle(e).fontFamily.includes(f)",heading_face)
            assert page.locator('.section-head h2').evaluate_all("(els,f)=>els.every(e=>getComputedStyle(e).fontFamily.includes(f))",heading_face)
            for selector in ('#featured h3','#explore .destination h3','#projects .project h3'):
                for title in page.locator(selector).all():
                    expected=expected_title if title.evaluate("e=>e.matches(':lang(en)')") else heading_face
                    assert title.evaluate("(e,f)=>getComputedStyle(e).fontFamily.includes(f)",expected),(url,width,selector)
            assert page.evaluate("""async()=>{
              const els=[...document.querySelectorAll('#site-title,.wish,.section-head h2,#featured h3,#explore .destination h3,#projects .project h3')];
              for(const e of els){const c=getComputedStyle(e),family=c.fontFamily.split(',')[0];
                if(!(await document.fonts.load(c.fontWeight+' '+c.fontSize+' '+family,e.textContent)).length)return false;
                if(!document.fonts.check(c.fontWeight+' '+c.fontSize+' '+family,e.textContent))return false;
                const range=document.createRange();range.selectNodeContents(e);
                const block=e.getBoundingClientRect();
                if([...range.getClientRects()].some(r=>r.left<block.left-2||r.right>block.right+2||r.left< -1||r.right>innerWidth+1))return false;
              }
              const title=document.querySelector('#site-title').getBoundingClientRect(),wish=document.querySelector('.wish').getBoundingClientRect(),buttons=document.querySelector('.paths').getBoundingClientRect(),hero=document.querySelector('.hero').getBoundingClientRect();
              return title.bottom<=wish.top+1&&wish.bottom<=buttons.top+1&&buttons.bottom<=hero.bottom&&title.top>=hero.top;
            }"""),(url,width,'actual font loading and text bounds')
            if lang:
                assert page.locator('#featured p').evaluate("e=>getComputedStyle(e).fontFamily.includes('Songti SC')")
                assert page.locator('#journal .post h3').first.evaluate("e=>getComputedStyle(e).fontFamily.includes('Songti SC')&&!getComputedStyle(e).fontFamily.includes('Home Script')")
            else:
                assert not page.locator('#journal .post h3').first.evaluate("e=>getComputedStyle(e).fontFamily.includes('Navigation Tangerine')")
            if width in (390,1440):
                page.screenshot(path=OUT/f"home-poetry-{width}-{'zh' if lang else 'en'}.png",animations="disabled")
            # Regression: decorative layers must NEVER take up document flow,
            # even when visiting an existing page with cached external assets.
            assert page.locator('#night-backdrop').evaluate("e=>getComputedStyle(e).position")== 'fixed'
            assert page.locator('#night-atmosphere').evaluate("e=>getComputedStyle(e).position")== 'fixed'
            assert page.locator('.hero').evaluate("e=>e.getBoundingClientRect().top") <= 100, (url,width)
            assert page.locator('#night-backdrop').evaluate("e=>e.getBoundingClientRect().width") == width
            assert page.locator('#featured .section-head h2').evaluate("e=>getComputedStyle(e).color")== 'rgb(216, 181, 119)'
            assert page.locator('#featured .atlas-plate h3').evaluate("e=>getComputedStyle(e).color")=='rgb(234, 210, 164)'
            assert page.locator('#projects .project h3').evaluate_all("els=>els.map(e=>getComputedStyle(e).color)")==['rgb(215, 232, 255)','rgb(240, 199, 151)','rgb(224, 226, 244)']
            assert page.locator('#explore .destination h3').evaluate_all("els=>els.map(e=>getComputedStyle(e).color)")==['rgb(220, 234, 255)','rgb(240, 202, 155)','rgb(243, 227, 186)']
            assert page.locator('.exhibit-motif').count()==0

            assert page.locator('#nightfall-style').count()==1 and page.locator('#nightfall-script').count()==1
            assert page.locator('link[href*="nightfall.css"],script[src*="nightfall.js"]').count()==0
        if key == "projects":
            assert page.locator('#night-backdrop').evaluate("e=>getComputedStyle(e).position")=='fixed'
            assert page.locator('#night-atmosphere').evaluate("e=>getComputedStyle(e).position")=='fixed'
            assert page.locator('h1').evaluate("e=>getComputedStyle(e).color")=='rgb(231, 198, 136)'
            assert page.locator('#projects .project img').evaluate_all("els=>els.every(e=>e.naturalWidth===1774 && Math.abs(e.getBoundingClientRect().width/e.getBoundingClientRect().height-2)<.025 && getComputedStyle(e).objectFit==='contain')")
            assert page.locator('#projects .project').evaluate_all("els=>els.every(e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)')")
            if width>=768:
                assert page.locator('#science img').bounding_box()['x']<page.locator('#science h3').bounding_box()['x']
                assert page.locator('#history img').bounding_box()['x']>page.locator('#history h3').bounding_box()['x']
        if key == "explore":
            assert page.locator('#night-backdrop').evaluate("e=>getComputedStyle(e).position")=='fixed'
            assert page.locator('#night-atmosphere').evaluate("e=>getComputedStyle(e).position")=='fixed'
            assert page.locator('.walk-hero').evaluate("e=>e.getBoundingClientRect().top") <= 100
            assert page.locator('.walk-title h1').evaluate("e=>getComputedStyle(e).color")=='rgb(231, 198, 136)'
            assert page.locator('.walk-scene img').evaluate_all("els=>els.every(e=>e.naturalWidth>0 && Math.abs(e.getBoundingClientRect().width/e.getBoundingClientRect().height-e.naturalWidth/e.naturalHeight)<.03)")
            assert page.locator('.walk-scene').evaluate_all("els=>els.every(e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)')")
            assert page.locator('.walk-copy h2').evaluate_all("els=>els.map(e=>getComputedStyle(e).color)")==['rgb(220, 234, 255)','rgb(240, 202, 155)','rgb(243, 227, 186)','rgb(217, 237, 255)']
            assert page.locator('.walk-scene').evaluate_all("els=>els.every(e=>getComputedStyle(e,'::before').backgroundImage.includes('radial-gradient') && getComputedStyle(e,'::before').display==='block' && getComputedStyle(e,'::before').maskImage.includes('linear-gradient'))")
            assert page.locator('.walk-node svg').evaluate_all("els=>els.every(e=>e.getBoundingClientRect().width>=18)")

            if width>=768:
                assert page.locator('.walk-scene').nth(0).locator('img').bounding_box()['x']<page.locator('.walk-scene').nth(0).locator('h2').bounding_box()['x']
                assert page.locator('.walk-scene').nth(1).locator('img').bounding_box()['x']>page.locator('.walk-scene').nth(1).locator('h2').bounding_box()['x']
            assert page.locator('nav').bounding_box()['y']<75
        if key == "www" and width >= 768:
            assert page.locator('#featured img').bounding_box()['width'] <= width*.66
            for picture in page.locator('#projects .project img').all():
                box=picture.bounding_box()
                assert box['width'] <= width*.42 and abs(box['width']/box['height']-2)<.03
        if key=="about":
            assert page.locator('.about-portrait img, .about-atlas img, .about-career-link img').evaluate_all("els=>els.every(i=>getComputedStyle(i).objectFit==='contain' && Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height - i.naturalWidth/i.naturalHeight)<.025)")
            if width<=760:
                assert page.locator('.about-portrait').bounding_box()['width']<=190
            assert page.locator('.blog-header').evaluate("e=>getComputedStyle(e).position")=='relative'
            assert page.locator('.blog-header').evaluate("e=>getComputedStyle(e).borderBottomWidth")=='0px'
            active=page.locator('#about-navigation a[aria-current]')
            assert active.evaluate("e=>getComputedStyle(e).textDecorationLine")=='none'
            assert active.evaluate("e=>getComputedStyle(e,'::after').opacity")=='1'
            if lang:
                page.evaluate("document.fonts.load('25px LY Running Script','首页探索博客项目学习远航关于')")
                assert page.evaluate("document.fonts.check('25px LY Running Script','首页探索博客项目学习远航关于')")
                assert active.evaluate("e=>getComputedStyle(e).fontFamily.includes('LY Running Script')")
            else:
                page.evaluate("document.fonts.load('700 30px LY Chancery','Home Explore Journal Projects Learn Career About')")
                assert page.evaluate("document.fonts.check('700 30px LY Chancery','Home Explore Journal Projects Learn Career About')")
                assert active.evaluate("e=>getComputedStyle(e).fontFamily.includes('LY Chancery')")
            assert page.locator('.blog-nav').bounding_box()['height']==(66 if width<=760 else 74 if width<=1080 else 82)
            assert page.locator('.blog-brand img').bounding_box()['width']==(31 if width<=760 else 34 if width<=1080 else 39)
            assert page.locator('#blog-language').evaluate("e=>getComputedStyle(e,'::before').display!=='none' && getComputedStyle(e,'::before').maskImage!=='none'")
            assert page.locator('#about-navigation a').count()==7
            menu=page.locator('#about-menu')
            nav=page.locator('#about-navigation')
            if width<=900:
                assert menu.is_visible() and not nav.is_visible()
                menu.press("Enter")
                assert menu.get_attribute('aria-expanded')=='true' and nav.is_visible()
                assert nav.locator('a').evaluate_all("els=>els.every(a=>{let r=a.getBoundingClientRect();return r.width>0&&r.left>=0&&r.right<=innerWidth})")
                if width in (390,820):
                    page.screenshot(path=OUT/f"about-menu-{width}-{lang.rstrip('/') or 'en'}.png",animations="disabled")
                menu.press("Escape")
                assert not nav.is_visible() and menu.get_attribute('aria-expanded')=='false'
                assert menu.evaluate("e=>document.activeElement===e")
                menu.press("Space")
                page.locator('.back-link').focus()
                assert not nav.is_visible() and menu.get_attribute('aria-expanded')=='false'
            else:
                assert not menu.is_visible() and nav.is_visible()
            if lang:
                paragraph=page.locator('.about-copy[aria-labelledby=origin-title]>p:not(.eyebrow)')
                assert paragraph.inner_text()=='我喜欢技术，也喜欢遥远的星空。选第一个域名时，我把这两个爱好放在了一起。这里有我的学习随笔，也有一些从好奇心开始的小项目。'
                lines=paragraph.evaluate("""e=>{const n=e.firstChild,rows=new Map();for(let i=0;i<n.length;i++){const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const y=Math.round(r.getBoundingClientRect().top);rows.set(y,(rows.get(y)||'')+n.textContent[i]);}return [...rows.values()]}""")
                assert lines and len(lines[-1].strip())>=3, (width,lines)
            if width>=768:
                assert page.locator('.about-intro').bounding_box()['x'] < page.locator('.about-portrait').bounding_box()['x']
                assert page.locator('.about-copy h2').first.bounding_box()['x'] < page.locator('.about-copy>p:not(.eyebrow)').first.bounding_box()['x']
            if width in (360,390,820,1440):
                edition=lang.rstrip('/') or 'en'
                page.evaluate("window.scrollTo(0,0)")
                page.wait_for_function("!document.querySelector('.blog-header').classList.contains('scrolled')")
                assert page.locator('.blog-header').evaluate("e=>getComputedStyle(e).backgroundColor")=='rgba(0, 0, 0, 0)'
                page.screenshot(path=OUT/f"about-{width}-{edition}.png",animations="disabled")
                page.evaluate("window.scrollTo(0,40)")
                page.wait_for_function("document.querySelector('.blog-header').classList.contains('scrolled')")
                assert page.locator('.blog-header').evaluate("e=>{const s=getComputedStyle(e);return s.backgroundColor==='rgba(0, 0, 0, 0)' && s.backgroundImage==='none' && s.boxShadow==='none' && s.backdropFilter==='none' && s.borderBottomWidth==='0px'}")
                page.screenshot(path=OUT/f"about-nav-scroll-{width}-{edition}.png",animations="disabled")
                page.locator('.about-world').scroll_into_view_if_needed()
                page.screenshot(path=OUT/f"about-world-{width}-{edition}.png",animations="disabled")
                page.locator('.about-career').scroll_into_view_if_needed()
                page.screenshot(path=OUT/f"about-career-{width}-{edition}.png",animations="disabled")
                page.evaluate("window.scrollTo(0,0)")
        elif width in (390, 1440) or (key in ("www","projects","explore") and width == 820):
            page.screenshot(path=OUT / f"{key}-{width}-{lang.rstrip('/') or 'en'}.png",
                            full_page=True, animations="disabled")
            if key == "www" and width == 1440:
                page.screenshot(path=OUT / f"home-navigation-1440-{lang.rstrip('/') or 'en'}.png", animations="disabled")
    if key == "www":
        check_home(page)
    if key == "explore":
        page.locator('[data-passport]').click()
        assert page.locator('.passport-dialog').is_visible()
        assert page.locator('.passport-dialog .seal-row').count()==3
        page.locator('.passport-dialog button').click()
    page.locator("#language,#blog-language").click()
    page.wait_for_url(origin + ("" if lang else "zh/") + suffix + "?ref=preview")
    print("Passed", url, flush=True)


def check_matchday(browser):
    """Real native Matchday entrance, standalone sections and data routes."""
    expected=len(json.loads((ROOT/"matchday/fixtures.json").read_text())["matches"])
    for width in (390,820,1440):
        for lang in ("","zh/"):
            page=browser.new_page(viewport={"width":width,"height":844},locale="zh-CN",reduced_motion="reduce")
            page.route("**/*",serve)
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto("https://explore.light-year.space/"+lang,wait_until="domcontentloaded")
            destination=page.locator('.walk-scene[data-destination="matchday"]')
            assert destination.count()==1
            destination.click()
            root="https://explore.light-year.space/matchday/"+lang
            page.wait_for_url(root)
            assert page.locator("h1").inner_text()==("球场之夜" if lang else "Matchday")
            for team in ("city","united"):
                # Actual overview links must work, not inert club labels.
                if team=="united":page.goto(root,wait_until="domcontentloaded")
                link=page.locator(f'a[href$="{team}/"]').first
                assert link.is_visible(),(lang,width,team)
                link.click()
                page.wait_for_url(root+team+"/")
                assert page.locator("h1").is_visible()
            page.goto(root,wait_until="domcontentloaded")
            for room in ("","calendar/","season/","archive/","city/","united/"):
                if room:page.goto(root+room,wait_until="domcontentloaded")
                assert page.locator("html").get_attribute("lang")==("zh-Hans" if lang else "en")
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(width,lang,room)
                assert page.evaluate("window.MATCHDAY_DATA.matches.length")==expected
                assert page.evaluate("window.MATCHDAY_DATA.matches.every(m=>[m.home_id,m.away_id].every(id=>/[\\u3400-\\u9fff]/.test(window.MATCHDAY_CLUB_NAMES_ZH[id]||'')))")
                assert page.locator('h1').is_visible()
                assert page.locator("#language").is_visible()
                assert page.evaluate("getComputedStyle(document.querySelector('.scene'),'::before').animationName")=='none'
                art=page.evaluate("getComputedStyle(document.querySelector('.scene'),'::before').backgroundImage")
                expected_art={'':'home-dual-lights.webp','calendar/':'calendar-lights.webp','season/':'season.webp','archive/':'archive-memory.webp','city/':'city.webp','united/':'united.webp'}[room]
                assert expected_art in art,(room,art)
                if room in ('city/','united/'):
                    club='manchester-city' if room=='city/' else 'manchester-united'
                    # Recalculate coverage from the raw fixture and overlay, independently
                    # of the UI's aggregate functions; null and reported zero differ.
                    expected_record=page.evaluate("""id=>{
                        const m=window.MATCHDAY_DATA.matches.filter(m=>m.status==='finished'&&m.score?.ft&&(m.home_id===id||m.away_id===id));
                        const overlay=window.MATCHDAY_OVERLAY.matches,side=x=>x.home_id===id?'home':'away';
                        const own=(o,k)=>Object.prototype.hasOwnProperty.call(o||{},k);
                        const val=(x,k)=>{const o=overlay[x.id]||{},v=own(o.statistics,k)?o.statistics[k]:x.statistics?.[k];return Array.isArray(v)?v[side(x)==='home'?0:1]:v?.[side(x)]};
                        const valid=x=>typeof x==='number'&&Number.isFinite(x)&&x>=0;
                        const lineup=m.filter(x=>{const o=overlay[x.id]||{},v=own(o.lineups,side(x))?o.lineups[side(x)]:x.lineups?.[side(x)];return Array.isArray(v)&&v.length===11}).length;
                        const stats=m.filter(x=>[...new Set([...Object.keys(x.statistics||{}),...Object.keys(overlay[x.id]?.statistics||{})])].some(k=>valid(val(x,k)))).length;
                        const values=m.map(x=>val(x,'shots')).filter(valid);
                        const recent=m.slice().sort((a,b)=>(a.kickoff_utc||a.date).localeCompare(b.kickoff_utc||b.date)||a.id.localeCompare(b.id)).slice(-5).map(x=>x.id);
                        return {n:m.length,lineup,stats,shots:values.length,mean:values.length?(values.reduce((a,b)=>a+b,0)/values.length).toFixed(1):'—',recent};
                    }""",club)
                    assert page.locator('.form-game').evaluate_all("els=>els.map(e=>e.dataset.match)")==expected_record['recent']
                    crest=page.evaluate("id=>Boolean(window.MATCHDAY_CRESTS?.[id]||window.MATCHDAY_OVERLAY.crests?.[id]||window.MATCHDAY_DATA.crests?.[id])",club)
                    if crest:
                        badge=page.locator('.club-cover h1 img[data-crest]')
                        assert badge.count()==1 and badge.get_attribute('referrerpolicy')=='no-referrer'
                    assert page.locator('.club-cover h1 .badge-fallback').count()==1
                    assert page.locator('[data-coverage="lineup"] strong').inner_text().split()[0]==str(expected_record['lineup'])
                    assert page.locator('[data-coverage="statistics"] strong').inner_text().split()[0]==str(expected_record['stats'])
                    assert page.locator('[data-stat="shots"] [data-sample]').get_attribute('data-sample')==str(expected_record['shots'])
                    assert page.locator('[data-stat="shots"] [data-mean]').get_attribute('data-mean')==expected_record['mean']
                    if expected_record['shots']:
                        page.locator('[data-stat="shots"] a').click()
                        page.wait_for_url('**/archive/?*metric%3Ashots*')
                        assert page.locator('#archiveClub').input_value()==club
                        assert page.locator('#archiveEvidence').input_value()=='metric:shots'
                        assert page.locator('#archiveResults [data-match]').count()==expected_record['shots']
            # The Jan 1 UTC fixture is a verified result, not an old scheduled
            # placeholder. The calendar starts at the actual local date.
            from datetime import datetime, timezone
            page.clock.set_fixed_time(datetime(2027,1,2,12,tzinfo=timezone.utc))
            page.goto(root+'calendar/',wait_until='domcontentloaded')
            assert page.locator('button.day[data-day="2027-01-02"]').get_attribute('aria-current')=='true'
            page.locator('button.day[data-day="2027-01-01"]').click()
            result=page.locator('#calendarResults [data-match="premier-league-leeds-united-everton"]')
            assert result.locator('.score').inner_text()=='3 – 1'
            assert ('已完赛' if lang else 'Finished') in result.inner_text()
            result.click()
            page.wait_for_url('**/archive/?match=premier-league-leeds-united-everton*')
            assert page.locator('#matchDetail .fixture-title .score').inner_text()=='3 – 1'
            assert page.locator('#matchDetail a[href="https://www.premierleague.com/en/news/4815157/report"]').count()>=1
            # Published zero is not missing; the official fixture has two actual
            # XIs. Remove one side only in this isolated browser to test defensive
            # rendering of legitimately incomplete records, not a published claim.
            page.goto(root+'archive/?match=premier-league-manchester-united-sunderland',wait_until='domcontentloaded')
            assert page.locator('[data-metric="shots_on_target"] [data-side="away"]').inner_text()=='0'
            assert page.locator('.lineup-side[data-side="home"] li').count()==11
            assert page.locator('.lineup-side[data-side="away"] li').count()==11
            assert page.locator('.lineup-side .field-ref').count()>=2
            assert page.locator('[data-metric="shots_on_target"] .field-ref').count()>0
            page.evaluate("""()=>{const m=window.MATCHDAY_OVERLAY.matches['premier-league-manchester-united-sunderland'];m.lineups.away=null;renderMatch()}""")
            assert page.locator('.lineup-side[data-side="home"] li').count()==11
            assert page.locator('.lineup-side[data-side="away"] li').count()==0
            assert page.locator('.pitch').count()==0
            # Use genuine published formations if present in this edition.
            formation_match=page.evaluate("()=>Object.entries(window.MATCHDAY_OVERLAY.matches).find(([id,m])=>Object.values(m.formation||{}).some(Boolean))?.[0]||null")
            if formation_match:
                page.goto(root+'archive/?match='+formation_match,wait_until='domcontentloaded')
                assert page.locator('.lineup-formation strong').first.inner_text()!='—'
                assert page.locator('.lineup-formation .field-ref').count()>=1
                assert page.locator('.pitch').count()==0
            assert not errors,errors
            page.close()
    # New independently verified evidence: UEFA source, partial paired metric,
    # shootout exclusion and late goals. Test direct URLs as actually served.
    for lang in ("","zh/"):
        page=browser.new_page(viewport={"width":390 if lang else 1440,"height":844},reduced_motion="reduce")
        page.route("**/*",serve)
        root="https://explore.light-year.space/matchday/"+lang
        page.goto(root+"archive/?match=champions-league-rb-leipzig-manchester-city-matchday-4",wait_until="domcontentloaded")
        assert page.locator('[data-metric="shots"] [data-side="home"]').inner_text()=="14"
        assert page.locator('[data-metric="shots"] [data-side="away"]').inner_text()=="13"
        assert "2049619_fr.pdf" in page.locator('[data-metric="shots"] .field-ref').first.get_attribute("href")
        assert page.locator('.event-track .event').count()==5
        page.goto(root+"archive/?match=champions-league-manchester-united-roma-matchday-4",wait_until="domcontentloaded")
        assert page.locator('[data-metric="shots"] [data-side="home"]').inner_text()=="15"
        assert "2049609_FR.pdf" in page.locator('[data-metric="shots"] .field-ref').first.get_attribute("href")
        page.goto(root+"archive/?match=premier-league-manchester-city-brighton-hove-albion",wait_until="domcontentloaded")
        assert page.locator('[data-metric="shots"] [data-side="home"]').inner_text()=="21"
        assert page.locator('[data-metric="shots"] [data-side="away"]').inner_text()=="—"
        page.goto(root+"archive/?match=efl-cup-manchester-city-brighton-hove-albion",wait_until="domcontentloaded")
        assert page.locator('.event-track .event').count()==4
        assert "4–3" in page.locator('#matchDetail .detail-meta').last.inner_text()
        page.goto(root+"archive/?match=premier-league-manchester-united-aston-villa",wait_until="domcontentloaded")
        assert page.locator('.event-track .event').count()==8
        assert page.locator('.event-track .event').nth(6).inner_text().startswith("90+2′")
        assert page.locator('.event-track .event').last.inner_text().startswith("90+6′")
        assert page.locator('[data-metric="shots"] [data-side="home"]').inner_text()=="26"
        assert page.locator('[data-metric="shots"] [data-side="away"]').inner_text()=="12"
        # Fourth independently researched batch: shared derby, partial metric,
        # official full-match stats and structured scoreboards.
        page.goto(root+"archive/?match=premier-league-manchester-united-manchester-city",wait_until="domcontentloaded")
        assert page.locator('[data-metric="shots"] [data-side="home"]').inner_text()=="16"
        assert page.locator('[data-metric="shots"] [data-side="away"]').inner_text()=="6"
        assert page.locator('[data-metric="shots_on_target"] [data-side="home"]').inner_text()=="3"
        assert page.locator('[data-metric="shots_on_target"] [data-side="away"]').inner_text()=="2"
        assert page.locator('[data-metric="possession"] [data-side="away"]').inner_text()=="45.3%"
        assert page.locator('.event-track .event').count()==1
        assert page.evaluate("window.MATCHDAY_DATA.matches.filter(m=>m.id==='premier-league-manchester-united-manchester-city').length")==1
        page.goto(root+"archive/?match=champions-league-manchester-city-paris-saint-germain-matchday-2",wait_until="domcontentloaded")
        assert page.locator('[data-metric="shots"] [data-side="home"]').inner_text()=="27"
        assert page.locator('[data-metric="shots_on_target"] [data-side="away"]').inner_text()=="10"
        assert "man-city-v-psg-14-oct-2026" in page.locator('[data-metric="shots"] .field-ref').first.get_attribute("href")
        assert page.locator('.event-track .event').count()==6
        page.goto(root+"archive/?match=champions-league-como-manchester-united-matchday-3",wait_until="domcontentloaded")
        assert page.locator('.event-track .event').first.inner_text().startswith("2′")
        assert page.locator('.event-track .event').last.inner_text().startswith("90+1′")
        assert page.locator('[data-metric="shots"] [data-side="away"]').inner_text()=="13"
        assert page.locator('.lineup-side[data-side="home"] li').count()==11
        assert page.locator('.lineup-side[data-side="away"] li').count()==11
        # Fifth evidence batch: independently reported UEFA vs live discrepancy;
        # source-bound minutes, genuine zero and partial/missing paired statistics.
        page.goto(root+"archive/?match=champions-league-manchester-united-sabah-matchday-1",wait_until="domcontentloaded")
        assert page.locator('[data-metric="shots"] [data-side="home"]').inner_text()=="21"
        assert page.locator('[data-metric="shots_on_target"] [data-side="home"]').inner_text()=="9"
        assert page.locator('[data-metric="shots_on_target"] [data-side="away"]').inner_text()=="0"
        assert page.locator('[data-metric="possession"] [data-side="home"]').inner_text()=="56%"
        assert "2049566_FR.pdf" in page.locator('[data-metric="shots"] .field-ref').first.get_attribute("href")
        assert page.locator('.event-track .event').count()==4
        page.goto(root+"archive/?match=efl-cup-manchester-city-norwich-city",wait_until="domcontentloaded")
        assert page.locator('.event-track .event').last.inner_text().startswith("90′")
        assert page.locator('[data-metric="shots_on_target"] [data-side="away"]').inner_text()=="0"
        page.goto(root+"archive/?match=efl-cup-manchester-united-brighton-hove-albion",wait_until="domcontentloaded")
        assert page.locator('.event-track .event').nth(1).inner_text().startswith("9′")
        assert page.locator('[data-metric="shots"] [data-side="away"]').inner_text()=="18"
        assert "2685169" in page.locator('[data-metric="shots"] .field-ref').first.get_attribute("href")
        page.goto(root+"archive/?match=premier-league-manchester-united-ipswich-town",wait_until="domcontentloaded")
        assert page.locator('[data-metric="shots"] [data-side="home"]').inner_text()=="33"
        assert page.locator('[data-metric="shots"] [data-side="away"]').inner_text()=="—"
        assert page.locator('.event-track .event').count()==7
        assert page.locator('.lineup-side[data-side="away"] li').count()==11
        # Sixth batch: neutral-side ordering, partial starters and real shootouts.
        page.goto(root+"archive/?match=friendly-manchester-united-paris-saint-germain-2026-08-08",wait_until="domcontentloaded")
        assert page.locator('.event-track .event').first.inner_text().startswith("2′")
        assert page.locator('.event-track .event').last.inner_text().startswith("32′")
        assert page.locator('.lineup-side[data-side="home"] li').first.inner_text()=="Heaton"
        page.goto(root+"archive/?match=friendly-manchester-united-leeds-united-2026-08-12",wait_until="domcontentloaded")
        assert page.locator('.lineup-side[data-side="home"] li').count()==0
        assert page.locator('.lineup-side[data-side="away"] li').count()==11
        assert page.locator('[data-metric="shots"] [data-side="home"]').inner_text()=="15"
        assert page.locator('[data-metric="corners"] [data-side="away"]').inner_text()=="0"
        assert page.locator('.event-track .event').count()==2
        page.goto(root+"archive/?match=friendly-manchester-city-inter-milan-2026-08-01",wait_until="domcontentloaded")
        assert page.locator('.event-track .event').count()==2
        page.goto(root+"archive/?match=friendly-k-league-all-stars-manchester-city-2026-08-05",wait_until="domcontentloaded")
        assert page.locator('[data-metric="shots_on_target"] [data-side="away"]').inner_text()=="13"
        assert page.locator('[data-metric="shots"] [data-side="away"]').inner_text()=="—"
        page.goto(root+"archive/?match=friendly-rosenborg-manchester-united-2026-07-24",wait_until="domcontentloaded")
        assert page.locator('.lineup-side[data-side="away"] li').count()==0
        assert page.locator('.event-track .event').count()==5
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        # Five additional actual UEFA full-time reports: one source per displayed
        # metric, half-time preserved, nominal alternative club values disclosed.
        additions=[
            ('champions-league-porto-manchester-city-matchday-1','2049555', [5,20,0,10,2,5,41,59,7,1,10,17],2),
            ('champions-league-manchester-city-aek-athens-matchday-3','2049591',[16,11,6,3,8,3,60,40,0,1,6,10],6),
            ('champions-league-manchester-city-napoli-matchday-5','2049626',[17,9,7,3,9,3,62,38,0,2,9,9],4),
            ('champions-league-barcelona-manchester-city-matchday-6','2049644',[16,8,6,3,5,4,54,46,2,2,14,18],3),
            ('champions-league-manchester-united-rb-leipzig-matchday-6','2049647',[8,28,5,7,2,5,51,49,4,2,17,16],2)]
        for jid,report,values,goals in additions:
            page.goto(root+"archive/?match="+jid,wait_until="domcontentloaded")
            for i,metric in enumerate(('shots','shots_on_target','corners','possession','offsides','fouls')):
                line=page.locator('[data-metric="'+metric+'"]')
                suffix='%' if metric=='possession' else ''
                assert line.locator('[data-side="home"]').inner_text()==str(values[2*i])+suffix,(jid,metric)
                assert line.locator('[data-side="away"]').inner_text()==str(values[2*i+1])+suffix,(jid,metric)
                assert line.locator('.field-ref').first.get_attribute("href").endswith(report+'_FR.pdf#page=1'),(jid,metric)
            assert page.locator('.lineup-side[data-side="home"] li').count()==11
            assert page.locator('.lineup-side[data-side="away"] li').count()==11
            assert page.locator('.event-track .event').count()==goals
            assert page.locator('.pitch').count()==0
            assert page.evaluate("id=>window.MATCHDAY_OVERLAY.matches[id].half_time_method",jid)=="reported"
            if jid.startswith('champions-league-porto'):
                assert '36%' in page.locator('#matchDetail').inner_text() and '64%' in page.locator('#matchDetail').inner_text()
                assert page.locator('.sourcelist a[href*="fc-porto-v-man-city-8-sept-2026"]').count()>=1
            if 'aek-athens' in jid:
                assert '7–3' in page.locator('#matchDetail').inner_text() and '64%' in page.locator('#matchDetail').inner_text()
                assert page.locator('.sourcelist a[href*="man-city-v-aek-athens-20-oct-2026"]').count()>=1
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),jid
        # Official Premier League full-time stats: decimal possession and explicit
        # source labels survive both native language editions. Goalless != missing.
        pl_updates=[
            ('premier-league-everton-manchester-city','2645368/everton-vs-manchester-city/stats',[11,9,3,1,4,4,42.3,57.7,6,5,3,0,11,9,0,2,0,0],0),
            ('premier-league-newcastle-united-manchester-city','2645363/newcastle-united-vs-manchester-city/stats',[12,12,5,6,6,4,50.4,49.6,5,2,5,0,14,15,0,1,0,0],3),
            ('premier-league-liverpool-manchester-united','2645301/liverpool-vs-manchester-united/stats',[28,10,11,3,15,5,63.1,36.9,7,5,2,2,15,7,1,0,0,1],4),
            ('premier-league-arsenal-manchester-city','2645305/arsenal-vs-manchester-city/stats',[13,15,5,5,6,3,55.7,44.3,5,4,3,0,18,14,4,4,0,0],4),
            ('premier-league-manchester-city-leeds-united','2645322/manchester-city-vs-leeds-united/stats',[11,9,3,1,5,5,51.1,48.9,4,5,0,1,9,13,0,0,0,0],2)]
        for jid,report,values,goals in pl_updates:
            page.goto(root+"archive/?match="+jid,wait_until="domcontentloaded")
            for i,metric in enumerate(('shots','shots_on_target','corners','possession','shots_off_target','offsides','fouls','yellow_cards','red_cards')):
                line=page.locator('[data-metric="'+metric+'"]')
                suffix='%' if metric=='possession' else ''
                assert line.locator('[data-side="home"]').inner_text()==str(values[2*i])+suffix,(jid,metric)
                assert line.locator('[data-side="away"]').inner_text()==str(values[2*i+1])+suffix,(jid,metric)
                assert line.locator('.field-ref').first.get_attribute("href")=='https://www.premierleague.com/en/match/'+report,(jid,metric)
            assert page.locator('.lineup-side[data-side="home"] li').count()==11
            assert page.locator('.lineup-side[data-side="away"] li').count()==11
            assert page.locator('.event-track .event').count()==goals
            assert page.evaluate("id=>window.MATCHDAY_OVERLAY.matches[id].half_time_method",jid)=="reported"
            if goals==0:
                assert page.locator('[data-goalless="verified"]').is_visible()
                assert page.locator('.chronology-head .field-ref').get_attribute('href')=='https://www.premierleague.com/en/match/'+report
                assert page.locator('.match-chronology .no-data').count()==0
                if not page.locator('#archiveIndex').evaluate('e=>e.open'):
                    page.locator('#archiveIndex summary').click()
                assert page.locator('#archiveEvidence').is_visible()
                page.locator('#archiveEvidence').select_option('events')
                assert page.locator('#archiveEvidence').input_value()=='events'
                assert page.locator('#archiveResults [data-match="'+jid+'"]').is_visible()
            else:
                assert page.locator('[data-goalless="verified"]').count()==0
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),jid
        # Four further official PL Stats and Lineups tabs: do not infer player
        # positioning just because the team-level formations are published.
        pl_formations=[
            ('premier-league-hull-city-manchester-united','2645198/hull-city-vs-manchester-united',[8,21,4,5,1,6,28.3,71.7,3,8,0,3,10,9,2,1,0,0],('5-4-1','4-2-3-1'),2),
            ('premier-league-everton-manchester-united','2645218/everton-vs-manchester-united',[18,14,6,3,4,3,45.1,54.9,5,5,3,1,7,11,3,3,0,0],('4-2-3-1','4-2-3-1'),4),
            ('premier-league-fulham-manchester-united','2645239/fulham-vs-manchester-united',[12,29,6,6,3,13,42.4,57.6,5,10,1,2,9,5,3,0,0,0],('4-2-3-1','4-2-3-1'),2),
            ('premier-league-manchester-city-fulham','2645302/manchester-city-vs-fulham',[15,5,3,4,8,6,58.3,41.7,4,0,2,2,8,11,1,3,0,0],('4-2-3-1','4-3-3'),2),
            ('premier-league-brentford-manchester-city','2645327/brentford-vs-manchester-city',[14,17,4,7,7,4,54.1,45.9,8,2,3,1,19,15,1,1,0,0],('4-2-3-1','4-2-3-1'),2),
            ('premier-league-manchester-city-chelsea','2645343/manchester-city-vs-chelsea',[15,7,6,3,13,5,68,32,2,2,2,0,14,9,2,4,0,0],('4-2-3-1','4-2-3-1'),6),
            ('premier-league-manchester-city-hull-city','2645352/manchester-city-vs-hull-city',[25,6,5,4,5,4,77.8,22.2,9,1,1,1,11,8,1,4,0,0],('4-2-3-1','5-3-2'),3),
            ('premier-league-manchester-united-manchester-city','2645232/manchester-united-vs-manchester-city',[16,6,3,2,6,7,54.7,45.3,9,1,4,1,17,10,1,2,0,1],('4-2-3-1','4-2-3-1'),1)]
        for jid,source,values,formations,goals in pl_formations:
            page.goto(root+"archive/?match="+jid,wait_until="domcontentloaded")
            official='https://www.premierleague.com/en/match/'+source
            for i,metric in enumerate(('shots','shots_on_target','corners','possession','shots_off_target','offsides','fouls','yellow_cards','red_cards')):
                line=page.locator('[data-metric="'+metric+'"]')
                suffix='%' if metric=='possession' else ''
                assert line.locator('[data-side="home"]').inner_text()==str(values[2*i])+suffix,(jid,metric)
                assert line.locator('[data-side="away"]').inner_text()==str(values[2*i+1])+suffix,(jid,metric)
                assert line.locator('.field-ref').first.get_attribute("href")==official+'/stats',(jid,metric)
            for side,form in zip(('home','away'),formations):
                block=page.locator('.lineup-side[data-side="'+side+'"]')
                assert block.locator('li').count()==11,(jid,side)
                assert block.locator('.lineup-formation strong').inner_text()==form,(jid,side)
                assert block.locator('.lineup-formation .field-ref').get_attribute('href')==official+'/lineups',(jid,side)
            assert page.locator('.pitch').count()==0,(jid,'no implied spatial positions')
            assert page.locator('.event-track .event').count()==goals
            assert page.evaluate("id=>window.MATCHDAY_OVERLAY.matches[id].half_time_method",jid)=="reported"
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),jid
            if not page.locator('#archiveIndex').evaluate('e=>e.open'):
                page.locator('#archiveIndex summary').click()
            assert page.locator('#archiveEvidence').is_visible()
            page.locator('#archiveEvidence').select_option('formation')
            assert page.locator('#archiveEvidence').input_value()=='formation'
            assert page.locator('#archiveResults [data-match="'+jid+'"]').is_visible()
        page.close()
    # Actual CSS-painted motion, separate from canvas lights, and pause state.
    for width,room in ((1440,''),(390,'calendar/'),(1440,'season/'),(390,'archive/'),(1440,'city/'),(390,'united/')):
        page=browser.new_page(viewport={'width':width,'height':844},reduced_motion='no-preference')
        page.route('**/*',serve);page.goto('https://explore.light-year.space/matchday/'+room,wait_until='domcontentloaded')
        painted=page.add_style_tag(content='#sky,main,.masthead{visibility:hidden!important}')
        first=page.evaluate("getComputedStyle(document.querySelector('.scene'),'::before').transform")
        pixels=page.screenshot()
        page.wait_for_timeout(700)
        assert page.evaluate("getComputedStyle(document.querySelector('.scene'),'::before').transform")!=first,(room,'painted artwork motion')
        assert page.screenshot()!=pixels,(room,'actual painted pixels must visibly change')
        painted.evaluate('e=>e.remove()')
        page.locator('#motion').click()
        page.wait_for_function("""()=>document.body.classList.contains('paused')&&document.getAnimations().some(a=>a.animationName==='stadium-camera'&&a.playState==='paused'&&!a.pending)""")
        page.evaluate("""async()=>{await Promise.all(document.getAnimations().filter(a=>a.animationName==='stadium-camera').map(a=>a.ready));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}""")
        snapshot=page.evaluate("()=>[getComputedStyle(document.querySelector('.scene'),'::before').transform,document.getAnimations().find(a=>a.animationName==='stadium-camera').currentTime]")
        page.wait_for_timeout(350)
        assert page.evaluate("()=>[getComputedStyle(document.querySelector('.scene'),'::before').transform,document.getAnimations().find(a=>a.animationName==='stadium-camera').currentTime]")==snapshot
        page.close()
    print("Matchday native six rooms in six responsive views, actual sample arithmetic and drill-down, partial lineups, source links, zero vs missing, and six independent painted-motion pause checks passed.",flush=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(locale="zh-CN", reduced_motion="reduce")
        page.set_default_timeout(6500)
        page.route("**/*", serve)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        scope=os.getenv("PORTAL_SCOPE")
        if scope=="backgrounds":
            check_scroll_companions(browser)
            browser.close()
            raise SystemExit(0)
        about_only=scope=="about"
        journal_only=scope=="journal"
        explore_only=scope=="explore"
        for key in (("about",) if about_only else ("www",) if journal_only else ("explore",) if explore_only else ("www", "projects", "explore", "about")):
            for lang in ("", "zh/"):
                check_edition(page, key, lang)
        if not about_only and not explore_only:
            check_motion(browser)
        if about_only or not (journal_only or explore_only):
            check_about_motion(browser)
        if not about_only and not journal_only:
            if not explore_only:check_project_motion(browser)
            check_explore_motion(browser)
            check_matchday(browser)
        browser.close()
        assert not errors, errors
