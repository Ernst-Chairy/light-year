"""Focused Journal mast regression on the actual public paths (no network)."""
import os, json, mimetypes
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('JOURNAL_NAV_SHOTS','/tmp/journal-navigation'))
OUT.mkdir(exist_ok=True,parents=True)
HOST='https://journal.light-year.space'
posts=json.loads((ROOT/'blog/posts.json').read_text())['posts']
def serve(route):
    u=urlparse(route.request.url)
    if u.hostname not in ('journal.light-year.space','light-year.space','www.light-year.space'):return route.abort()
    path=u.path
    if u.hostname=='journal.light-year.space' and path in ('/','/zh/'):path='/blog'+path
    if path.endswith('/'):path+='index.html'
    p=(ROOT/path.lstrip('/')).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file():return route.fulfill(status=404,body='not found')
    return route.fulfill(path=p,content_type=mimetypes.guess_type(p.name)[0])
def translated(series):return next(p for p in posts if p.get('series')==series and not p.get('revision_pending') and p.get('translations',{}).get('en') and not p.get('volume_index'))
ordinary=translated(None);observ=translated('observations');fusheng=translated('fusheng')
with sync_playwright() as p:
    opt={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
    if os.environ.get('CHROMIUM_EXECUTABLE'):opt['executable_path']=os.environ['CHROMIUM_EXECUTABLE']
    else:opt['channel']='chrome'
    browser=p.chromium.launch(**opt)
    for lang in ['en','zh']:
        ctx=browser.new_context(locale='en-US' if lang=='en' else 'zh-CN',reduced_motion='reduce')
        ctx.route('**/*',serve)
        page=ctx.new_page()
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        paths=[('front','/' if lang=='en' else '/zh/'),('observations','/blog/observations/'),('fusheng','/blog/fusheng/'),('ordinary-article',ordinary['url']+('en/' if lang=='en' else '')),('observations-article',observ['url']+('en/' if lang=='en' else '')),('fusheng-article',fusheng['url']+('en/' if lang=='en' else '')),('legacy','/second-page/daily-routine.html')]
        for width in [1440,768,390,320]:
            page.set_viewport_size({'width':width,'height':960 if width>=768 else 844})
            for name,path in paths:
                page.goto(HOST+path)
                if page.locator('html').get_attribute('lang').startswith('zh')!=(lang=='zh'):
                    page.locator('#blog-language').click()
                    page.wait_for_function("document.documentElement.lang.startsWith('zh')==="+('true' if lang=='zh' else 'false'))
                page.evaluate('document.fonts.ready')
                mast=page.locator('.blog-header[data-poetic-navigation="journal"]')
                assert mast.count()==1,path
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,lang,path)
                assert mast.evaluate("e=>{const s=getComputedStyle(e);return s.borderBottomWidth==='0px' && s.backgroundColor==='rgba(0, 0, 0, 0)' && s.backgroundImage==='none' && s.boxShadow==='none' && s.backdropFilter==='none'}")
                nav=mast.locator('nav');menu=mast.locator('#journal-menu')
                if width<=900:
                    assert menu.is_visible(),(name,width)
                    menu.click()
                    assert nav.is_visible()
                else:assert not menu.is_visible()
                assert nav.locator('a').count()==4
                a=nav.locator('a').first
                # Force exact local face in this visible state (no font race).
                page.evaluate('document.fonts.ready')
                family=a.evaluate("e=>getComputedStyle(e).fontFamily")
                assert ('Light Year Navigation Brush' if lang=='zh' else 'Light Year Navigation Tangerine') in family
                assert a.evaluate("e=>[...document.fonts].some(f=>f.status==='loaded'&&getComputedStyle(e).fontFamily.includes(f.family.replaceAll('\"','')))"),(name,width,lang,family)
                assert nav.locator('[aria-current]').count()==1
                assert nav.locator('[aria-current]').evaluate("e=>getComputedStyle(e,'::after').opacity")=='1'
                if width in (390,1440):page.screenshot(path=OUT/f'{name}-{lang}-{width}.png',animations='disabled')
                if width<=900:
                    page.keyboard.press('Escape')
                    assert menu.get_attribute('aria-expanded')=='false'
                    assert not nav.is_visible()
                page.evaluate('scrollTo(0,250)')
                page.wait_for_function("document.querySelector('.blog-header').classList.contains('scrolled')")
                assert mast.evaluate("e=>{const s=getComputedStyle(e);return s.borderBottomWidth==='0px' && s.backgroundColor==='rgba(0, 0, 0, 0)' && s.backgroundImage==='none' && s.boxShadow==='none' && s.backdropFilter==='none'}"),(name,width,lang,'scrolled transparent')
                if width in (390,1440) and name in ('front','fusheng-article'):page.screenshot(path=OUT/f'{name}-{lang}-{width}-scrolled.png',animations='disabled')
                assert page.locator('footer a[href="/atom.xml"]').count()==1
        assert not errors,errors
        ctx.close()
    browser.close()
print('PASS 7 Journal landing/topic/article/archived paths × EN/ZH × 320/390/768/1440: actual loaded approved faces, active star, transparent and scroll mast, exact 4 nav links, keyboard menu and RSS retained, no overflow/JS errors.')
