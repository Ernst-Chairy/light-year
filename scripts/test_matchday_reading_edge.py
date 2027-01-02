"""Matchday's fixed transparent mast must not compete with scrolling text.

Real Chromium renders all twelve native routes at two viewports. The same
scene at the same scroll position is captured with/without the single new
paint rule. Every PNG byte below the mast must be identical: no tolerance,
cropped-out row, overlay, panel shift or artwork repaint is accepted.
"""
import os
from hashlib import sha256
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_portal import serve

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.getenv("MATCHDAY_EDGE_SHOTS","/tmp/matchday-reading-edge"))
BASE="https://explore.light-year.space/matchday/"
ROOMS=("","calendar/","season/","archive/","city/","united/")
EDITIONS=("","zh/")
VIEWPORTS=((390,844),(1440,900))
SCROLL_POSITIONS=(360,720)
REVIEW_SHOTS={("","",1440),("","",390),("calendar/","",390),
              ("archive/","zh/",1440),("city/","",390)}
DISABLE_RULE="main [data-matchday-reading-edge]{clip-path:none!important}"

def frame(page):
    page.evaluate("async()=>{await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}")

def transparent(page):
    assert page.locator("#masthead").evaluate("""e=>{
      const s=getComputedStyle(e);return s.position==='fixed'&&s.backgroundColor==='rgba(0, 0, 0, 0)'&&
      s.backgroundImage==='none'&&s.backdropFilter==='none'&&s.boxShadow==='none'&&s.borderBottomWidth==='0px'}""")
    assert page.locator(".scene").evaluate("e=>getComputedStyle(e).position==='fixed'&&getComputedStyle(e).clipPath==='none'")
    assert page.locator("#sky").evaluate("e=>getComputedStyle(e).clipPath==='none'")
    assert page.locator("main").evaluate("e=>!e.hasAttribute('data-matchday-reading-edge')&&getComputedStyle(e).maskImage==='none'")

def check_pair(page,room,lang,width,height,shot):
    boundary=page.locator("#masthead").bounding_box()["height"]
    assert boundary in (66,82),(room,lang,width,boundary)
    lower={"x":0,"y":boundary,"width":width,"height":height-boundary}
    upper={"x":0,"y":0,"width":width,"height":boundary}
    # Verify the geometry of every actual clipped leaf. No whole room,
    # calendar panel, scene, canvas or full main is permitted to be clipped.
    assert page.locator("[data-matchday-reading-edge]").evaluate_all("""els=>els.every(e=>{
      const r=e.getBoundingClientRect(),cut=parseFloat(e.style.getPropertyValue('--matchday-reading-cut')),
      mast=document.querySelector('#masthead').getBoundingClientRect();
      return Math.abs(r.top+cut-mast.bottom)<0.03&&getComputedStyle(e).clipPath!=='none'&&
        !e.matches('main,section,aside,.scene,#sky,.calendar-room,.detail,.archive-catalogue')})""")
    active_lower=page.screenshot(clip=lower,animations="disabled")
    active_upper=page.screenshot(clip=upper,animations="disabled")
    if shot:
        page.screenshot(path=OUT/f"{shot}-after.png",animations="disabled")
    # This control is the exact same responsive page and scrollY, with only
    # the new clipping rule temporarily disabled. It independently checks
    # both material overlap removal and preservation of every lower pixel.
    style=page.add_style_tag(content=DISABLE_RULE)
    try:
        original_lower=page.screenshot(clip=lower,animations="disabled")
        original_upper=page.screenshot(clip=upper,animations="disabled")
        if shot:
            page.screenshot(path=OUT/f"{shot}-control.png",animations="disabled")
        assert active_lower==original_lower,(room,lang,width,page.evaluate("scrollY"),"lower viewport PNG differs")
        return active_upper!=original_upper
    finally:
        style.evaluate("e=>e.remove()")

def check_menu(page,width,shot):
    if width!=390:return
    before=page.evaluate("scrollY")
    page.locator("#menu-toggle").press("Enter")
    page.wait_for_function("document.body.classList.contains('poetic-menu-disclosed')&&!document.querySelector('[data-matchday-reading-edge]')")
    assert page.locator("#navigation").is_visible()
    assert page.locator("#navigation").evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'")
    assert page.locator("[data-poetic-menu-space]").evaluate("e=>e.getBoundingClientRect().height>0")
    # The shared disclosure's foreground clip is independent of this closed
    # reading edge, so the actual open state is not subjected to our rule.
    assert page.locator("main").evaluate("e=>e.hasAttribute('data-poetic-menu-foreground')")
    if shot:page.screenshot(path=OUT/f"{shot}-open.png",animations="disabled")
    page.locator("#menu-toggle").press("Escape")
    page.wait_for_function("!document.body.classList.contains('poetic-menu-disclosed')&&!document.querySelector('[data-poetic-menu-space]')")
    assert page.locator("#menu-toggle").evaluate("e=>document.activeElement===e")
    assert abs(page.evaluate("scrollY")-before)<2
    transparent(page)

