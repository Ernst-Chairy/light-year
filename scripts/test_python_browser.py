"""Browser regression for independent Python lesson pages and archive."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import serve, ROOT
def check(browser,origin,out):
    for width in (320,390,820,1440):
        page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        def audit(name):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,name)
            assert page.locator('h1').count()==1
            if out and width in (390,1440):page.screenshot(path=str(out/f'python-{name}-{width}.png'),animations='disabled')
        page.goto(origin+'/learn/')
        assert page.locator('.available-courses .course-card').count()==7
        assert page.locator('#open-python').get_attribute('href')=='/learn/python/'
        page.locator('#open-python').click();assert page.url.endswith('/learn/python/')
        audit('overview')
        with page.expect_download() as download:page.locator('a[download][href$="python-practice.zip"]').click()
        assert download.value.path().read_bytes()==(ROOT/'learn/python/files/python-practice.zip').read_bytes()
        page.locator('.route-card a[href$="basics/"]').click()
        assert page.locator('h1').inner_text()=='基础与读取'
        page.locator('#import summary').click()
        assert page.locator('#import tbody tr').count()==6
        page.locator('#import .copy-sql').click()
        page.wait_for_function("!!document.querySelector('#import .copy-feedback').dataset.state")
        page.locator('#missing summary').click()
        assert page.locator('#missing tbody tr').count()==3
        audit('basics')
        page.locator('.excel-pager a[href$="quality/"]').click()
        page.locator('#dedup summary').click()
        assert page.locator('#dedup strong').all_inner_texts()==['34000','31000','3000']
        page.locator('#fanout summary').click()
        assert page.locator('#fanout strong').all_inner_texts()==['5','7','59000']
        page.locator('#merge summary').click()
        assert page.locator('#merge tbody tr').count()==5
        audit('quality')
        page.locator('.excel-pager a[href$="report/"]').click()
        page.locator('#forecast summary').click()
        assert page.locator('#forecast strong').all_inner_texts()==['48000','7000','2']
        assert page.locator('#forecast tbody tr').count()==5
        page.locator('#running summary').click()
        assert page.locator('#running tbody').first.locator('tr').count()==4
        assert page.locator('.cost-chart svg').is_visible()
        audit('report')
        if out and width in (390,1440):page.locator('.cost-chart').screenshot(path=str(out/f'python-chart-{width}.png'),animations='disabled')
        page.evaluate('window.scrollTo(0,0)')
        if width==390:assert page.locator('header nav').bounding_box()['height']<72
        page.locator('#language').click()
        assert page.locator('h1').inner_text()=='Metrics, charts and export'
        assert page.locator('#forecast summary').inner_text()=='Reveal method, code and results'
        assert page.locator('#forecast strong').all_inner_texts()==['48000','7000','2']
        page.locator('#language').click()
        assert page.locator('h1').inner_text()=='指标、图表与导出'
        assert not errors,errors
        page.close()
if __name__=='__main__':
    out=os.environ.get('NONLIFE_SCREENSHOTS')
    shots=Path(out) if out else None
    if shots:shots.mkdir(parents=True,exist_ok=True)
    with serve(ROOT) as origin,sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
        check(browser,origin,shots);browser.close()
    print('Python course browser navigation, download, reveal, copy, chart and language passed.')
