"""Browser review of the five native exhibit entrances, preserving routes and controls."""
import mimetypes
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path('/tmp/portal-views')
ROUTES = {'journal':'blog','learn':'learn','career':'career','universe':'universe','epoch':'epoch'}

def serve(route):
    url = urlparse(route.request.url)
    host = url.hostname.split('.')[0]
    if url.hostname != f'{host}.light-year.space' or host not in ROUTES:
        return route.abort()
    path = url.path
    if path in ('/','/zh/'):
        path = f'/{ROUTES[host]}{path}'
    if path.endswith('/'):
        path += 'index.html'
    file = (ROOT / path.lstrip('/')).resolve()
    if not file.is_relative_to(ROOT) or not file.is_file():
        return route.fulfill(status=404, body='Not found')
    return route.fulfill(path=file, content_type=mimetypes.guess_type(file.name)[0])

with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome')
    OUT.mkdir(parents=True,exist_ok=True)
    for host in ROUTES:
        for lang in ('en','zh'):
            page = browser.new_page(locale='zh-CN',reduced_motion='reduce')
            page.route('**/*',serve)
            url = f'https://{host}.light-year.space/' + ('zh/' if lang=='zh' else '')
            response = page.goto(url)
            assert response.ok,(host,lang,response.status)
            assert page.locator('html').get_attribute('lang').startswith(lang)
            page.evaluate('document.fonts.ready')
            page.evaluate('Promise.all([...document.images].map(i=>{i.loading="eager";return i.decode()}))')
            for width in (320,390,820,1440):
                page.set_viewport_size({'width':width,'height':900})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(host,lang,width)
                assert page.locator('h1').first.is_visible()
                if host=='epoch':
                    assert page.locator('.epoch-era-tile>.eyebrow').first.is_visible()
                    assert page.locator('.epoch-era-tile>.eyebrow').count()==6
                if width in (390,1440):
                    page.screenshot(path=OUT/f'museum-{host}-{width}-{lang}.png',full_page=True,animations='disabled')
            if host=='journal':
                page.locator('#blog-search').fill('plan')
                assert page.locator('.journal-card:visible').count()>0
                page.locator('#blog-reset').click()
                assert page.locator('#blog-search').input_value()==''
            print('Reviewed',host,lang,flush=True)
            page.close()
    browser.close()
