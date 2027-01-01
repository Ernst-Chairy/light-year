"""Existing Star Mail canvas integrity, local stamps, artwork and responsive shell."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, hashlib, base64, struct, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('/tmp/postcards-views');OUT.mkdir(exist_ok=True)
HOST='https://explore.light-year.space'
CSS=(ROOT/'postcards/style.css').read_text()
BASE=CSS.split('\n/* Star mail writing room',1)[0]
assert BASE != CSS
def route(r,baseline=False):
    u=urlparse(r.request.url)
    if u.hostname not in ('explore.light-year.space','light-year.space','www.light-year.space'):return r.abort()
    path=u.path
    if path=='/':path='/explore/'
    if path.endswith('/'):path+='index.html'
    if baseline and path=='/postcards/postoffice.js':return r.fulfill(status=200,body='',content_type='text/javascript')
    if baseline and path=='/postcards/style.css':return r.fulfill(status=200,body=BASE,content_type='text/css')
    f=ROOT/path.lstrip('/')
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
    return r.fulfill(status=404,body='Not found')
def load(page,lang):
    page.goto(HOST+'/postcards/?scene=harbor&date=1845-07-19&planet=3',wait_until='domcontentloaded')
    page.wait_for_function('document.documentElement.lang === '+repr(lang))
    page.evaluate('document.fonts.ready')
    page.wait_for_function("!document.querySelector('#seal').disabled")
def composed(page):
    page.locator('#to').select_option('5')
    page.locator('#date').fill('2026-12-31')
    page.locator('#message').fill('The sky remembers. 天空记得。')
    page.locator('#from').fill('Test')
    assert page.locator('#counter').inner_text()==str(len('The sky remembers. 天空记得。'))
    assert page.locator('#orbitLink').get_attribute('href')=='/orrery/?planet=5&date=2026-12-31'
    assert page.evaluate("""() => {
        const ms=Orbit.parse('2026-12-31'),au=Orbit.distance(Orbit.elements(2,ms).xyz,Orbit.elements(5,ms).xyz),secs=Math.round(Orbit.lightTime(au));
        const t=document.querySelector('#duration').textContent;
        return t.includes(au.toFixed(3)+' AU') && t.includes(String(Math.floor(secs/60))) && t.includes(String(secs%60));
    }""")
    page.locator('#seal').click()
    assert page.locator('#download').is_enabled()
    return hashlib.sha256(png(page)).hexdigest()
def png(page):
    return base64.b64decode(page.locator('#letter').evaluate("c=>c.toDataURL('image/png').split(',')[1]"))
def run():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/google-chrome'),args=['--no-sandbox'])
        for lang in ('en','zh-CN'):
            for width in (320,390,430,768,820,1024,1440,1920):
                args={'viewport':{'width':width,'height':900 if width>=768 else 844},'locale':'zh-CN' if lang=='zh-CN' else 'en-US','reduced_motion':'reduce','accept_downloads':True}
                ctx=browser.new_context(**args);ctx.route('**/*',lambda r:route(r,False))
                page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                load(page,lang)
                assert page.locator('h1').is_visible()
                assert page.locator('#navigation a').count()==4
                assert page.locator('.masthead .bar').evaluate('e=>e.getBoundingClientRect().height')==(82 if width>1080 else 74 if width>760 else 66)
                assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--mail-paper').trim()")=='#e5e8ee'
                assert page.evaluate("getComputedStyle(document.querySelector('.postoffice-sky')).position")=='fixed'
                assert page.evaluate("getComputedStyle(document.querySelector('.postoffice-sky'),'::before').animationName")=='none'
                assert page.evaluate("getComputedStyle(document.querySelector('.postoffice-sky'),'::after').animationName")=='none'
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                assert page.locator('.stationery').evaluate("e=>getComputedStyle(e).backgroundColor")== 'rgba(0, 0, 0, 0)'
                if width>=1440:
                    room=page.locator('.route-room').bounding_box();letter=page.locator('#paper').bounding_box();desk=page.locator('.stationery').bounding_box()
                    assert room['x']<letter['x']<desk['x'] and letter['y']+letter['height']<=900
                assert page.locator('#letter').evaluate("c=>c.width===1500 && c.height===1120 && Math.abs(c.clientWidth/c.clientHeight-1500/1120)<.02 && getComputedStyle(c).filter==='none'")
                assert page.locator('#scenes button').count()==5
                assert page.locator('#scenes [aria-disabled=true]').count()==1
                for i,path in enumerate(('/lab/art/postcards.webp','/postcards/art/orrery.webp','/postcards/art/harbor.webp','/postcards/art/light-year.webp')):
                    assert page.locator('#scenes button').nth(i).evaluate('e=>e.style.backgroundImage').endswith(path+'\")')
                assert page.locator('#scenes button[aria-pressed=true]').evaluate("e=>e.style.backgroundImage.includes('/postcards/art/harbor.webp')")
                assert page.locator('#date').input_value()=='1845-07-19'
                assert page.locator('#to').input_value()=='3' and page.locator('#to option').count()==8
                assert page.locator('#download').is_disabled()
                def capture(name,focus=None):
                    if width not in (390,820,1440):return
                    if focus:page.locator(focus).scroll_into_view_if_needed()
                    page.screenshot(path=OUT/f'postcards-{name}-{lang}-{width}.png',animations='disabled')
                capture('opening')
                assert page.locator('#orbit-destinations button').count()==8
                page.locator('#open-letter').click()
                assert page.locator('#paper').get_attribute('data-open')=='true'
                if width in (390,1440):
                    for i in (0,1,3,2):
                        page.locator('#scenes button').nth(i).click()
                        page.wait_for_function('!document.querySelector("#seal").disabled')
                        assert page.locator('#scenes button').nth(i).get_attribute('aria-pressed')=='true'
                page.locator('#orbit-destinations button[data-planet="5"]').click()
                assert page.locator('#to').input_value()=='5'
                assert page.locator('#orbit-destinations button[data-planet="5"]').get_attribute('aria-pressed')=='true'
                if width<=760:
                    page.locator('#menu-toggle').click()
                    assert page.locator('.masthead').evaluate("e=>e.classList.contains('nav-open')")
                    page.keyboard.press('Escape')
                    assert page.locator('#menu-toggle').get_attribute('aria-expanded')=='false'
                capture('stationery','.stationery')
                page.locator('#scenes [aria-disabled=true]').click(force=True) # Existing locked art opens the passport explanation.
                assert page.locator('.passport-dialog').is_visible()
                page.locator('.passport-dialog button').first.click()
                assert not page.locator('.passport-dialog').is_visible()
                result=composed(page)
                assert page.locator('#route-chart').get_attribute('data-delivery-progress')=='1'
                assert page.locator('#route-chart').get_attribute('data-arrived')=='true'
                assert page.locator('#mail-trail').get_attribute('d')==page.locator('#mail-route').get_attribute('d')
                assert page.locator('#mail-trail').evaluate('e=>Number(e.style.strokeDashoffset)')==0
                capture('stamped','#letter')
                assert page.locator('[data-passport] b').inner_text()=='1/3'
                if width in (390,820,1440):
                    baseline=browser.new_context(**args)
                    baseline.route('**/*',lambda r:route(r,True))
                    other=baseline.new_page();load(other,lang)
                    assert other.evaluate("getComputedStyle(document.body).getPropertyValue('--mail-paper').trim()")==''
                    assert composed(other)==result,(lang,width,'canvas PNG differs from original CSS')
                    baseline.close()
                with page.expect_download() as info:
                    page.locator('#download').click()
                dl=info.value
                assert dl.suggested_filename=='light-year-saturn-2026-12-31.png'
                data=dl.path().read_bytes()
                assert data[:8]==b'\x89PNG\r\n\x1a\n'
                assert struct.unpack('>II',data[16:24])==(1500,1120)
                assert hashlib.sha256(data).hexdigest()==result
                page.locator('#message').fill('A new note')
                assert page.locator('#download').is_disabled()
                page.locator('#seal').click();assert page.locator('#download').is_enabled()
                page.locator('#seal').click();assert page.locator('#download').is_disabled()
                page.locator('#language').click()
                assert page.locator('html').get_attribute('lang')!=lang
                assert page.locator('#message').input_value()=='A new note'
                page.locator('#language').click()
                page.reload();page.wait_for_function("!document.querySelector('#seal').disabled")
                assert page.locator('[data-passport] b').inner_text()=='1/3'
                assert page.locator('#download').is_disabled()
                # The two other games have their own real regression tests.
                # Seed their completed stamps in this isolated test context only.
                page.evaluate("""() => { const k='light-year.passport.v1',v=JSON.parse(localStorage.getItem(k)); localStorage.setItem(k,JSON.stringify({...v,orrery:1,harbor:1})); }""")
                page.reload();page.wait_for_function("document.querySelectorAll('#scenes button').length===5 && !document.querySelector('#seal').disabled")
                assert page.locator('[data-passport] b').inner_text()=='3/3'
                assert page.locator('#scenes [aria-disabled=true]').count()==0
                page.locator('#scenes button').last.click()
                page.wait_for_function("!document.querySelector('#seal').disabled")
                assert page.locator('#scenes button[aria-pressed=true]').evaluate("e=>e.style.backgroundImage.includes('/postcards/art/observatory.webp')")
                capture('unlocked','#letter')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                assert not errors,errors
                ctx.close()
        for width,lang in ((390,'zh-CN'),(1440,'en')):
            ctx=browser.new_context(viewport={'width':width,'height':844 if width==390 else 900},locale=lang,reduced_motion='no-preference')
            ctx.route('**/*',lambda r:route(r,False));page=ctx.new_page();load(page,lang)
            box=page.locator('.postoffice-sky').bounding_box()
            # Isolate the actual painted layer: no stars/canvas, text or other
            # moving foreground can cause these screenshots to differ.
            layer=page.add_style_tag(content='#postoffice-motion,main,.masthead,footer,.skip{visibility:hidden!important}')
            sky=page.locator('.postoffice-sky')
            art_before=sky.evaluate("e=>getComputedStyle(e,'::before').transform")
            near_before=sky.evaluate("e=>getComputedStyle(e,'::after').transform")
            assert 'postoffice-nebula.webp' in sky.evaluate("e=>getComputedStyle(e,'::before').backgroundImage")
            paint_a=page.screenshot(path=OUT/f'postcards-painted-a-{lang}-{width}.png')
            page.wait_for_timeout(1600)
            assert sky.evaluate("e=>getComputedStyle(e,'::before').transform")!=art_before
            assert sky.evaluate("e=>getComputedStyle(e,'::after').transform")!=near_before
            paint_b=page.screenshot(path=OUT/f'postcards-painted-b-{lang}-{width}.png')
            assert paint_a!=paint_b
            layer.evaluate('e=>e.remove()')
            page.wait_for_function("document.body.dataset.postalIdle==='true'")
            assert page.locator('#paper').evaluate("e=>getComputedStyle(e).animationPlayState")=='running'
            page.locator('#message').focus()
            assert page.locator('#paper').evaluate("e=>getComputedStyle(e).animationPlayState")=='paused'
            still=page.locator('#paper').evaluate("e=>getComputedStyle(e).transform")
            page.wait_for_timeout(280)
            assert page.locator('#paper').evaluate("e=>getComputedStyle(e).transform")==still
            page.locator('#message').evaluate('e=>e.blur()')
            page.evaluate('scrollTo(0,0)')
            first=page.locator('#postoffice-motion').evaluate("c=>c.toDataURL()")
            page.screenshot(path=OUT/f'postcards-motion-a-{lang}-{width}.png')
            page.wait_for_timeout(1200)
            assert page.locator('#postoffice-motion').evaluate("c=>c.toDataURL()")!=first
            page.screenshot(path=OUT/f'postcards-motion-b-{lang}-{width}.png')
            page.evaluate("scrollTo(0,500)")
            assert page.locator('.postoffice-sky').bounding_box()==box
            page.locator('#motion-control').click()
            # The user control updates the pause state synchronously, but CSS
            # transform animations pause on the next compositor frame. Do not
            # mistake that pending final frame for continued background motion.
            # Require both named animations to really settle into paused state.
            page.wait_for_function("""() => {
                const sky=document.querySelector('.postoffice-sky');
                const names=['postal-deep-sea','postal-near-current'];
                const a=document.getAnimations().filter(x=>names.includes(x.animationName));
                return document.body.dataset.motionPaused==='true' &&
                    document.querySelector('#motion-control').getAttribute('aria-pressed')==='true' &&
                    ['::before','::after'].every(p=>getComputedStyle(sky,p).animationPlayState==='paused') &&
                    a.length===2 && a.every(x=>x.playState==='paused'&&!x.pending);
            }""")
            page.evaluate("""async () => {
                const names=['postal-deep-sea','postal-near-current'];
                await Promise.all(document.getAnimations().filter(a=>names.includes(a.animationName)).map(a=>a.ready));
                await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
            }""")
            paint_snapshot="""e=>({
                transforms:['::before','::after'].map(p=>getComputedStyle(e,p).transform),
                clocks:document.getAnimations().filter(a=>['postal-deep-sea','postal-near-current'].includes(a.animationName))
                    .map(a=>[a.animationName,a.playState,a.currentTime]).sort((a,b)=>a[0].localeCompare(b[0]))
            })"""
            art_frozen=sky.evaluate(paint_snapshot)
            assert len(art_frozen['clocks'])==2 and all(c[1]=='paused' for c in art_frozen['clocks'])
            frozen=page.locator('#postoffice-motion').evaluate("c=>c.toDataURL()")
            page.wait_for_timeout(350)
            assert page.locator('#postoffice-motion').evaluate("c=>c.toDataURL()")==frozen
            assert sky.evaluate(paint_snapshot)==art_frozen, 'both painted transforms and animation clocks must freeze'
            page.locator('#motion-control').click()
            page.wait_for_function("""() => {
                const names=['postal-deep-sea','postal-near-current'];
                const a=document.getAnimations().filter(x=>names.includes(x.animationName));
                return document.body.dataset.motionPaused==='false' && a.length===2 &&
                    a.every(x=>x.playState==='running'&&!x.pending);
            }""")
            composed(page)
            page.wait_for_function("Number(document.querySelector('#route-chart').dataset.deliveryProgress)>.18")
            assert 0<page.locator('#mail-trail').evaluate('e=>Number(e.style.strokeDashoffset)')<100
            assert page.locator('#route-chart').get_attribute('data-arrived')=='false'
            page.screenshot(path=OUT/f'postcards-flight-{lang}-{width}.png')
            page.locator('#motion-control').click()
            frozen=page.locator('#route-chart').get_attribute('data-delivery-progress')
            page.wait_for_timeout(350)
            assert page.locator('#route-chart').get_attribute('data-delivery-progress')==frozen
            page.locator('#motion-control').click()
            page.wait_for_function("document.querySelector('#route-chart').dataset.deliveryProgress==='1'")
            assert page.locator('#route-chart').get_attribute('data-arrived')=='true'
            assert page.locator('#mail-trail').evaluate('e=>Number(e.style.strokeDashoffset)')==0
            ctx.close()
        browser.close()
    print('16 bilingual viewport contexts, 6 exact pre/post stylesheet canvas PNG byte comparisons, original 1500x1120 downloads, 5 artworks, astronomy, message/date, local stamps, unlock, two independently moving painted layers, idle/interaction stability and progressive flight verified.')
if __name__=='__main__':run()