def check_calendar_focus(page):
    # Intentionally target an actual day control under the mast; newly focused
    # controls must be revealed once, without forcing ordinary reading scroll.
    day=page.locator('button.day[data-day="2027-01-03"]')
    day.evaluate("""e=>{scrollBy({top:e.getBoundingClientRect().top-12,behavior:'instant'});e.focus({preventScroll:true})}""")
    page.wait_for_function("""()=>{const e=document.activeElement;
      return e.matches('button.day')&&e.getBoundingClientRect().top>=document.querySelector('#masthead').getBoundingClientRect().bottom}""")
    expected=day.evaluate("""e=>{const dy=e.getBoundingClientRect().top-12,
      wanted=Math.max(0,Math.min(document.documentElement.scrollHeight-innerHeight,scrollY+dy));
      scrollBy({top:dy,behavior:'instant'});return wanted}""")
    frame(page)
    assert day.evaluate("e=>document.activeElement===e&&!e.querySelector('[data-matchday-reading-edge]')&&!e.hasAttribute('data-matchday-reading-edge')")
    assert abs(page.evaluate("scrollY")-expected)<2
    page.keyboard.press("Space")
    assert day.get_attribute("aria-current")=="true"
    assert "2027-01-03" in page.locator("#calendarResults h3").inner_text()
    page.locator("#calendarClub").select_option("manchester-city")
    assert page.locator("#calendarResults").is_visible()

def check_archive(page,root):
    # Native selected-match URLs and real evidence survive the reading edge.
    page.goto(root+"archive/?match=premier-league-manchester-united-sunderland")
    page.wait_for_function("document.querySelector('#match').getBoundingClientRect().top>=document.querySelector('#masthead').getBoundingClientRect().bottom-1")
    assert page.locator(".fixture-title").is_visible()
    assert page.locator(".event-track .event").count()>0
    # Expand the original catalogue and use its real filters rather than any
    # synthetic substitute; its local focus should not disappear in the mast.
    page.locator("#archiveIndex summary").click()
    page.locator("#archiveClub").select_option("manchester-city")
    page.locator("#archiveEvidence").select_option("detail")
    search=page.locator("#search")
    search.evaluate("""e=>{scrollBy({top:e.getBoundingClientRect().top-12,behavior:'instant'});e.focus({preventScroll:true})}""")
    page.wait_for_function("document.activeElement===document.querySelector('#search')&&document.activeElement.getBoundingClientRect().top>=document.querySelector('#masthead').getBoundingClientRect().bottom")
    search.fill("Manchester City")
    assert "Manchester City" in search.input_value()
    assert page.locator("#archiveNote").inner_text()
    assert page.locator("#archiveResults").is_visible()

