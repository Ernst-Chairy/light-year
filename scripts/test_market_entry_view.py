"""Capture the existing five evidence-lab pages and verify original data/model controls."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('/tmp/market-entry-views');OUT.mkdir(exist_ok=True)
HOST='https://learn.light-year.space'
PAGES=['','macro/','trade/','financial-model/','working-capital/']
def route(r):
    u=urlparse(r.request.url)
    if u.hostname not in ('learn.light-year.space','light-year.space','www.light-year.space'):return r.abort()
    path=u.path
    if path.startswith('/market-entry/'):path='/learn'+path
    if path.endswith('/'):path+='index.html'
    f=ROOT/path.lstrip('/')
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
    return r.fulfill(status=404,body='Not found')
def run():
    files=list((ROOT/'learn/market-entry').rglob('index.html'))
    assert len(files)==5 and all('/learn/market-entry/course.css' in f.read_text() for f in files)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for lang in ('en','zh-CN'):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={'width':width,'height':900 if width>=820 else 844},locale='zh-CN' if lang=='zh-CN' else 'en-US',reduced_motion='reduce',accept_downloads=True)
                ctx.route('**/*',route);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                def capture(name,focus=None):
                    if width not in (390,820,1440):return
                    if focus:page.locator(focus).scroll_into_view_if_needed()
                    page.screenshot(path=OUT/f'entry-{name}-{lang}-{width}.png',animations='disabled')
                for path in PAGES:
                    name=path.rstrip('/') or 'overview'
                    page.goto(HOST+'/market-entry/'+path,wait_until='domcontentloaded')
                    page.wait_for_function('document.documentElement.lang === '+repr(lang))
                    page.evaluate('document.fonts.ready')
                    assert page.locator('h1').is_visible()
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--market-study-paper').trim()")=='#e4eaf0'
                    assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,lang,width)
                    assert page.locator('header nav a').evaluate_all("a=>a.every(e=>e.getBoundingClientRect().width>0 && e.getBoundingClientRect().right<=innerWidth+1)")
                    assert page.locator('select').evaluate_all('a=>a.every(e=>e.getBoundingClientRect().height>=44)')
                    capture(name)
                    if not path:
                        assert page.locator('.market-rooms article').count()==4
                        assert page.locator('.market-facts strong').all_text_contents()==['4','64','0']
                        if width==390:
                            with page.expect_download() as info:page.locator('a[download]').click()
                            assert info.value.path().read_bytes()==(ROOT/'learn/market-entry/files/market-entry-practice.zip').read_bytes()
                    elif path=='macro/':
                        assert page.locator('#year').input_value()=='2025'
                        assert page.locator('#bars .bar-row').first.get_attribute('data-country')=='IDN'
                        assert page.locator('#bars .bar-row').first.locator('strong').inner_text()=='275.6'
                        page.locator('#metric').select_option('gdp_growth_pct')
                        assert page.locator('#bars .bar-row').first.get_attribute('data-country')=='VNM'
                        assert page.locator('#bars .bar-row').first.locator('strong').inner_text()=='8.02'
                        page.locator('#year').select_option('2024')
                        assert page.locator('#bars .bar-row').first.locator('strong').inner_text()=='7.04'
                        assert page.locator('.market-table tbody tr:visible').count()==4
                        capture('macro-chart','#bars')
                    elif path=='trade/':
                        assert page.locator('.market-facts strong').all_inner_texts()==['12','0','—']
                        assert page.locator('a[href="https://comtrade.un.org/en/license-agreement"]').count()==1
                    elif path=='financial-model/':
                        assert page.locator('#fin-operating_profit').inner_text()=='34,000'
                        assert page.locator('#fin-funding_gap').inner_text()=='39,000'
                        assert page.locator('#fin-receivables').inner_text()=='54,000'
                        assert page.locator('#fin-rows tr').count()==6
                        for case,profit,gap in [('lag-only','34,000','78,500'),('downside','-11,500','82,900'),('upside','70,300','38,300')]:
                            page.locator('#fin-case').select_option(case)
                            assert page.locator('#fin-operating_profit').inner_text()==profit
                            assert page.locator('#fin-funding_gap').inner_text()==gap
                            if case=='downside':capture('financial-chart','#fin-bars')
                    elif path=='working-capital/':
                        assert page.locator('#wc-profit').inner_text()=='34,000'
                        assert page.locator('#wc-gap').inner_text()=='71,000'
                        assert page.locator('#wc-bars .wc-bar').count()==8
                        assert page.locator('#wc-balances tr').count()==8
                        page.locator('#wc-case').select_option('net60')
                        assert page.locator('#wc-gap').inner_text()=='20,000'
                        assert page.locator('#wc-cash_m6').inner_text()=='13,000'
                        assert page.locator('#wc-peak_ap').inner_text()=='66,000'
                        capture('working-capital-chart','#wc-bars')
                        page.locator('#language').click()
                        assert page.locator('#wc-case').input_value()=='net60' and page.locator('#wc-gap').inner_text()=='20,000'
                        page.locator('#language').click()
                        page.locator('#wc-case').select_option('net30');assert page.locator('#wc-gap').inner_text()=='39,000'
                        page.locator('#wc-case').select_option('immediate');assert page.locator('#wc-cash_m6').inner_text()=='-20,000'
                        assert page.locator('.wc-table table').evaluate('(e)=>e.scrollWidth<=e.parentElement.clientWidth+1')
                        if width==390:
                            page.locator('details').first.locator('summary').click()
                            with page.expect_download() as info:page.locator('a[href$="working-capital-reference.csv"]').click()
                            assert info.value.path().read_bytes()==(ROOT/'learn/market-entry/files/working-capital-reference.csv').read_bytes()
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                page.goto(HOST+'/market-entry/')
                page.locator('.market-rooms a[href$="macro/"]').click()
                page.wait_for_url('**/market-entry/macro/')
                assert page.locator('#bars .bar-row').count()==4
                assert not errors,errors
                ctx.close()
        browser.close()
    print('60 bilingual market-entry page views, original WDI values/years, trade coverage, 4 financial and 4 capital scenarios, both exact downloads and navigation verified.')
if __name__=='__main__':run()
