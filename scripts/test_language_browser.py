"""New-language selection across actual public controller pages.
The same files are served locally; the cross-host test emulates the HTTPS routing
without contacting production or modifying DNS.
"""
import os, json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlsplit, unquote
from playwright.sync_api import sync_playwright
from test_design import ROOT, serve

PAGES=(
 '/', '/about/', '/blog/', '/blog/fusheng/', '/blog/observations/',
 '/explore/', '/projects/', '/learn/', '/learn/excel/', '/learn/excel/resources/',
 '/learn/non-life/', '/learn/english/', '/learn/japanese/', '/learn/career-roadmap/',
 '/learn/market-entry/', '/learn/sql/', '/learn/python/', '/learn/power-bi/',
 '/career/', '/career/jobs/', '/universe/', '/universe/light-time/',
 '/epoch/', '/orrery/', '/harbor/', '/postcards/',
)
HOST_ROOTS={'learn':'learn','career':'career','journal':'blog','projects':'projects','explore':'explore','universe':'universe','epoch':'epoch'}
def assert_lang(page,expected,url):
    response=page.goto(url,wait_until='load')
    assert response and response.ok,(url,response.status if response else None)
    page.wait_for_function('expected=>document.documentElement.lang===expected',arg=expected,timeout=5000)
    assert page.locator('h1').count()>=1,url
    return page.locator('h1').first.inner_text()

def local_checks(browser,origin):
    for locale,expected in [('zh-CN','zh-CN'),('en-US','en'),('ja-JP','en')]:
        # Japanese belongs to a course, not the site chrome; other locales fall back to English.
        context=browser.new_context(locale=locale,viewport={'width':390,'height':844},reduced_motion='reduce')
        page=context.new_page()
        for path in PAGES:
            portal = path in {'/', '/about/', '/projects/', '/explore/', '/blog/', '/universe/', '/epoch/', '/learn/', '/career/'}
            assert_lang(page,'en' if portal else expected,origin+path)
            assert page.evaluate("localStorage.getItem('light-year.language')") is None,(locale,path,'automatic selection saved')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(locale,path,'horizontal overflow')
        context.close()

def cross_host(browser):
    context=browser.new_context(locale='en-US',viewport={'width':1440,'height':900},reduced_motion='reduce')
    def route(r):
        parsed=urlsplit(r.request.url)
        if parsed.hostname!='light-year.space' and not parsed.hostname.endswith('.light-year.space'):
            return r.abort()
        path=unquote(parsed.path).lstrip('/')
        host=parsed.hostname.split('.')[0]
        prefix=HOST_ROOTS.get(host,'')
        choices=([ROOT/prefix/path,ROOT/path] if prefix and (not path or path.startswith('zh/')) else [ROOT/path,ROOT/prefix/path])
        for item in choices:
            if item.is_dir():item=item/'index.html'
            if item.is_file() and item.resolve().is_relative_to(ROOT):
                return r.fulfill(path=item)
        return r.fulfill(status=404,body='not found')
    context.route('https://**/*',route)
    page=context.new_page()
    assert_lang(page,'en','https://light-year.space/')
    # The published feed is authoritative for titles, alt editions and covers.
    posts=[x for x in json.loads((ROOT/'blog/posts.json').read_text())['posts'] if not x.get('revision_pending')]
    def recent_key(post):
        stamp=datetime.fromisoformat(post['published'].replace('Z','+00:00'))
        editorial=post.get('source_date') if post.get('editorial') and not post.get('series') else None
        return editorial or stamp.astimezone(timezone(timedelta(hours=8))).date().isoformat(), stamp.timestamp()
    recent=sorted((post for post in posts if not post.get("series")),key=recent_key,reverse=True)[:3]
    top=recent[0]; edition=top.get('translations',{}).get('en'); first=page.locator('#posts .post').first
    expected_title=edition['title'] if edition else top['title']
    expected_path=top['url']+('en/' if edition else '')
    page.wait_for_function("title=>document.querySelector('#posts .post h3').textContent===title",arg=expected_title)
    assert first.get_attribute('href').endswith(expected_path)
    assert first.locator('img').get_attribute('src')==top['cover']
    translated=next(x for x in posts if x.get('translations',{}).get('en'))
    page.locator('#open-search').click()
    page.locator('#query').fill(translated['translations']['en']['title'])
    assert page.locator('#matches a[href$="'+translated['url']+'en/"]').count()==1
    page.locator('#dismiss').click()
    assert not any(c['name']=='ly_language' for c in context.cookies())
    page.locator('#language').click()
    assert page.locator('html').get_attribute('lang')=='zh-Hans'
    page.wait_for_function("title=>document.querySelector('#posts .post h3').textContent===title",arg=top['title'])
    assert first.get_attribute('href').endswith(top['url'])
    assert first.locator('h3').inner_text()==top['title']
    cookies=[c for c in context.cookies() if c['name']=='ly_language']
    assert len(cookies)==1 and cookies[0]['value']=='zh-CN' and cookies[0]['secure']
    assert cookies[0]['domain']=='.light-year.space'
    for host in HOST_ROOTS:
        assert_lang(page,'en',f'https://{host}.light-year.space/')
        assert_lang(page,'zh-Hans' if host in ('projects','explore','journal') else 'zh-CN',f'https://{host}.light-year.space/zh/')
    # A new direct English edition must retain its language without replacing the selected Chinese UI.
    article='https://journal.light-year.space/2026/12/30/fusheng-1900-lessons-by-lamplight/en/'
    assert_lang(page,'en',article)
    assert [c['value'] for c in context.cookies() if c['name']=='ly_language']==['zh-CN']
    assert_lang(page,'zh-CN','https://career.light-year.space/zh/')
    page.locator('#language').click()
    assert_lang(page,'en','https://learn.light-year.space/')
    assert_lang(page,'en','https://journal.light-year.space/')
    assert_lang(page,'en','https://www.light-year.space/')
    # On return, the shared preference takes precedence over an earlier origin-local choice.
    assert_lang(page,'en','https://light-year.space/')
    context.close()

if __name__=='__main__':
    with sync_playwright() as p, serve(ROOT) as origin:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
        local_checks(browser,origin); cross_host(browser)
        browser.close()
    print('26 page entry points x three device locales, preference persistence and real HTTPS-host cookie emulation passed.')
