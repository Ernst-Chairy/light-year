"""Scoped Fusheng folio review: existing published story, chronology and paired editions."""
import mimetypes
import os
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from build_blog import POSTS, article_url

ROOT=Path(__file__).resolve().parents[1]
OUT=Path('/tmp/journal-views')
HOST='https://journal.light-year.space'
FUSHENG_CSS='/blog/fusheng.css?v='+sha256((ROOT/'blog/fusheng.css').read_bytes()).hexdigest()[:12]
FU=sorted([x for x in POSTS if x.get('series')=='fusheng'],key=lambda p:(p['volume'],-1 if p.get('volume_index') else p['chapter']))
CH=[x for x in FU if not x.get('volume_index')]
REP={
 '/2026/12/29/fusheng-volume-01/':'volume',
 '/2026/12/29/fusheng-prologue/':'prologue',
 '/2026/12/29/fusheng-1901-seventeen-years/':'seventeen',
}
def serve(route):
    url=urlparse(route.request.url)
    if url.hostname!='journal.light-year.space':
        return route.abort()
    path=url.path
    if path in ('/','/zh/'):
        path='/blog'+path
    if path.endswith('/'): path+='index.html'
    file=(ROOT/path.lstrip('/')).resolve()
    if not file.is_relative_to(ROOT) or not file.is_file():
        return route.fulfill(status=404,body='Not found')
    return route.fulfill(path=file,content_type=mimetypes.guess_type(file.name)[0])

def ensure(page):
    assert page.locator(f'link[href="{FUSHENG_CSS}"]').count()==1
    assert page.locator('link[href^="/blog/fusheng.css?"]').count()==1
    assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
    assert page.locator('#journal-reader-style,#observations-room-style').count()==0
    assert page.locator('.blog-footer a[href="/atom.xml"]').count()==1
    assert page.locator('.blog-footer a').count()==1
    assert page.locator('body.fusheng-room').count()==1
    assert page.locator('#folio-atmosphere-style').count()==1
    assert page.locator('.folio-atmosphere').evaluate("e=>getComputedStyle(e).position==='fixed'&&getComputedStyle(e).pointerEvents==='none'")
    assert page.locator('#folio-motion').get_attribute('aria-pressed')=='true'
    assert page.locator('.folio-night-art').evaluate("i=>i.complete&&i.naturalWidth>0")

    assert page.locator('#journal-navigation a').count()==4
    assert page.locator('#journal-menu').count()==1
    page.evaluate('document.fonts.ready')
    page.evaluate('Promise.all([...document.images].map(i=>{i.loading="eager";return i.decode()}))')

def mast(page,width,entry=False):
    height=66 if width<=760 else 74 if width<=1080 else 82
    assert abs(page.locator('.blog-header .blog-nav').bounding_box()['height']-height)<=1,(width,height)
    assert page.locator('#journal-menu').is_visible()==(width<=900)
    assert page.locator('#journal-navigation').is_visible()==(width>900)
    position=page.locator('.blog-header').evaluate("e=>getComputedStyle(e).position")
    assert (position=='sticky')==entry,(width,position,entry)

def menu_test(page, filename):
    page.evaluate("window.scrollTo(0,0)")
    page.set_viewport_size({'width':390,'height':844})
    menu=page.locator('#journal-menu')
    nav=page.locator('#journal-navigation')
    menu.focus()
    page.keyboard.press('Enter')
    assert menu.get_attribute('aria-expanded')=='true' and nav.is_visible()
    assert nav.locator('a').count()==4
    page.screenshot(path=OUT/filename,animations='disabled')
    nav.locator('a').first.focus()
    page.keyboard.press('Escape')
    assert menu.get_attribute('aria-expanded')=='false' and menu.evaluate("e=>e===document.activeElement")

def covers(page,selector):
    assert page.locator(selector).evaluate_all("imgs=>imgs.every(i=>i.naturalWidth>0&&i.naturalHeight>0&&Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height-i.naturalWidth/i.naturalHeight)<.04&&getComputedStyle(i).objectFit==='contain')")

