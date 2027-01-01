"""New city map and save isolation regressions; no requests leave the local checkout."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes,os,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('FOGCITY_SHOTS','/tmp/harbor-views'));OUT.mkdir(exist_ok=True)
HOST='https://explore.light-year.space'
def route(r):
 u=urlparse(r.request.url)
 if u.hostname not in ('explore.light-year.space','light-year.space','www.light-year.space'):return r.abort()
 path=u.path
 if path=='/':path='/explore/'
 if path.endswith('/'):path+='index.html'
 f=(ROOT/path.lstrip('/')).resolve()
 if f.is_relative_to(ROOT) and f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
 return r.fulfill(status=404,body='Not found')
def main():
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('HARBOR_CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
  for lang in ['en','zh-CN']:
   for width in [320,390,820,1440]:
    ctx=browser.new_context(viewport={'width':width,'height':900 if width>=820 else 844},locale='zh-CN' if lang=='zh-CN' else 'en-US',reduced_motion='reduce')
    ctx.route('**/*',route)
    ctx.add_init_script("Date.now=()=>1840000;localStorage.setItem('light-year.harbor.v1',JSON.stringify({classicMarker:1}))")
    page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    assert page.goto(HOST+'/harbor/',wait_until='domcontentloaded').status==200
    page.wait_for_function('document.documentElement.lang === '+repr(lang))
    assert page.locator('#year').inner_text()=='1840'
    assert page.locator('#plots .plot').count()==11 and page.locator('#district-list button').count()==11
    assert page.locator('#harbor-image').evaluate('e=>e.complete&&e.naturalWidth>0')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,width)
    assert page.locator('.harbor-backdrop').evaluate('e=>getComputedStyle(e).position')=='fixed'
    assert page.locator('.harbor-backdrop').evaluate("e=>getComputedStyle(e).backgroundImage.includes('moonlit-quays.webp') && getComputedStyle(e).filter==='none' && !getComputedStyle(e,'::before').backgroundImage.includes('url(')")
    assert page.evaluate("async()=>{const im=new Image(); im.src='/harbor/moonlit-quays.webp?v=b48066676f40'; await im.decode(); return im.naturalWidth === 1672 && im.naturalHeight === 941}")
    assert page.locator('body').get_attribute('data-motion')=='paused'
    page.wait_for_function("document.querySelector('.harbor-backdrop').dataset.waterReady==='true'")
    if width in [390,1440]:page.screenshot(path=OUT/f'city-opening-{lang}-{width}.png',animations='disabled')
    if width<760:
     page.locator('#menu-toggle').click();assert page.locator('#navigation').is_visible()
     page.keyboard.press('Escape');assert page.locator('#menu-toggle').get_attribute('aria-expanded')=='false'
    page.locator('#map-zoom').click();assert page.locator('#map-world').evaluate('e=>e.scrollWidth>e.parentElement.clientWidth')
    page.locator('#map-fit').click()
    page.locator('#plots [data-site="grain"]').click();assert page.locator('#plots [data-site="grain"]').get_attribute('aria-pressed')=='true'
    page.locator('#map-build').click();assert 'planned' in page.locator('#plots [data-site="grain"]').get_attribute('class')
    page.locator('#district-list [data-site="water"]').click();page.locator('#build').click()
    assert page.locator('#queue button').count()==2
    if width in [390,1440]:page.locator('#map-scroll').scroll_into_view_if_needed();page.wait_for_timeout(500);page.screenshot(path=OUT/f'city-planning-{lang}-{width}.png',animations='disabled')
    page.locator('#advance').click()
    assert page.locator('#year').inner_text()=='1841';assert 'built' in page.locator('#plots [data-site="grain"]').get_attribute('class')
    page.locator('#advance').click();page.locator('#advance').click()
    assert page.locator('#year').inner_text()=='1843'
    assert page.locator('[data-passport] b').inner_text()=='1/3'
    page.reload();assert page.locator('#year').inner_text()=='1843'
    page.locator('#language').click();assert page.locator('html').get_attribute('lang')!=lang
    assert page.locator('#year').inner_text()=='1843';page.locator('#language').click()
    assert page.locator('#history details').count()==3
    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.harbor.v1')).classicMarker") == 1
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,width,'after')
    assert not errors,errors
    ctx.close()
  # Actual independently moving background, with construction map fully off screen.
  for width,height in [(1440,900),(390,844)]:
   ctx=browser.new_context(viewport={'width':width,'height':height},locale='zh-CN',reduced_motion='no-preference');ctx.route('**/*',route)
   page=ctx.new_page();page.goto(HOST+'/harbor/');page.wait_for_function("document.querySelector('.harbor-backdrop').dataset.waterReady==='true'")
   page.locator('.chronicle').scroll_into_view_if_needed();page.wait_for_timeout(500)
   rect=page.locator('#map-scroll').bounding_box();assert rect['y']+rect['height']<0,(width,rect)
   fixed=page.locator('.harbor-backdrop').bounding_box();before=page.locator('.chronicle').bounding_box()['y']
   a=page.locator('#harbor-water-motion').evaluate('e=>e.toDataURL()');page.wait_for_timeout(800);b=page.locator('#harbor-water-motion').evaluate('e=>e.toDataURL()')
   assert a!=b,(width,'background-only canvas pixels should change')
   page.evaluate('scrollBy(0,-100)');assert page.locator('.harbor-backdrop').bounding_box()==fixed
   assert abs(page.locator('.chronicle').bounding_box()['y']-before)>50
   page.locator('#motion-control').click();page.wait_for_timeout(300)
   a=page.locator('#harbor-water-motion').evaluate('e=>e.toDataURL()');page.wait_for_timeout(650);b=page.locator('#harbor-water-motion').evaluate('e=>e.toDataURL()')
   assert a==b,(width,'paused background must be stable')
   page.screenshot(path=OUT/f'city-background-only-{width}.png')
   ctx.close()
  # Complete a deterministic successful charter through the real in-page state machine.
  ctx=browser.new_context(viewport={'width':1440,'height':900},locale='en-US',reduced_motion='reduce');ctx.route('**/*',route)
  page=ctx.new_page();page.goto(HOST+'/harbor/');page.wait_for_selector('#plots .plot')
  # Generate a replayable save, then exercise the final year through the actual UI.
  seed=1840
  raw=page.evaluate('''()=>{const G=FogCity;let s=G.initial(1840);while(s.turn<98&&s.status==='active'){const x=G.inspect(s),p=[];if(s.coins>=65)for(const k of ['water','grain','homes','old-quay','beacon','clinic','outer-quay','upper-homes','garden']){const z=G.sites.find(a=>a.id===k);if(z.era>G.era(s.turn)||s.levels[k]>=3)continue;if((k==='water'||k==='clinic')&&x.services<s.pop+9||k==='grain'&&x.food<s.pop+6||k.includes('homes')&&x.homes<s.pop+8||k.includes('quay')&&x.ships>=x.cap-2||k==='beacon'&&s.levels[k]<2||k==='garden'&&s.coins>125){p.push(k);break}}s=G.step(s,p,1)}return G.persist(s)}''')
  page.evaluate("(r)=>localStorage.setItem('light-year.harbor.city99.v1',JSON.stringify({game:r,plan:[],rate:1,selected:'garden'}))",raw)
  page.reload();assert page.locator('#year').inner_text()=='1938'
  page.locator('#advance').click();assert page.locator('#year').inner_text()=='1939'
  assert page.locator('#result').is_visible() and page.locator('#history details').count()==99
  assert page.locator('#result a').get_attribute('href')=='/postcards/?scene=harbor'
  page.locator('#map-scroll').scroll_into_view_if_needed();page.wait_for_timeout(500);page.screenshot(path=OUT/'city-built-1939.png',animations='disabled')
  page.locator('#result').scroll_into_view_if_needed();page.wait_for_timeout(500);page.screenshot(path=OUT/'city-legacy-1939.png',animations='disabled')
  assert page.locator('#plots .built').count()>5
  with page.expect_download() as dl:page.locator('#download-map').click()
  f=Path(dl.value.path());data=f.read_text();assert '<svg ' in data and 'data:image/webp;base64,' in data and 'Lantern gardens' in data
  with page.expect_download() as dl:page.locator('#export').click()
  assert len(Path(dl.value.path()).read_text().splitlines())==100
  page.locator('#reset').click();page.locator('#confirm button[value=no]').click();assert page.locator('#year').inner_text()=='1939'
  page.locator('#reset').click();page.locator('#confirm button[value=yes]').click()
  # Native dialog close is queued asynchronously; wait for the reset render, not the click.
  page.wait_for_function("document.querySelector('#year').textContent==='1840' && document.querySelector('#result').hidden && document.querySelectorAll('#history details').length===0 && !document.querySelector('#advance').disabled")
  assert page.locator('#year').inner_text()=='1840'
  ctx.close();browser.close()
 print('Fogcity: 8 bilingual real route viewports, map build & zoom, passport and replay save isolation, 99-year ending, reset, postcode link.')
if __name__=='__main__':main()