def check_full_archive_scroll(page):
    # The original complete 632-row, internally scrolling list remains
    # responsive and produces fresh clipped *visible* row text on inner scroll.
    page.locator("#archiveClub").select_option("all")
    page.locator("#archiveEvidence").select_option("all")
    page.locator("#archiveFilter").select_option("all")
    page.locator("#search").fill("")
    page.evaluate("document.activeElement.blur()")
    rows=page.locator("#archiveResults button.matchrow")
    assert rows.count()==632
    page.locator("#archiveResults").evaluate("""e=>{e.scrollTop=e.scrollHeight/2;
      const top=e.getBoundingClientRect().top+scrollY;scrollTo({top:top+20,behavior:'instant'})}""")
    frame(page)
    page.wait_for_function("document.querySelector('#archiveResults [data-matchday-reading-edge]')")
    assert check_pair(page,"archive/","en",1440,900,"archive-full-list")
    old=page.locator("#archiveResults [data-matchday-reading-edge]").evaluate_all("es=>es.map(e=>e.closest('button.matchrow')?.dataset.match)")
    page.locator("#archiveResults").evaluate("e=>e.scrollBy({top:250,behavior:'instant'})")
    frame(page)
    page.wait_for_function("""old=>{const next=[...document.querySelectorAll('#archiveResults [data-matchday-reading-edge]')].map(e=>e.closest('button.matchrow')?.dataset.match);
      return next.length>0&&next.some(id=>!old.includes(id))}""",arg=old)
    assert check_pair(page,"archive/","en",1440,900,"archive-full-list-inner-scroll")

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    versions={asset:sha256((ROOT/"matchday"/asset).read_bytes()).hexdigest()[:12]
              for asset in ("app.js","style.css")}
    for edition in EDITIONS:
        for room in ROOMS:
            text=(ROOT/"matchday"/edition/room/"index.html").read_text()
            assert all(text.count(asset+"?v="+version)==1 for asset,version in versions.items())
    visited=0;pairs=0
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROME_PATH","/usr/bin/google-chrome"),args=["--no-sandbox"])
        for edition in EDITIONS:
            lang="zh" if edition else "en"
            for width,height in VIEWPORTS:
                page=browser.new_page(viewport={"width":width,"height":height},locale="zh-CN" if edition else "en-US",reduced_motion="reduce")
                page.clock.set_fixed_time(datetime(2027,1,2,12,tzinfo=timezone.utc));page.set_default_timeout(10000);page.route("**/*",serve)
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                for room in ROOMS:
                    root=BASE+edition
                    page.goto(root+room)
                    page.evaluate("document.fonts.ready");frame(page)
                    assert page.locator("html").get_attribute("lang").startswith(lang)
                    assert page.evaluate("window.MATCHDAY_DATA.matches.length")==632
                    assert page.evaluate("Object.keys(window.MATCHDAY_OVERLAY.matches).length")==60
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    assert not page.locator("[data-matchday-reading-edge]").count()
                    transparent(page)
                    name=(room.strip("/") or "home")+f"-{lang}-{width}"
                    save=(room,edition,width) in REVIEW_SHOTS
                    if save:page.screenshot(path=OUT/f"{name}-top.png",animations="disabled")
                    changed=0
                    for y in SCROLL_POSITIONS:
                        page.evaluate("y=>scrollTo({top:y,behavior:'instant'})",y);frame(page)
                        transparent(page)
                        # Some fixed scroll positions land in a blank part of
                        # a hero/rail; the exact lower check still applies.
                        # At least one real overlap is required in every view.
                        changed+=int(check_pair(page,room,lang,width,height,f"{name}-{y}" if save else None))
                        pairs+=1
                    assert changed>0,(room,lang,width,"no material overlap removed")
                    check_menu(page,width,name if save else None)
                    if room=="calendar/":check_calendar_focus(page)
                    if room=="archive/":
                        check_archive(page,root)
                        if not edition and width==1440:check_full_archive_scroll(page)
                    if room=="":
                        # The real club destinations and language links stay in
                        # the existing native hierarchy, not a new wrapper.
                        assert page.locator('a[href$="city/"]').first.is_visible()
                        assert page.locator('a[href$="united/"]').first.is_visible()
                    page.evaluate("document.activeElement.blur();scrollTo({top:0,behavior:'instant'})");frame(page)
                    assert not page.locator("[data-matchday-reading-edge]").count()
                    visited+=1
                assert not errors,errors
                page.close()
                print(f"Matchday {lang} {width}: six native rooms, twelve exact pixel pairs, focus and original menus passed",flush=True)
        # No clipping support: leave the original interacting page intact.
        page=browser.new_page(viewport={"width":390,"height":844},locale="en-US",reduced_motion="reduce")
        page.clock.set_fixed_time(datetime(2027,1,2,12,tzinfo=timezone.utc))
        page.add_init_script("""const real=CSS.supports.bind(CSS);
          CSS.supports=(...args)=>args[0]==='clip-path'?false:real(...args)""")
        page.route("**/*",serve);page.goto(BASE+"calendar/")
        page.evaluate("scrollTo({top:360,behavior:'instant'})");frame(page)
        assert not page.locator("[data-matchday-reading-edge]").count()
        page.locator('button.day[data-day="2027-01-03"]').click()
        assert page.locator('button.day[data-day="2027-01-03"]').get_attribute("aria-current")=="true"
        page.close()
        # Without JS this progressive enhancement does not alter authored
        # links or headings. Native static desktop navigation stays accessible.
        page=browser.new_page(java_script_enabled=False,viewport={"width":1440,"height":900})
        page.route("**/*",serve);page.goto(BASE)
        assert not page.locator("[data-matchday-reading-edge]").count()
        assert page.locator("h1").inner_text()=="Matchday"
        page.locator('#navigation a[href="./calendar/"]').click()
        page.wait_for_url(BASE+"calendar/")
        assert page.locator("h1").is_visible()
        page.close()
        browser.close()
    assert (visited,pairs)==(24,48)
    print("24 native Matchday bilingual views and 48 strict exact lower-viewport PNG pairs; material navigation-only change, native focus, calendar/archive controls, no-JS/no-clip fallbacks passed.")

if __name__=="__main__":run()
