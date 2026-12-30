"""Navigation, real-figure chart controls and responsive evidence lab."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import serve, ROOT

def run(browser,origin,out):
    for width in (320,390,820,1440):
        page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        def check(name):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,name)
            if out and width in (390,1440):page.screenshot(path=str(out/f'market-entry-{name}-{width}.png'),animations='disabled')
        page.goto(origin+'/learn/zh/')
        assert page.locator('.available-courses .course-card').count()==8
        page.locator('#open-market-entry').click()
        assert page.url.endswith('/market-entry/')
        assert page.locator('.market-rooms article').count()==4
        check('overview')
        with page.expect_download() as download:page.locator('a[download]').click()
        assert download.value.path().read_bytes()==(ROOT/'learn/market-entry/files/market-entry-practice.zip').read_bytes()
        page.locator('.market-rooms a[href$="macro/"]').click()
        assert page.locator('#year').input_value()=='2025'
        assert page.locator('#bars .bar-row').first.get_attribute('data-country')=='IDN'
        assert page.locator('#bars .bar-row').first.locator('strong').inner_text()=='275.6'
        assert page.locator('.market-table tbody tr:visible').count()==4
        check('macro')
        page.locator('#metric').select_option('gdp_growth_pct')
        assert page.locator('#bars .bar-row').first.get_attribute('data-country')=='VNM'
        assert page.locator('#bars .bar-row').first.locator('strong').inner_text()=='8.02'
        page.locator('#year').select_option('2024')
        assert page.locator('#bars .bar-row').first.locator('strong').inner_text()=='7.04'
        assert page.locator('.market-table tbody tr:visible').count()==4
        assert page.locator('.market-table tbody tr:visible').first.get_attribute('data-year')=='2024'
        page.locator('#language').click()
        assert page.locator('#metric-title').inner_text()=='Real GDP growth · 2024'
        assert page.locator('#bars .bar-row').first.locator('.bar-name').inner_text()=='Viet Nam'
        check('macro-en')
        page.locator('#language').click()
        page.locator('.excel-pager a[href$="trade/"]').click()
        assert page.locator('.market-facts strong').all_inner_texts()==['12','0','—']
        assert page.locator('a[href="https://comtrade.un.org/en/license-agreement"]').count()==1
        check('trade')
        page.locator('.excel-pager a[href$="financial-model/"]').click()
        assert page.locator('#fin-operating_profit').inner_text()=='34,000'
        assert page.locator('#fin-funding_gap').inner_text()=='39,000'
        assert page.locator('#fin-receivables').inner_text()=='54,000'
        assert page.locator('#fin-rows tr').count()==6
        check('financial')
        if out and width in (390,1440):
            page.locator('#fin-bars').scroll_into_view_if_needed()
            page.screenshot(path=str(out/f'market-entry-financial-chart-{width}.png'),animations='disabled')
        page.locator('#fin-case').select_option('lag-only')
        assert page.locator('#fin-funding_gap').inner_text()=='78,500'
        assert page.locator('#fin-operating_profit').inner_text()=='34,000'
        assert page.locator('#fin-receivables').inner_text()=='108,000'
        page.locator('#fin-case').select_option('downside')
        assert page.locator('#fin-operating_profit').inner_text()=='-11,500'
        assert page.locator('#fin-funding_gap').inner_text()=='82,900'
        assert page.locator('#fin-rows tr').last.locator('td').nth(6).inner_text()=='-82,900'
        page.locator('#language').click()
        assert 'collection lag 2' in page.locator('#fin-inputs').inner_text()
        check('financial-en')
        page.locator('#fin-case').select_option('upside')
        assert page.locator('#fin-operating_profit').inner_text()=='70,300'
        assert page.locator('#fin-funding_gap').inner_text()=='38,300'
        page.locator('#language').click()
        assert '回款滞后 1 月' in page.locator('#fin-inputs').inner_text()
        page.locator('.excel-pager a[href$="working-capital/"]').click()
        assert page.locator('#wc-gap').inner_text()=='71,000'
        assert page.locator('#wc-profit').inner_text()=='34,000'
        assert page.locator('#wc-bars .wc-bar').count()==8
        assert page.locator('#wc-balances tr').count()==8
        check('working-capital')
        assert page.locator('.wc-table table').evaluate('(el)=>el.scrollWidth<=el.parentElement.clientWidth+1')
        if out and width in (390,1440):page.locator('.wc-lab').screenshot(path=str(out/f'market-working-capital-lab-{width}.png'),animations='disabled')
        page.locator('#wc-case').select_option('net60')
        assert page.locator('#wc-gap').inner_text()=='20,000'
        assert page.locator('#wc-cash_m6').inner_text()=='13,000'
        assert page.locator('#wc-peak_ap').inner_text()=='66,000'
        assert page.locator('#wc-balances tr').nth(6).locator('td').nth(4).inner_text()=='33,000'
        page.locator('#language').click()
        assert 'supplier paid 2 month(s)' in page.locator('#wc-terms').inner_text()
        check('working-capital-en')
        assert page.locator('.wc-table table').evaluate('(el)=>el.scrollWidth<=el.parentElement.clientWidth+1')
        page.locator('#wc-case').select_option('net30')
        assert page.locator('#wc-gap').inner_text()=='39,000'
        page.locator('#wc-case').select_option('immediate')
        assert page.locator('#wc-cash_m6').inner_text()=='-20,000'
        page.locator('details').first.locator('summary').click()
        with page.expect_download() as csv_download:page.locator('a[href$="working-capital-reference.csv"]').click()
        assert csv_download.value.path().read_bytes()==(ROOT/'learn/market-entry/files/working-capital-reference.csv').read_bytes()
        page.locator('#language').click()
        assert not errors,errors
        page.close()
if __name__=='__main__':
    out=Path(os.environ['NONLIFE_SCREENSHOTS']) if os.environ.get('NONLIFE_SCREENSHOTS') else None
    if out:out.mkdir(parents=True,exist_ok=True)
    with serve(ROOT) as origin,sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox']);run(browser,origin,out);browser.close()
    print("Four-market browser tests: source data, metric/year changes, downloads, language, responsive layout passed.")
