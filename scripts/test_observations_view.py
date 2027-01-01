"""Offline social Observations issue and reader acceptance; never publish."""
import mimetypes, os, hashlib
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from build_blog import POSTS, article_url

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('JOURNAL_VIEWS','/tmp/journal-views'))
HOST='https://journal.light-year.space'
OBS=[x for x in POSTS if x.get('series')=='observations']

def serve(route):
    url=urlparse(route.request.url)
    if url.hostname!='journal.light-year.space':
        return route.abort()
    path=url.path
    if path in ('/','/zh/'):
        path='/blog'+path
    if path.endswith('/'):
        path+='index.html'
    file=(ROOT/path.lstrip('/')).resolve()
    if not file.is_relative_to(ROOT) or not file.is_file():
        return route.fulfill(status=404,body='Not found')
    return route.fulfill(path=file,content_type=mimetypes.guess_type(file.name)[0])

def ensure(page):
    assert page.locator('body.observation-room').count()==1
    assert page.locator('#observations-room-style').count()==1
    assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
    assert page.locator('#journal-reader-style').count()==0
    assert page.locator('.observation-sky').evaluate("e=>getComputedStyle(e).position==='fixed'")
    assert page.locator('.observation-night-art').evaluate("e=>getComputedStyle(e).backgroundImage.includes('observations-rain-night.webp')")
    assert page.locator('#observation-motion').get_attribute('aria-pressed')=='true'
    assert page.locator('.observation-rain').evaluate("c=>c.width>0&&c.height>0")
    assert page.locator('.blog-footer a[href="/atom.xml"]').count()==1
    assert page.locator('.blog-footer a').count()==1
    assert page.locator('#journal-menu').count()==1
    assert page.locator('#journal-navigation a').count()==4
    page.evaluate('document.fonts.ready')
    page.evaluate('Promise.all([...document.images].map(i=>{i.loading="eager";return i.decode()}))')

def mast(page,width):
    height=66 if width<=760 else 74 if width<=1080 else 82
    assert abs(page.locator('.blog-header .blog-nav').bounding_box()['height']-height)<=1,(width,height)
    assert page.locator('#journal-menu').is_visible()==(width<=900)
    assert page.locator('#journal-navigation').is_visible()==(width>900)

def menu_test(page, lang, filename):
    page.set_viewport_size({'width':390,'height':844})
    menu=page.locator('#journal-menu')
    nav=page.locator('#journal-navigation')
    page.wait_for_timeout(150)  # Let the actual matchMedia resize/menu-close event settle.
    assert menu.get_attribute('aria-expanded')=='false'
    menu.focus()
    page.keyboard.press('Enter')
    assert menu.get_attribute('aria-expanded')=='true' and nav.is_visible()
    assert nav.locator('a').count()==4
    page.screenshot(path=OUT/filename,animations='disabled')
    nav.locator('a').first.focus()
    page.keyboard.press('Escape')
    assert menu.get_attribute('aria-expanded')=='false' and menu.evaluate("e=>e===document.activeElement")

def covers(page, selector):
    assert page.locator(selector).evaluate_all("imgs=>imgs.every(i=>i.naturalWidth>0&&i.naturalHeight>0&&Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height-i.naturalWidth/i.naturalHeight)<.04&&getComputedStyle(i).objectFit==='contain')")

