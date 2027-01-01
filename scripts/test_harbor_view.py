"""Original twelve-year fictional harbor, unchanged panoramic chart and local save."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('/tmp/harbor-views');OUT.mkdir(exist_ok=True)
HOST='https://explore.light-year.space'
PLAN=[(3,1,41,21,63),(3,2,56,22,60),(3,0,60,22,56),(3,0,61,23,57),(3,0,64,24,64),(3,0,67,25,60),(3,1,79,26,58),(1,0,68,26,53),(3,1,76,27,55),(3,1,86,28,56),(1,0,76,29,58),(3,0,73,30,59)]
def route(r):
    u=urlparse(r.request.url)
    if u.hostname not in ('explore.light-year.space','light-year.space','www.light-year.space'):return r.abort()
    path=u.path
    if path=='/':path='/explore/'
    if path.endswith('/'):path+='index.html'
    f=ROOT/path.lstrip('/')
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
    return r.fulfill(status=404,body='Not found')
def run():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('HARBOR_CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
        for lang in ('en','zh-CN'):
            for width in (320,390,430,768,820,1440,1920):
                ctx=browser.new_context(viewport={'width':width,'height':900 if width>=768 else 844},locale='zh-CN' if lang=='zh-CN' else 'en-US',reduced_motion='reduce')
                ctx.route('**/*',route)
                ctx.add_init_script('Math.random=()=>0.1')
                page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(HOST+'/harbor/classic/',wait_until='domcontentloaded')
                page.wait_for_function('document.documentElement.lang === '+repr(lang))
                page.evaluate('document.fonts.ready')
                assert page.locator('h1').is_visible()
                assert page.locator('.lab-links a').count()==4
                assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--harbor-paper').trim()")=='#e8e5e2'
                assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
                assert page.locator('.port-scene').evaluate("e=>getComputedStyle(e).backgroundImage.includes('/lab/art/harbor.webp') && getComputedStyle(e).backgroundSize.includes('cover')")
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,lang)
                assert page.locator('#coins').inner_text()=='34'
                assert page.locator('#mood').inner_text()=='62'
                assert page.locator('#people').inner_text().startswith('20')
                assert page.locator('.works button').count()==4
                assert page.locator('.rates button').count()==3
                assert page.locator('#timeline span').count()==12
                assert page.locator('#timeline .active').count()==1
                assert page.locator('.works button,.rates button,#advance').evaluate_all("a=>a.every(e=>e.getBoundingClientRect().height>=44 && e.getBoundingClientRect().right<=innerWidth+1)")
                def capture(name,focus=None):
                    if width not in (390,820,1440):return
                    if focus:page.locator(focus).scroll_into_view_if_needed()
                    page.screenshot(path=OUT/f'harbor-{name}-{lang}-{width}.png',animations='disabled')
                capture('opening')
                capture('council','#table')
                for i,(a,t,coins,people,mood) in enumerate(PLAN):
                    page.locator('.works button').nth(a).click()
                    page.locator('.rates button').nth(t).click()
                    assert page.locator('.works button').nth(a).get_attribute('aria-pressed')=='true'
                    assert page.locator('.rates button').nth(t).get_attribute('aria-pressed')=='true'
                    assert page.locator('#prediction .split').count()==3
                    if i==1:capture('policy','#table')
                    page.locator('#advance').click()
                    assert page.locator('#coins').inner_text()==str(coins)
                    assert page.locator('#people').inner_text().startswith(str(people))
                    assert page.locator('#mood').inner_text()==str(mood)
                    assert page.locator('#history details').count()==i+1
                    assert page.locator('#timeline .passed').count()==i+1
                    if i==2:
                        assert page.locator('[data-passport] b').inner_text()=='1/3'
                        page.reload();assert page.locator('#history details').count()==3
                        assert page.locator('#coins').inner_text()==str(coins)
                        page.locator('#language').click()
                        assert page.locator('html').get_attribute('lang')!=lang
                        assert page.locator('#coins').inner_text()==str(coins)
                        page.locator('#language').click()
                assert page.locator('#result').is_visible() and not page.locator('#table').is_visible()
                assert page.locator('#result h2').inner_text()==('A restless port' if lang=='en' else '涌动的港湾')
                assert page.locator('#result a').get_attribute('href')=='/postcards/?scene=harbor&date=1851-12-31'
                capture('last-year','#result')
                page.locator('#reset').click()
                assert page.locator('#confirm').is_visible()
                page.locator('#confirm button[value="no"]').click()
                assert page.locator('#history details').count()==12
                page.locator('#reset').click();page.locator('#confirm button[value="yes"]').click()
                page.wait_for_function("document.querySelector('#coins').textContent==='34' && document.querySelectorAll('#history details').length===0")
                assert page.locator('#coins').inner_text()=='34'
                assert page.locator('#history details').count()==0
                assert page.locator('[data-passport] b').inner_text()=='1/3'
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                assert not errors,errors
                ctx.close()
        browser.close()
    print('14 bilingual responsive harbor views, 168 original yearly decision results, 3-year stamp, reload, language, reset cancel/confirm, final postcard route and original panoramic art verified.')
if __name__=='__main__':run()
