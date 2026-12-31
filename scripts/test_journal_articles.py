"""Scoped, offline browser acceptance for ordinary Journal article editions."""
import mimetypes
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from build_blog import BLOG_POSTS, SERIES, POSTS, PAGES, article_url

ROOT=Path(__file__).resolve().parents[1]
OUT=Path('/tmp/journal-views')
HOST='https://journal.light-year.space'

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

representatives={
    '/2026/12/29/light-year-a-home-on-the-web/':'web',
    '/2026/12/24/victoria-epoch-a-history-of-institutions/':'history',
    '/2025/03/12/hello-world/':'legacy',
}
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome')
    OUT.mkdir(parents=True,exist_ok=True)
    for post in BLOG_POSTS:
        editions=[post['lang']]+list(post.get('translations',{}))
        for lang in editions:
            page=browser.new_page(locale='zh-CN' if lang=='zh-CN' else 'en-US',reduced_motion='reduce')
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.route('**/*',serve)
            path=article_url(post,lang)
            assert page.goto(HOST+path).ok,path
            assert page.locator('body.journal-reader').count()==1
            assert page.locator('#journal-reader-style').count()==1
            assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
            assert page.locator('.article-body').get_attribute('lang')==lang
            assert page.locator('.article-hero h1').inner_text().strip()==(post.get('translations',{}).get(lang,{}).get('title',post['title']))
            assert page.locator('.article-cover img').get_attribute('src')==post['cover']
            assert page.locator('link[rel="canonical"]').get_attribute('href')==HOST+path
            assert page.locator('link[rel="alternate"][type="application/atom+xml"]').get_attribute('href')=='/atom.xml'
            assert page.locator('.blog-footer a[href="/atom.xml"]').count()==1
            assert page.locator('.article-body').inner_text().strip()
            assert page.locator('.article-hero time[itemprop="datePublished"]').count()==1
            assert page.locator('.reading-sidebar').is_visible()
            page.evaluate('document.fonts.ready')
            page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
            snapshot=page.locator('.article-body').inner_text()
            links=page.locator('.article-body a').evaluate_all("xs=>xs.map(a=>a.getAttribute('href'))")
            for width,height in ((320,844),(390,844),(430,932),(820,1180),(1440,900),(1920,1080)) if post['url'] in representatives else ((390,844),):
                page.set_viewport_size({'width':width,'height':height})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
                assert page.locator('.article-cover img').evaluate("i=>i.naturalWidth>0 && i.naturalHeight>0 && Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height-i.naturalWidth/i.naturalHeight)<.035 && getComputedStyle(i).objectFit==='contain'"),(path,width)
                assert page.locator('.article-cover img').evaluate("i=>getComputedStyle(i).animationName==='none'")
                assert page.locator('.article-body').inner_text()==snapshot
                assert page.locator('.article-body a').evaluate_all("xs=>xs.map(a=>a.getAttribute('href'))")==links
                assert page.locator('.article-body').evaluate("e=>e.getBoundingClientRect().width<=710 && +parseFloat(getComputedStyle(e).lineHeight)/parseFloat(getComputedStyle(e).fontSize)>=1.65")
                if width in (390,1440):
                    r=page.locator('.article-cover').bounding_box()
                    assert r['y']+r['height']<=height,(path,width,r)
                if post['url'] in representatives and width in (390,820,1440):
                    name=representatives[post['url']]
                    page.evaluate('window.scrollTo(0,0)')
                    page.screenshot(path=OUT/f'reader-{name}-{lang}-{width}.png',animations='disabled')
                    page.locator('.article-body').scroll_into_view_if_needed()
                    page.evaluate("window.scrollTo(0,window.scrollY+document.querySelector('.article-body').getBoundingClientRect().top-90)")
                    page.screenshot(path=OUT/f'reader-{name}-{lang}-{width}-text.png',animations='disabled')
                    f=page.locator('.article-body figure:not(.highlight)')
                    if f.count():
                        f.first.scroll_into_view_if_needed()
                        page.screenshot(path=OUT/f'reader-{name}-{lang}-{width}-figure.png',animations='disabled')
                    page.evaluate('window.scrollTo(0,0)')
            if post['url'] in representatives:
                page.set_viewport_size({'width':390,'height':844})
                initial=page.locator('.article-body').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")
                page.locator('button[data-reading-size="large"]').click()
                assert page.locator('.article-body').get_attribute('data-reading-size')=='large'
                assert page.locator('.article-body').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")>initial
                page.locator('button[data-reading-size="medium"]').click()
                outline=page.locator('#article-outline a')
                if outline.count():
                    target=outline.first.get_attribute('href')
                    outline.first.click()
                    assert page.url.endswith(target) and page.locator('.article-body '+target).is_visible()
                page.locator('#reading-top').click()
                assert page.evaluate('scrollY')<=100
                if post.get('translations'):
                    other='en' if lang=='zh-CN' else 'zh-CN'
                    page.locator('.locale-edition-link').click()
                    assert urlparse(page.url).path==article_url(post,other)
                    assert page.locator('.article-body').get_attribute('lang')==other
            assert not errors,(path,errors)
            page.close()
    page=browser.new_page()
    page.route('**/*',serve)
    for key in SERIES:
        samples=[x for x in POSTS if x.get('series')==key]
        for target in (f'/blog/{key}/',article_url(samples[0],samples[0]['lang'])):
            assert page.goto(HOST+target).ok
            assert page.locator('#journal-reader-style').count()==0,target
    for post in PAGES:
        assert page.goto(HOST+post['url']).ok
        assert page.locator('#journal-reader-style').count()==0
    page.close()
    browser.close()
print('Ordinary article reader: all existing articles and language editions; representative 6 widths, covers, figures, original prose and links, text sizing, outline, paired edition, RSS and separate series boundaries.',flush=True)
