"""Review the existing four-week learning ledger, preserving the original local-only checks."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('/tmp/roadmap-views');OUT.mkdir(exist_ok=True)
HOST='https://learn.light-year.space'
DAY_IDS=[[1,2,4,5,6,7],[8,9,11,12,13,14],[15,16,18,19,20,21],[22,23,25,26,27,28]]
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ('learn.light-year.space','light-year.space','www.light-year.space'):return r.abort()
    path=url.path
    if path.startswith('/career-roadmap/'):path='/learn'+path
    if path.endswith('/'):path+='index.html'
    f=ROOT/path.lstrip('/')
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
    return r.fulfill(status=404,body='Not found')
def run():
    files=list((ROOT/'learn/career-roadmap').rglob('index.html'))
    assert len(files)==5 and all('/learn/career-roadmap/roadmap.css' in f.read_text() for f in files)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for lang in ('en','zh-CN'):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={'width':width,'height':900 if width>=820 else 844},locale='zh-CN' if lang=='zh-CN' else 'en-US',reduced_motion='reduce')
                ctx.route('**/*',route)
                page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                for idx in range(5):
                    slug='overview' if idx==0 else 'week-'+str(idx)
                    page.goto(HOST+'/career-roadmap/'+('' if idx==0 else slug+'/'),wait_until='domcontentloaded')
                    page.wait_for_function('document.documentElement.lang === '+repr(lang))
                    page.evaluate('document.fonts.ready')
                    assert page.locator('h1').is_visible()
                    assert page.locator('header nav a').count()==5
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--road-paper').trim()")== '#e5e8ee'
                    assert page.locator('.library-sky').evaluate("e=>getComputedStyle(e).position==='fixed' && e.getBoundingClientRect().width===innerWidth && e.getBoundingClientRect().height===innerHeight")
                    assert page.locator('.library-nebula').evaluate("e=>getComputedStyle(e).backgroundImage.includes(matchMedia('(orientation:landscape)').matches?'/home/art/library-nebula-landscape.webp':'/home/art/library-nebula.webp') && getComputedStyle(e).animationName==='none'")
                    assert page.locator('body').get_attribute('data-learn-sky')==('roadmap' if idx==0 else 'roadmap-week')
                    assert page.locator('.library-footer a').count()==0
                    assert page.locator('.library-footer').inner_text()==page.evaluate("'© '+new Date().getFullYear()+' Isaac Cheney'")
                    assert page.locator('.library-navwrap').bounding_box()['height']==(82 if width>1080 else 74 if width>760 else 66)
                    assert abs(page.locator('.library-brand img').bounding_box()['width']-(39 if width>850 else 34 if width>375 else 31))<.1
                    assert page.locator('#language').bounding_box()['height']==42
                    left=max(.078*width,(width-1250)/2) if width>1080 else (.06 if width>850 else .05 if width>760 else .056)*width
                    assert abs(page.locator('.library-navwrap').bounding_box()['x']-left)<2
                    assert page.locator('.roadmap-main .primary').first.evaluate("e=>getComputedStyle(e).textShadow==='none'")
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(idx,lang,width)
                    assert page.locator('#road-count').inner_text()=='0 / 24'
                    assert page.locator('#road-meter').get_attribute('max')=='24'
                    if width<=900:
                        assert page.locator('#library-menu').is_visible()
                        assert page.locator('#library-nav').is_hidden()
                        page.locator('#library-menu').press('Enter')
                        assert page.locator('#library-nav').is_visible()
                    else:
                        assert page.locator('#library-menu').is_hidden()
                        assert page.locator('#library-nav').is_visible()
                    assert page.locator('header nav a').evaluate_all("a=>a.every(e=>e.getBoundingClientRect().width>0 && e.getBoundingClientRect().right<=innerWidth+1)")
                    if width<=900:
                        page.keyboard.press('Escape')
                        assert page.locator('#library-nav').is_hidden()
                    page.evaluate('document.activeElement.blur()')
                    if idx==0:
                        assert page.locator('.week-card').count()==4
                        assert page.locator('.week-count').all_text_contents()==['0 / 6']*4
                        assert page.locator('.project-pair article').count()==2
                    else:
                        assert page.locator('input[data-day]').evaluate_all('a=>a.map(e=>Number(e.dataset.day))')==DAY_IDS[idx-1]
                        assert page.locator('.road-day dl dt').count()==18
                        assert page.locator('.day-check').evaluate_all('a=>a.every(e=>e.getBoundingClientRect().height>=44)')
                    if width in (390,820,1440):
                        page.screenshot(path=OUT/f'roadmap-{slug}-{lang}-{width}.png',animations='disabled')
                        if idx in (1,2,4):
                            sky=page.locator('.library-sky').bounding_box()
                            page.locator('.road-day').first.scroll_into_view_if_needed()
                            assert sky==page.locator('.library-sky').bounding_box()
                            page.screenshot(path=OUT/f'roadmap-{slug}-day-{lang}-{width}.png',animations='disabled')
                    if idx==1:
                        first=page.locator('input[data-day="1"]')
                        first.check()
                        assert first.is_checked() and page.locator('.road-day.done').count()==1
                        assert page.locator('#road-count').inner_text()=='1 / 24'
                        page.reload();assert first.is_checked()
                        page.locator('#language').click();assert first.is_checked()
                        assert page.locator('html').get_attribute('lang')!=lang
                        page.locator('#language').click()
                        first.uncheck()
                        assert page.locator('#road-count').inner_text()=='0 / 24'
                page.goto(HOST+'/career-roadmap/')
                page.locator('.week-card a').first.click()
                page.wait_for_url('**/career-roadmap/week-1/')
                assert page.locator('.road-day').count()==6
                assert page.locator('a[href="https://learn.light-year.space/excel/resources/"]').count()==1
                assert not errors,errors
                ctx.close()
        browser.close()
    print('60 responsive bilingual study ledger pages, all 24 original session IDs and goals, links, local check persistence/reset, and navigation.')
if __name__=='__main__':run()
