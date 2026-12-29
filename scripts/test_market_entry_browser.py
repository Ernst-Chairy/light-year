"""Navigation, real-figure chart controls and responsive evidence lab."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import serve, ROOT

def run(browser,origin,out):
    for width in (320,390,820,1440):
        page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        def check(name):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,name)
            if out and width in (390,1440):page.screenshot(path=str(out/f'market-entry-{name}-{width}.png'),animations='disabled')
        page.goto(origin+'/learn/')
        assert page.locator('.available-courses .course-card').count()==7
        page.locator('#open-market-entry').click()
        assert page.url.endswith('/market-entry/')
        assert page.locator('.market-rooms article').count()==2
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
        assert not errors,errors
        page.close()
if __name__=='__main__':
    out=Path(os.environ['NONLIFE_SCREENSHOTS']) if os.environ.get('NONLIFE_SCREENSHOTS') else None
    if out:out.mkdir(parents=True,exist_ok=True)
    with serve(ROOT) as origin,sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--no-sandbox']);run(browser,origin,out);browser.close()
    print("Four-market browser tests: source data, metric/year changes, downloads, language, responsive layout passed.")