def links(page):
    return page.locator('.journal-card:visible h2 a').evaluate_all("xs=>xs.map(a=>a.getAttribute('href'))")

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ['CHROMIUM_PATH'],args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage']) if 'CHROMIUM_PATH' in os.environ else p.chromium.launch(channel='chrome')
    OUT.mkdir(parents=True,exist_ok=True)
    for lang in ('en','zh-CN'):
        page=browser.new_page(locale='en-US' if lang=='en' else 'zh-CN',reduced_motion='reduce')
        page.on('pageerror',lambda e:errors.append(str(e)))
        errors=[]
        page.route('**/*',serve)
        url=HOST+'/blog/observations/'
        assert page.goto(url).ok
        ensure(page)
        if not page.locator('html').get_attribute('lang').startswith(lang):
            page.locator('#blog-language').click()
        expected=[article_url(x,lang) for x in OBS]
        assert links(page)==expected
        assert page.locator('.journal-count').count()==0
        assert str(len(OBS)) in page.locator('#search-status').inner_text()
        assert page.locator('#search-status').get_attribute('role')=='status'
        assert page.locator('.journal-card .journal-picture img').evaluate_all("imgs=>imgs.map(i=>i.getAttribute('src'))")==[x['cover'] for x in OBS]
        for width,height in ((320,844),(360,800),(390,844),(430,932),(820,1180),(1440,900),(1920,1080)):
            page.set_viewport_size({'width':width,'height':height})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,width,'listing')
            mast(page,width)
            covers(page,'.journal-card .journal-picture img')
            assert links(page)==expected
            if width in (390,820,1440):
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=OUT/f'observations-{lang}-{width}.png',animations='disabled')
                page.evaluate("window.scrollTo(0,document.querySelector('.journal-list').offsetTop)")
                page.screenshot(path=OUT/f'observations-{lang}-{width}-issues.png',animations='disabled')
        menu_test(page,lang,f'observations-menu-{lang}-390.png')
        page.locator('#journal-menu').click()
        page.locator('#journal-navigation a[href="/blog/"]').click()
        assert urlparse(page.url).path in ('/blog/','/blog/zh/') and page.locator('.journal-list').is_visible()
        page.goto(url)
        page.set_viewport_size({'width':1440,'height':900})
        assert links(page)==expected
        assert not page.locator('.observation-filters').evaluate("e=>e.open")
        page.locator('.observation-filters summary').click()
        assert page.locator('.observation-filters').evaluate("e=>e.open")
        page.locator('#blog-sort').select_option('oldest')
        assert links(page)==list(reversed(expected))
        page.locator('#blog-search').fill('OECD')
        assert len(links(page))==1 and 'the-empty-desk' in links(page)[0]
        assert '1' in page.locator('#search-status').inner_text()
        page.locator('#blog-reset').click()
        assert links(page)==expected
        page.locator('#blog-topic').select_option('AI')
        assert len(links(page))==1 and 'the-empty-desk' in links(page)[0]
        page.locator('#blog-language').click()
        other='zh-CN' if lang=='en' else 'en'
        assert page.locator('html').get_attribute('lang').startswith(other) and len(links(page))==1
        page.reload()
        assert page.locator('#blog-topic').input_value()=='AI' and len(links(page))==1
        assert page.locator('.observation-filters').evaluate('e=>e.open')
        page.locator('#blog-reset').click()
        page.locator('#blog-language').click()
        assert links(page)==expected
        for post,target in zip(OBS,expected):
            page.goto(url)
            page.locator(f'.journal-card h2 a[href="{target}"]').click()
            assert urlparse(page.url).path==target
            ensure(page)
            assert page.locator('.article-body').get_attribute('lang')==lang
            assert page.locator('.article-hero h1').text_content().strip()==(post['translations']['en']['title'] if lang=='en' else post['title'])
            assert page.locator('.article-cover img').get_attribute('src')==post['cover']
            assert page.locator('.article-hero time').count()==2
            assert page.locator('.article-hero time').last.inner_text()==post['evidence_cutoff']
            assert page.locator('.article-body #source-1 a').count()==1
            texts=page.locator('.article-body').inner_text()
            refs=page.locator('.article-body a').evaluate_all("xs=>xs.map(a=>a.getAttribute('href'))")
            name='desk' if 'the-empty-desk' in target else ('city' if 'the-city-and-fifteen-minutes' in target else 'wage' if 'seventy-cents-and-an-hour' in target else 'article-'+post['date'])
            for width,height in ((320,844),(360,800),(390,844),(430,932),(820,1180),(1440,900),(1920,1080)):
                page.set_viewport_size({'width':width,'height':height})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(target,width)
                mast(page,width)
                covers(page,'.article-cover img')
                assert page.locator('.article-body').bounding_box()['width']<=701
                if lang=='zh-CN':
                    assert page.locator('.article-hero h1').evaluate("e=>getComputedStyle(e).textWrapStyle==='balance'")
                    if name=='city':
                        phrases=page.locator('.article-hero h1 .headline-phrase')
                        assert phrases.all_text_contents()==["城市的平均值，","等车人的十五分钟"]
                        assert phrases.evaluate_all("""items=>items.length===2 && items[1].getBoundingClientRect().top>items[0].getBoundingClientRect().top && items.every(e=>e.scrollWidth<=e.clientWidth+1)"""),(target,width)
                if width>=1440:
                    assert page.locator('.article-body').bounding_box()['width']>=690
                assert page.locator('.article-body').inner_text()==texts
                assert page.locator('.article-body a').evaluate_all("xs=>xs.map(a=>a.getAttribute('href'))")==refs
                assert page.locator('.reading-sidebar').is_visible()
                assert page.locator('.article-cover img').evaluate("i=>getComputedStyle(i).animationName==='none'")
                if width<=430:
                    assert page.locator('.data-figure .graph-row strong').evaluate_all("""values=>values.every(e=>{
                        const r=document.createRange();r.selectNodeContents(e);
                        const rects=[...r.getClientRects()],box=e.getBoundingClientRect();
                        return rects.length===1&&rects[0].left>=box.left-1&&rects[0].right<=box.right+1;
                    })"""),(target,width,'numeric value and unit must stay together')
                    assert page.locator('.data-figure .graph-track').evaluate_all("tracks=>tracks.every(e=>e.getBoundingClientRect().width>=30)"),(target,width,'bar track width')
                if width in (390,1440):
                    r=page.locator('.article-cover').bounding_box()
                    assert r['y']+r['height']<=height,(target,width,r)
                if width in (390,820,1440):
                    page.evaluate('window.scrollTo(0,0)')
                    page.screenshot(path=OUT/f'observation-{name}-{lang}-{width}.png',animations='disabled')
                    page.evaluate("window.scrollTo(0,window.scrollY+document.querySelector('.article-body').getBoundingClientRect().top-document.querySelector('.blog-header').offsetHeight-12)")
                    page.screenshot(path=OUT/f'observation-{name}-{lang}-{width}-text.png',animations='disabled')
                    if page.locator('.article-body .data-figure').count():
                        page.locator('.article-body .data-figure').first.scroll_into_view_if_needed()
                        page.screenshot(path=OUT/f'observation-{name}-{lang}-{width}-figure.png',animations='disabled')
                    elif name=='wage':
                        page.locator('.article-body table').scroll_into_view_if_needed()
                        page.screenshot(path=OUT/f'observation-{name}-{lang}-{width}-table.png',animations='disabled')
            menu_test(page,lang,f'observation-{name}-menu-{lang}-390.png')
            if name in ('city','desk'):
                page.locator('.article-body details summary').first.click()
                assert page.locator('.article-body details[open]').count()>0
            elif name=='wage':
                assert page.locator('.article-body table tbody tr').count()==2
                values=page.locator('.article-body table tbody tr').all_inner_texts()
                for expected,actual in zip(('2026','2027'),values):
                    assert expected in actual, (target,values)
                assert all(x in texts for x in ('13.90','14.60','603','633','43.38','43.36'))
                assert page.locator('.article-body ol li[id^="source-"]').count()==6
                assert page.locator('.article-body #source-5 a').get_attribute('href')=='https://www.gesetze-im-internet.de/sgb_4/__8.html'
            size=page.locator('.article-body').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")
            page.locator('button[data-reading-size="large"]').click()
            assert page.locator('.article-body').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")>size
            page.locator('button[data-reading-size="medium"]').click()
            if name=='city':
                assert page.locator('.article-body .data-figure').count()==3
                def result():
                    return [page.locator(f'[data-{key}]').inner_text() for key in ('backlog-one','backlog-two','spare-capacity')]
                assert result()==['0','0','5']
                page.locator('#ride-demand').evaluate("e=>{e.value=140;e.dispatchEvent(new Event('input',{bubbles:true}))}")
                assert result()==['35','70','0']
                page.locator('#ride-supply').evaluate("e=>{e.value=140;e.dispatchEvent(new Event('input',{bubbles:true}))}")
                assert result()==['0','0','0']
                page.locator('#ride-demand').evaluate("e=>{e.value=100;e.dispatchEvent(new Event('input',{bubbles:true}))}")
                page.locator('#ride-supply').evaluate("e=>{e.value=105;e.dispatchEvent(new Event('input',{bubbles:true}))}")
                assert result()==['0','0','5']
            page.locator('.locale-edition-link').click()
            assert page.locator('.article-body').get_attribute('lang')==other
            assert urlparse(page.url).path==article_url(post,other)
            page.locator('.locale-edition-link').click()
            assert page.locator('.article-body').get_attribute('lang')==lang
        assert not errors,errors
        page.close()
    # Genuine motion and pause with an independent fixed layer, while article
    # artwork is off-screen. No test-only animation or forced style changes.
    for lang,width in (('zh-CN',390),('en',1440)):
        page=browser.new_page(locale=lang,viewport={'width':width,'height':844 if width==390 else 900},reduced_motion='no-preference')
        page.route('**/*',serve)
        assert page.goto(HOST+article_url(OBS[0],lang)).ok
        rain=page.locator('.observation-rain');sky=page.locator('.observation-sky')
        page.locator('.article-body h2').first.scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        assert page.locator('.article-cover').bounding_box()['y']+page.locator('.article-cover').bounding_box()['height']<0
        bbox=sky.bounding_box()
        a=rain.evaluate('c=>c.toDataURL()')
        page.screenshot(path=OUT/f'observation-motion-a-{lang}-{width}.png')
        page.wait_for_timeout(6000)
        assert rain.evaluate('c=>c.toDataURL()')!=a
        page.screenshot(path=OUT/f'observation-motion-b-{lang}-{width}.png')
        page.evaluate('scrollBy(0,350)')
        assert sky.bounding_box()==bbox
        page.locator('#observation-motion').click()
        assert page.locator('#observation-motion').get_attribute('aria-pressed')=='true'
        frozen=rain.evaluate('c=>c.toDataURL()')
        page.wait_for_timeout(500)
        assert rain.evaluate('c=>c.toDataURL()')==frozen
        page.locator('#observation-motion').click()
        page.wait_for_timeout(500)
        assert rain.evaluate('c=>c.toDataURL()')!=frozen
        page.close()
    page=browser.new_page()
    page.route('**/*',serve)
    for target in ('/','/blog/fusheng/','/2026/12/29/light-year-a-home-on-the-web/en/'):
        assert page.goto(HOST+target).ok
        assert page.locator('#observations-room-style,.observation-sky').count()==0,target
    page.close()
    browser.close()
print('Observations: real native paired articles and index language, seven widths, shared 82/74/66 mast and keyboard menu, single actual entry count, evidence/source labels, full illustrations, existing search/tag/sort/reset, reading size, details, queue thought experiment, independent collections.',flush=True)