def links(page):
    return page.locator('.journal-card:visible h2 a').evaluate_all("a=>a.map(e=>e.getAttribute('href'))")

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ['CHROMIUM_PATH'],args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage']) if 'CHROMIUM_PATH' in os.environ else p.chromium.launch(channel='chrome')
    OUT.mkdir(parents=True,exist_ok=True)
    for lang in ('en','zh-CN'):
        page=browser.new_page(locale='en-US' if lang=='en' else 'zh-CN',reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('**/*',serve)
        url=HOST+'/blog/fusheng/'
        assert page.goto(url).ok
        ensure(page)
        if page.locator('html').get_attribute('lang')!=lang:
            page.locator('#blog-language').click()
        assert page.locator('link[href="/blog/fusheng-series.css?v=3"]').count()==1
        expected=[article_url(x,lang) for x in FU]
        assert links(page)==expected
        assert page.locator('.journal-count').count()==0
        assert str(len(FU)) in page.locator('#search-status').inner_text()
        assert page.locator('#search-status').get_attribute('role')=='status'
        assert page.locator('.chronicle-cover img').evaluate("i=>i.naturalWidth===700&&i.naturalHeight===933")
        assert page.locator('.volume-shelf-card').count()==len([x for x in FU if x.get('volume_index')])
        for width,height in ((320,844),(360,800),(390,844),(430,932),(820,1180),(1440,900),(1920,1080)):
            page.set_viewport_size({'width':width,'height':height})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,width,'index')
            mast(page,width,entry=True)
            covers(page,'.chronicle-cover img,.journal-card .journal-picture img')
            if width in (390,820,1440):
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=OUT/f'fusheng-{lang}-{width}.png',animations='disabled')
                page.evaluate("window.scrollTo(0,document.querySelector('.journal-list').offsetTop)")
                page.screenshot(path=OUT/f'fusheng-{lang}-{width}-register.png',animations='disabled')
        menu_test(page,f'fusheng-menu-{lang}-390.png')
        page.locator('#journal-menu').click()
        page.locator('#journal-navigation a[href="/blog/"]').click()
        assert urlparse(page.url).path in ('/blog/','/blog/zh/') and page.locator('.journal-list').is_visible()
        page.goto(url)
        page.set_viewport_size({'width':1440,'height':900})
        assert links(page)==expected
        page.locator('#blog-sort').select_option('latest')
        assert links(page)==list(reversed(expected))
        page.locator('#blog-reset').click()
        assert links(page)==expected
        page.locator('#blog-search').fill('no-such-entry-75931')
        assert page.locator('#blog-empty').is_visible() and not links(page)
        page.locator('#blog-reset').click()
        page.locator('#blog-search').fill('Wusong')
        assert 0<len(links(page))<len(FU)
        page.locator('#blog-reset').click()
        page.locator('.volume-shelf-card').first.click()
        assert page.url.endswith(expected[0])
        assert page.locator('.volume-chapter-link').evaluate_all("xs=>xs.map(e=>e.getAttribute('href'))")==[article_url(x,lang) for x in CH]
        assert page.locator('.volume-chapter').evaluate_all("xs=>xs.map(e=>parseInt(e.getAttribute('value')))")==[x['chapter'] for x in CH]
        page.locator('.volume-chapter-link').first.click()
        assert page.url.endswith(article_url(CH[0],lang))
        assert page.locator('.volume-back').get_attribute('href')==expected[0]
        for post,path in zip(FU,expected):
            assert page.goto(HOST+path).ok,path
            ensure(page)
            assert page.locator('.article-body').get_attribute('lang')==lang
            assert page.locator('.article-body').evaluate("e=>getComputedStyle(e).color")=='rgb(232, 232, 231)'
            assert page.locator('.article-hero h1').is_visible()
            assert page.locator('.article-cover img').get_attribute('src')==post['cover']
            assert page.locator('link[rel="canonical"]').get_attribute('href')==HOST+path
            assert page.locator('.article-hero time[itemprop="datePublished"]').count()==1
            assert page.locator('.reading-sidebar').is_visible()
            if post.get('volume_index'):
                assert page.locator('.reading-outline').is_visible()
                assert page.locator('#article-outline a').count()==1
            if 'seventeen-years' in path:
                assert page.locator('.reading-outline').is_visible()
                assert page.locator('#article-outline a').count()>=5
            txt=page.locator('.article-body').inner_text()
            hrefs=page.locator('.article-body a').evaluate_all("xs=>xs.map(e=>e.getAttribute('href'))")
            for width,height in ((320,844),(360,800),(390,844),(430,932),(820,1180),(1440,900),(1920,1080)) if post['url'] in REP else ((390,844),):
                page.set_viewport_size({'width':width,'height':height})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
                mast(page,width)
                covers(page,'.article-cover img')
                assert page.locator('.article-body').inner_text()==txt
                assert page.locator('.article-body a').evaluate_all("xs=>xs.map(e=>e.getAttribute('href'))")==hrefs
                assert page.locator('.article-body').evaluate("e=>e.getBoundingClientRect().width<=680&&parseFloat(getComputedStyle(e).lineHeight)/parseFloat(getComputedStyle(e).fontSize)>=1.85")
                assert page.locator('.article-cover img').evaluate("e=>getComputedStyle(e).animationName==='none'")
                if width in (390,1440):
                    r=page.locator('.article-cover').bounding_box()
                    assert r['y']+r['height']<=height,(path,width,r)
                if post['url'] in REP and width in (390,820,1440):
                    n=REP[post['url']]
                    page.evaluate('window.scrollTo(0,0)')
                    page.screenshot(path=OUT/f'folio-{n}-{lang}-{width}.png',animations='disabled')
                    page.evaluate("window.scrollTo(0,window.scrollY+document.querySelector('.article-body').getBoundingClientRect().top-70)")
                    page.screenshot(path=OUT/f'folio-{n}-{lang}-{width}-text.png',animations='disabled')
                    if post.get('volume_index'):
                        page.locator('.volume-directory').scroll_into_view_if_needed()
                        page.screenshot(path=OUT/f'folio-{n}-{lang}-{width}-chapters.png',animations='disabled')
            if post['url'] in REP:
                menu_test(page,f'folio-{REP[post["url"]]}-menu-{lang}-390.png')
                size=page.locator('.article-body').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")
                page.locator('button[data-reading-size="large"]').click()
                assert page.locator('.article-body').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")>size
                page.locator('button[data-reading-size="medium"]').click()
                other='zh-CN' if lang=='en' else 'en'
                page.locator('.locale-edition-link').click()
                assert urlparse(page.url).path==article_url(post,other)
                assert page.locator('.article-body').get_attribute('lang')==other
                page.locator('.locale-edition-link').click()
                assert urlparse(page.url).path==path
        assert not errors,errors
        page.close()
    page=browser.new_page()
    page.route('**/*',serve)
    for route in ('/','/blog/observations/','/2026/12/29/light-year-a-home-on-the-web/en/'):
        assert page.goto(HOST+route).ok
        assert page.locator('link[href^="/blog/fusheng.css"]').count()==0
        assert page.locator('#folio-atmosphere-style,.folio-atmosphere').count()==0
    page.close()
    # Real active animation on the selected, fixed, native illustration.
    # Check both locale paths and orientation, pause, resume and reduced motion.
    for lang in ('zh-CN','en'):
        for width,height in ((390,844),(820,1180),(1280,800),(1440,900)):
            page=browser.new_page(locale=lang,viewport={'width':width,'height':height},reduced_motion='no-preference')
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.route('**/*',serve)
            route=HOST+'/2026/12/29/fusheng-prologue/'+('en/' if lang=='en' else '')
            assert page.goto(route).ok
            page.locator('.folio-night-art').evaluate('i=>i.decode()')
            assert page.locator('.folio-night-art').evaluate("i=>i.currentSrc.includes(innerWidth>innerHeight?'landscape.webp':'portrait.webp')")
            assert page.locator('.folio-night-art').evaluate("i=>i.naturalWidth===(innerWidth>innerHeight?1672:1024)")
            page.evaluate('document.fonts.ready')
            sky=page.locator('.folio-atmosphere')
            box=sky.bounding_box()
            text_y=page.locator('.article-body').bounding_box()['y']
            # Use stable page-space scrolling outside the cover, not image animation.
            page.evaluate("scrollTo(0,scrollY+document.querySelector('.article-body').getBoundingClientRect().top-100)")
            page.wait_for_timeout(240)
            assert sky.bounding_box()==box,(lang,width)
            assert page.locator('.article-body').bounding_box()['y']<text_y
            canvas=page.locator('.folio-moving-light')
            a=canvas.evaluate("c=>c.toDataURL()")
            page.wait_for_timeout(800)
            assert canvas.evaluate("c=>c.toDataURL()")!=a,(lang,width,'real canvas')
            if width in (390,1440):
                page.screenshot(path=OUT/f'folio-motion-{lang}-{width}-a.png')
                page.wait_for_timeout(2200)
                page.screenshot(path=OUT/f'folio-motion-{lang}-{width}-b.png')
            page.evaluate('scrollTo(0,0)')
            btn=page.locator('#folio-motion')
            btn.click()
            assert btn.get_attribute('aria-pressed')=='true'
            paused=canvas.evaluate("c=>c.toDataURL()")
            page.wait_for_timeout(300)
            assert canvas.evaluate("c=>c.toDataURL()")==paused
            btn.click()
            assert btn.get_attribute('aria-pressed')=='false'
            page.wait_for_timeout(300)
            assert canvas.evaluate("c=>c.toDataURL()")!=paused
            page.emulate_media(reduced_motion='reduce')
            page.wait_for_function("document.querySelector('#folio-motion').getAttribute('aria-pressed')==='true'")
            assert btn.get_attribute('aria-pressed')=='true'
            paused=canvas.evaluate("c=>c.toDataURL()")
            page.wait_for_timeout(300)
            assert canvas.evaluate("c=>c.toDataURL()")==paused
            assert not errors,errors
            page.close()
    browser.close()
print('Fusheng: 14 works / 28 real language editions, full cover art, unchanged chapter order and period links, volume navigation, reader controls, seven-width representative screenshots, 82/74/66 mast and keyboard menu, non-sticky immersive readers, separate collection boundary.',flush=True)
