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

DESKS = (("work", {"Projects","Technology","History"}), ("study", {"Study","Kaoyan","Languages","Economics","task"}), ("notes", set()))
def desk(post):
    return next(key for key,tags in DESKS if not tags or tags.intersection(post["tags"]))
FRONT = POSTS[:1] + [post for key,_ in DESKS for post in POSTS[1:] if desk(post)==key]

def serve(route):
    url = urlparse(route.request.url)
    if url.hostname not in ('journal.light-year.space','www.light-year.space','light-year.space'):
        return route.abort()
    path=url.path
    if url.hostname == 'journal.light-year.space' and path in ('/','/zh/'):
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
    assert page.locator('.journal-sky').evaluate("e=>getComputedStyle(e).position==='fixed'")
    assert cards.first.get_attribute('data-desk')=='lead'
    assert page.locator('.journal-card[data-desk=study]').count()==sum(desk(p)=='study' for p in POSTS[1:])
    if width==390:
        assert cards.first.locator('.journal-picture').bounding_box()['width'] >= cards.first.bounding_box()['width']*.65
        assert cards.first.locator('.journal-picture').bounding_box()['height'] <= 300
    assert page.locator('.journal-search summary').is_visible()
    assert not page.locator('#blog-search').is_visible()
    assert page.locator('.journal-search').get_attribute('open') is None
    assert page.locator('#journal-motion').get_attribute('aria-pressed')=='true'
    expected=66 if width<=760 else 74 if width<=1080 else 82
    assert abs(page.locator('.blog-header .blog-nav').bounding_box()['height']-expected)<=1,(width,expected)
    assert page.locator('#journal-menu').is_visible()==(width<=900)
    assert page.locator('#journal-navigation').is_visible()==(width>900)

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
        assert page.locator(".journal-night-art").evaluate("e=>getComputedStyle(e).backgroundImage.includes('journal-city-at-night.webp')")
        assert page.locator("h1").inner_text()==("光年手记" if lang=="zh" else "The Light-Year Journal")
        assert page.locator('.journal-details .editorial').first.is_visible()
        assert visible_links(page)==[href(x,lang) for x in FRONT]
        assert page.locator('.journal-desk').evaluate_all("(items)=>items.map(e=>e.dataset.desk)")==[key for key,_ in DESKS if any(desk(p)==key for p in POSTS[1:])]
        assert page.locator('.journal-card').evaluate_all("(a)=>a.map(e=>Number(e.dataset.rank))")==[POSTS.index(p) for p in FRONT]
        assert page.locator('.blog-footer a[href="/atom.xml"]').count()==1
        page.evaluate('document.fonts.ready')
        page.evaluate('Promise.all([...document.images].map(i=>{i.loading="eager";return i.decode()}))')
        for width,height in ((320,900),(360,800),(390,844),(430,932),(820,1180),(1440,900),(1920,1080)):
            check_width(page,width,height)
            if width in (390,820,1440):
                page.screenshot(path=OUT/f'journal-{lang}-{width}.png',animations='disabled')
        # Check the real responsive menu (not a second tall navigation row).
        page.set_viewport_size({'width':390,'height':844})
        menu=page.locator('#journal-menu')
        nav=page.locator('#journal-navigation')
        assert menu.get_attribute('aria-expanded')=='false' and not nav.is_visible()
        menu.focus()
        page.keyboard.press('Enter')
        assert menu.get_attribute('aria-expanded')=='true' and nav.is_visible()
        assert nav.locator('a').count()==4
        page.screenshot(path=OUT/f'journal-{lang}-menu-390.png',animations='disabled')
        nav.locator('a').first.focus()
        page.keyboard.press('Escape')
        assert menu.get_attribute('aria-expanded')=='false' and menu.evaluate("e=>e===document.activeElement")
        menu.click()
        nav.locator('a[href="/blog/observations/"]').click()
        assert urlparse(page.url).path=='/blog/observations/' and page.locator('.journal-intro').is_visible()
        page.goto(url)
        assert not page.locator('#journal-navigation').is_visible()
        page.set_viewport_size({'width':1440,'height':900})
        for key,_ in DESKS:
            heading=page.locator(f'.journal-desk[data-desk="{key}"]')
            if heading.count():
                heading.scroll_into_view_if_needed()
                page.screenshot(path=OUT/f'journal-{lang}-{key}-1440.png',animations='disabled')
        page.set_viewport_size({'width':390,'height':844})
        page.locator('.journal-desk').first.scroll_into_view_if_needed()
        page.screenshot(path=OUT/f'journal-{lang}-desk-390.png',animations='disabled')
        page.set_viewport_size({'width':1440,'height':900})
        page.locator('.journal-search summary').click()
        assert page.locator('#blog-topic').is_visible() and page.locator('#blog-sort').is_visible()
        page.locator('#blog-search').fill('no-article-journal-smoke-987654321')
        assert page.locator('#blog-empty').is_visible() and not visible_links(page)
        page.locator('#blog-reset').click()
        expected=[href(x,lang) for x in POSTS]
        assert visible_links(page)==[href(x,lang) for x in FRONT]
        assert page.locator('.journal-desk').count() > 0
        page.locator('#blog-sort').select_option('oldest')
        assert visible_links(page)==list(reversed(expected))
        assert page.locator('.journal-desk').count()==0
        page.reload()
        assert page.locator('#blog-sort').input_value()=='oldest'
        page.locator('#blog-topic').select_option('Projects')
        assert visible_links(page)==[href(x,lang) for x in reversed(POSTS) if 'Projects' in x['tags']]
        page.locator('#blog-sort').select_option('latest')
        assert visible_links(page)==[href(x,lang) for x in POSTS if 'Projects' in x['tags']]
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
        print(f'Journal {lang}: 7 widths, unified masthead and mobile keyboard menu, all original posts and cover assets, search/tag/sort, switching language with query and reload, article, independent series, RSS link.',flush=True)
        page.close()
    # Fixed world and autonomous animation genuinely operate, not just click effects.
    motion=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='no-preference')
    motion.route('**/*',serve)
    motion.goto(HOST+'/zh/')
    assert motion.locator('body').get_attribute('data-motion')=='moving'
    canvas=motion.locator('.journal-stars')
    start=canvas.evaluate('e=>e.toDataURL()')
    motion.wait_for_timeout(1200)
    assert canvas.evaluate('e=>e.toDataURL()')!=start
    world=motion.locator('.journal-sky')
    box=world.bounding_box()
    first=motion.locator('.journal-card').first.bounding_box()
    motion.evaluate('window.scrollTo(0,680)')
    motion.wait_for_timeout(400)
    assert world.bounding_box()==box
    assert motion.locator('.journal-card').first.bounding_box()['y']<first['y']-500
    motion.screenshot(path=OUT/'journal-moving-scroll-1440.png')
    motion.wait_for_timeout(2600)
    motion.screenshot(path=OUT/'journal-moving-scroll-1440-later.png')
    motion.locator('#journal-motion').click()
    assert motion.locator('body').get_attribute('data-motion')=='paused'
    assert motion.locator('.journal-haze').evaluate("e=>getComputedStyle(e).animationPlayState")=='paused'
    still=canvas.evaluate('e=>e.toDataURL()')
    motion.wait_for_timeout(600)
    assert canvas.evaluate('e=>e.toDataURL()')==still
    motion.locator('#journal-motion').click()
    assert motion.locator('body').get_attribute('data-motion')=='moving'
    motion.close()
    print('Verified autonomous star motion, fixed frame while content scrolls, and pause/resume.',flush=True)
    # The three Home entries must already be correct with scripts and feed disabled.
    for lang in ('en','zh'):
        for js in (False,True):
            context=browser.new_context(java_script_enabled=js, viewport={'width':390,'height':844}, locale='zh-CN')
            page=context.new_page()
            def offline_feed(route):
                if urlparse(route.request.url).path=='/atom.xml':
                    return route.abort()
                return serve(route)
            page.route('**/*',offline_feed)
            home='https://www.light-year.space'+('/zh/' if lang=='zh' else '/')
            assert page.goto(home).ok
            links=page.locator('#posts .post')
            expected=[HOST+href(p,lang) for p in POSTS[:3]]
            assert links.evaluate_all("(a)=>a.map(e=>e.getAttribute('href'))")==expected
            assert links.locator('h3').all_text_contents()==[(p.get('translations',{}).get('en',{}).get('title',p['title']) if lang=='en' else p['title']) for p in POSTS[:3]]
            assert links.locator('img').evaluate_all("a=>a.map(e=>e.getAttribute('src'))")==[p['cover'] for p in POSTS[:3]]
            if js:
                page.locator('#journal').scroll_into_view_if_needed()
                page.screenshot(path=OUT/f'home-journal-initial-{lang}-390.png',animations='disabled')
            context.close()
    print('Home both editions: latest three exact before JavaScript, with unavailable Atom; existing dedicated covers and native URL.',flush=True)
    browser.close()
