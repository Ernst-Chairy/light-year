"""Scoped Journal entry acceptance. No network or production publishing."""
import json
import mimetypes
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path('/tmp/journal-views')
HOST = 'https://journal.light-year.space'
POSTS = sorted(
    (p for p in json.loads((ROOT/'blog/posts.json').read_text())['posts']
     if not p.get('series') and not p.get('revision_pending')),
    key=lambda p:(p.get('source_date',p['date']),p['published']), reverse=True,
)

def serve(route):
    url = urlparse(route.request.url)
    if url.hostname != 'journal.light-year.space':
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

def href(post,lang):
    return post['url']+('en/' if lang=='en' and post.get('translations',{}).get('en') else '')

def visible_links(page):
    return page.locator('.journal-card:visible h2 a').evaluate_all("(a)=>a.map(e=>e.getAttribute('href'))")

def check_width(page,width,height):
    page.set_viewport_size({'width':width,'height':height})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),width
    cards=page.locator('.journal-card:visible')
    assert cards.count()==len(POSTS)
    assert cards.first.locator('h2').is_visible()
    assert cards.first.locator('.journal-picture').evaluate("(a)=>getComputedStyle(a.firstElementChild).objectFit==='contain'")
    assert cards.first.locator('.journal-picture img').evaluate("(i)=>Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height - i.naturalWidth/i.naturalHeight)<.025")
    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
    assert cards.nth(1).locator('.journal-picture').bounding_box()['width'] < cards.first.locator('.journal-picture').bounding_box()['width']
    if width==390:
        assert cards.first.locator('.journal-picture').bounding_box()['width'] >= cards.first.bounding_box()['width']*.85
        assert cards.first.locator('.journal-picture').bounding_box()['height'] <= 190
    assert page.locator('#blog-search').is_visible()
    assert page.locator('#blog-topic').is_visible()
    assert page.locator('#blog-sort').is_visible()
    assert page.locator('#blog-reset').is_visible()

with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome')
    OUT.mkdir(parents=True,exist_ok=True)
    for lang in ('en','zh'):
        page=browser.new_page(locale='zh-CN',reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('**/*',serve)
        url=HOST+('/zh/' if lang=='zh' else '/')
        assert page.goto(url).ok
        assert page.locator('html').get_attribute('lang').startswith(lang)
        assert page.locator('#journal-room-style').text_content().strip()==(ROOT/'blog/journal-room.css').read_text().strip()
        assert page.evaluate("getComputedStyle(document.body).colorScheme")== 'dark'
        assert page.evaluate("getComputedStyle(document.body).backgroundImage.includes('radial-gradient')")
        assert page.locator('.journal-details .editorial').first.is_visible()
        assert visible_links(page)==[href(x,lang) for x in POSTS]
        assert page.locator('.blog-footer a[href="/atom.xml"]').count()==1
        page.evaluate('document.fonts.ready')
        page.evaluate('Promise.all([...document.images].map(i=>{i.loading="eager";return i.decode()}))')
        for width,height in ((320,900),(390,844),(820,1180),(1440,900),(1920,1080)):
            check_width(page,width,height)
            if width in (390,820,1440):
                page.screenshot(path=OUT/f'journal-{lang}-{width}.png',animations='disabled')
        page.set_viewport_size({'width':1440,'height':900})
        page.locator('.journal-card:visible').nth(2).scroll_into_view_if_needed()
        page.screenshot(path=OUT/f'journal-{lang}-archive.png',animations='disabled')
        page.locator('#blog-search').fill('no-article-journal-smoke-987654321')
        assert page.locator('#blog-empty').is_visible() and not visible_links(page)
        page.locator('#blog-reset').click()
        expected=[href(x,lang) for x in POSTS]
        assert visible_links(page)==expected
        page.locator('#blog-sort').select_option('oldest')
        assert visible_links(page)==list(reversed(expected))
        page.reload()
        assert page.locator('#blog-sort').input_value()=='oldest'
        page.locator('#blog-topic').select_option('Projects')
        assert visible_links(page)==[href(x,lang) for x in reversed(POSTS) if 'Projects' in x['tags']]
        page.locator('#blog-reset').click()
        page.locator('#blog-search').fill('plan')
        n=len(visible_links(page))
        assert n>0
        page.locator('#blog-language').click()
        other='zh' if lang=='en' else 'en'
        assert page.locator('html').get_attribute('lang').startswith(other)
        assert page.locator('#blog-search').input_value()=='plan' and len(visible_links(page))==n
        assert page.url.startswith(HOST+('/zh/' if other=='zh' else '/')+'?')
        page.reload()
        assert page.locator('html').get_attribute('lang').startswith(other)
        assert page.locator('#blog-search').input_value()=='plan'
        page.locator('#blog-reset').click()
        page.locator('#blog-language').click()
        assert page.locator('html').get_attribute('lang').startswith(lang)
        first=visible_links(page)[0]
        page.locator('.journal-card:visible h2 a').first.click()
        assert urlparse(page.url).path==first
        assert page.locator('.article-body').is_visible()
        assert page.locator('#journal-room-style').count()==0
        for series in ('observations','fusheng'):
            page.goto(url)
            page.locator(f'.blog-nav a[href="/blog/{series}/"]').click()
            assert urlparse(page.url).path==f'/blog/{series}/'
            assert page.locator('.journal-intro').is_visible()
            assert page.locator('#journal-room-style').count()==0
        assert not errors,errors
        print(f'Journal {lang}: 5 widths, all original posts and cover assets, search/tag/sort, switching language with query and reload, article, independent series, RSS link.',flush=True)
        page.close()
    browser.close()
