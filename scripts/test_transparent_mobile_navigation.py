"""Actual disclosure flow, transparent paint and keyboard restoration regression."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
import mimetypes, os
ROOT=Path(__file__).resolve().parents[1]
CASES={'www':['/','/zh/','/about/','/zh/about/'],'journal':['/','/zh/','/fusheng/','/observations/'],'learn':['/','/zh/','/non-life/inference/bayes/prediction/'],'career':['/','/zh/','/projects/'],'explore':['/','/zh/','/orrery/','/harbor/','/harbor/classic/','/postcards/','/matchday/','/matchday/zh/'],'projects':['/','/zh/'],'universe':['/','/zh/'],'epoch':['/','/zh/']}
PAINT="e=>{const s=getComputedStyle(e);return [s.backgroundColor,s.backgroundImage,s.backdropFilter,s.boxShadow,s.borderBottomWidth]}"
TRANSPARENT=['rgba(0, 0, 0, 0)','none','none','none','0px']
def serve(route):
    u=urlsplit(route.request.url);host=u.hostname.split('.')[0];path=u.path
    if host not in CASES:return route.abort()
    if host in ('journal','learn','career'):
        prefix='blog' if host=='journal' else host
        if not path.startswith(('/home/','/lab/','/'+prefix+'/','/2024/','/2025/','/2026/','/second-page/')):path='/'+prefix+path
    if host in ('explore','projects','universe','epoch') and path in ('/','/zh/'):path='/'+host+path
    if path.endswith('/'):path+='index.html'
    file=(ROOT/path.lstrip('/')).resolve()
    if not file.is_relative_to(ROOT) or not file.is_file():return route.fulfill(status=404,body='Missing')
    return route.fulfill(path=file,content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')
def check(page,host,slug,width):
    page.goto('https://'+host+'.light-year.space'+slug);page.evaluate('document.fonts.ready')
    mast=page.locator('header[data-poetic-navigation],header[data-poetic-disclosure]').first
    button=mast.locator('button[aria-controls][aria-expanded]').filter(visible=True).first
    assert mast.evaluate(PAINT)==TRANSPARENT,(host,slug,width,'closed paint')
    if not button.count():
        assert mast.locator('nav').first.is_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        return 'horizontal'
    nav=page.locator('#'+button.get_attribute('aria-controls'));main=page.locator('main').first
    for y in (0,500):
        page.evaluate('(y)=>scrollTo(0,y)',y);page.wait_for_timeout(80)
        # Deliberately non-sticky masts are unavailable after scrolling away.
        if not button.evaluate('e=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight}'):continue
        before=main.bounding_box()['y'];scroll=page.evaluate('scrollY');r=button.bounding_box()
        page.mouse.click(r['x']+r['width']/2,r['y']+r['height']/2)
        page.wait_for_function("document.querySelector('[data-poetic-disclosure-open]')!==null")
        page.wait_for_function("document.querySelector('[data-poetic-menu-space]').getBoundingClientRect().height>0")
        assert nav.evaluate(PAINT)==TRANSPARENT,(host,slug,width,y,'expanded paint')
        assert mast.evaluate(PAINT)==TRANSPARENT,(host,slug,width,y,'expanded mast paint')
        space=page.locator('[data-poetic-menu-space]').bounding_box()['height'];aft=main.bounding_box()['y'];n=nav.bounding_box()
        assert space>=n['height']-1 and aft-before>=space-2,(host,slug,width,y,before,aft,space)
        assert abs(page.evaluate('scrollY')-scroll)<2,(host,slug,width,y,'opening scroll jump')
        clip=main.evaluate("e=>[e.getBoundingClientRect().top,parseFloat(e.style.getPropertyValue('--poetic-menu-clip'))||0]")
        assert clip[0]+clip[1]>=n['y']+n['height']-2,(host,slug,width,y,'foreground overlap',clip,n)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(host,slug,width)
        page.keyboard.press('Escape');page.wait_for_function("!document.querySelector('[data-poetic-menu-space]')")
        assert not nav.is_visible() and abs(main.bounding_box()['y']-before)<2,(host,slug,width,y,'collapse changes reading position')
    return 'disclosure'
def run():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('MOBILE_NAV_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
        for host,slugs in CASES.items():
            if os.getenv('MOBILE_NAV_SCOPE') and host!=os.environ['MOBILE_NAV_SCOPE']:continue
            for slug in slugs:
                for width in (320,390,768):
                    page=browser.new_page(viewport={'width':width,'height':844},locale='en-US',reduced_motion='reduce');page.route('**/*',serve);page.set_default_timeout(7000)
                    result=check(page,host,slug,width);page.close();print('PASS',result,host,slug,width,flush=True)
            if host=='www':
                # Isolate the disclosure animation from independent ambient motion.
                page=browser.new_page(viewport={'width':390,'height':844},locale='en-US',reduced_motion='no-preference');page.route('**/*',serve);page.goto('https://www.light-year.space/');page.evaluate('document.fonts.ready');page.locator('#starlight-switch').evaluate('e=>{if(e.getAttribute("aria-pressed")==="true")e.click()}')
                samples=page.evaluate("""async()=>{const btn=document.querySelector('#menu-toggle'),sample=async()=>{const values=[];const start=performance.now();while(performance.now()-start<1800){await new Promise(requestAnimationFrame);values.push(document.querySelector('[data-poetic-menu-space]')?.getBoundingClientRect().height||0)}return values};btn.click();const up=await sample(),target=document.querySelector('#navigation').offsetHeight;btn.click();const down=await sample();return {up,down,target}}""")
                assert samples['target']>0 and abs(samples['up'][-1]-samples['target'])<2 and any(1<v<samples['target']-1 for v in samples['up']),samples
                assert samples['down'][-1]==0 and any(1<v<samples['target']-1 for v in samples['down']),samples
                page.close();print('PASS actual eased 280ms reversible flow animation',flush=True)
        browser.close()
if __name__=='__main__':run()
