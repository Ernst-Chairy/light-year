"""Exercise the catalogue entry, downloads, lessons and feedback on desktop and phone."""
import csv, io, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import serve, ROOT
def check(browser,origin,out):
    for width in (320,390,820,1440):
        page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
        def audit(name):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,name)
            assert page.locator('h1').count()==1
            if name=='overview': assert page.locator('.route-card .primary').first.evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(250, 228, 189)'
            assert page.locator('.ly-brand').is_visible()
            if out and width in (390,1440):page.screenshot(path=str(out/f'excel-{name}-{width}.png'),animations='disabled')
        page.goto(origin+'/learn/zh/')
        assert page.locator('#open-excel').get_attribute('href')=='/learn/excel/'
        assert page.locator('.available-courses .course-card').count()==8
        if width>=820:
            cards=page.locator('.available-courses .course-card')
            pos=[c.bounding_box() for c in cards.all()]
            assert abs(pos[0]['y']-pos[1]['y'])<=1 and abs(pos[2]['y']-pos[3]['y'])<=1
        page.locator('#open-excel').click()
        assert page.url.endswith('/learn/excel/')
        audit('overview')
        page.locator('#study-resources a').click()
        assert page.url.endswith('/learn/excel/resources/')
        assert page.locator('h1').inner_text()=='Excel 学习资料与练习顺序'
        assert page.locator('.study-room').count()==6
        assert page.locator('a[href="https://www.bilibili.com/video/BV1JK4y197A9/"]').count()==1
        assert page.locator('a[href="https://www.excel-easy.com/data-analysis/pivot-tables.html"]').count()==1
        assert page.locator('a[href="https://www.excel-easy.com/examples/xlookup.html"]').count()==1
        assert page.locator('#optional a[href*="support.microsoft.com"]').count()==2
        assert page.locator('#first a[download][href$="orders.csv"]').count()==1
        page.locator('#join details summary').click()
        assert 'O-011' in page.locator('#join details[open] p').inner_text()
        audit('resources')
        page.locator('#language').click()
        assert page.locator('h1').inner_text()=='Excel: what to study and practise'
        assert page.locator('html').get_attribute('lang')=='en'
        assert '13 source rows' in page.locator('#join details[open] p').inner_text()
        audit('resources-en')
        page.locator('#language').click()
        page.locator('header nav a[href="/learn/excel/"]').click()
        assert page.url.endswith('/learn/excel/')
        with page.expect_download() as download:
            page.locator('a[download][href$="orders.csv"]').click()
        data=download.value.path().read_text(encoding='utf-8')
        rows=list(csv.DictReader(io.StringIO(data)))
        assert len(rows)==13 and len({r['order_id'] for r in rows})==12
        with page.expect_download() as download:
            page.locator('a[download][href$="products.csv"]').click()
        assert len(list(csv.DictReader(io.StringIO(download.value.path().read_text()))))==2
        with page.expect_download() as download:
            page.locator('a[download][href$="commercial-excel-practice.xlsx"]').click()
        assert download.value.path().read_bytes()==(ROOT/'learn/excel/files/commercial-excel-practice.xlsx').read_bytes()
        ref=page.locator('a[download][href$="commercial-excel-reference.xlsx"]')
        assert not ref.is_visible()
        page.locator('details').filter(has=ref).locator('summary').click()
        with page.expect_download() as download:
            ref.click()
        assert download.value.path().read_bytes()==(ROOT/'learn/excel/files/commercial-excel-reference.xlsx').read_bytes()
        page.locator('.route-card a[href$="cleaning/"]').click()
        assert page.url.endswith('/cleaning/')
        audit('cleaning')
        assert page.locator('details').count()==3 and not page.locator('details').first.locator('p').is_visible()
        page.locator('details summary').first.click()
        assert 'O-007' in page.locator('details[open] p').inner_text()
        page.locator('#language').click()
        assert page.locator('html').get_attribute('lang')=='en'
        assert page.locator('h1').inner_text()=='Clean and join the ledger'
        assert 'One exact duplicate' in page.locator('details[open] p').inner_text()
        page.locator('.excel-pager a[href$="analysis/"]').click()
        assert page.url.endswith('/analysis/')
        assert page.locator('html').get_attribute('lang')=='en'
        assert page.locator('h1').inner_text()=='From ledger to decisions'
        audit('analysis-en')
        page.locator('details').nth(0).locator('summary').click()
        assert '3,480' in page.locator('details[open] table').inner_text()
        assert '4,580' in page.locator('details[open] table').inner_text()
        page.locator('details').nth(2).locator('summary').click()
        assert '31.61%' in page.locator('details').nth(2).inner_text()
        assert page.locator('.bar-fill').count()==2
        assert all(x <= 28 for x in page.locator('.bar-row strong').evaluate_all('els => els.map(e => e.getBoundingClientRect().height)'))
        assert page.locator('.bar-fill').first.bounding_box()['width']>page.locator('.bar-fill').last.bounding_box()['width']
        audit('results')
        page.locator('#language').click()
        assert page.locator('html').get_attribute('lang')=='zh-CN'
        page.reload()
        assert page.locator('h1').inner_text()=='经营报表与判断'
        assert not errors,errors
        page.close()
if __name__=='__main__':
    out=Path(os.environ['NONLIFE_SCREENSHOTS']) if os.environ.get('NONLIFE_SCREENSHOTS') else None
    if out:out.mkdir(parents=True,exist_ok=True)
    with serve(ROOT) as origin,sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
        check(browser,origin,out);browser.close()
    print('Excel: actual navigation, CSV downloads, independent answer reveals, language, chart and four viewports passed.')
