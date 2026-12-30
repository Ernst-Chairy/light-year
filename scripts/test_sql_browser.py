"""Exercise SQL course navigation, original downloads, revealed results and mobile layout."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import serve, ROOT
def check(browser,origin,out):
    for width in (320,390,820,1440):
        page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        def audit(name):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,name)
            assert page.locator('h1').count()==1
            if out and width in (390,1440):page.screenshot(path=str(out/f'sql-{name}-{width}.png'),animations='disabled')
        page.goto(origin+'/learn/zh/')
        assert page.locator('.available-courses .course-card').count()==8
        assert page.locator('#open-sql').get_attribute('href')=='/learn/sql/'
        page.locator('#open-sql').click()
        assert page.url.endswith('/learn/sql/')
        assert page.locator('.sql-schema>div').count()==6
        audit('overview')
        for name in ('rollout.sql','run_sql.py'):
            with page.expect_download() as download:page.locator(f'a[download][href$="{name}"]').click()
            assert download.value.path().read_bytes()==(ROOT/'learn/sql/files'/name).read_bytes(),name
        page.locator('.route-card a[href$="basics/"]').click()
        assert page.locator('h1').inner_text()=='基础查询'
        audit('basics')
        assert page.locator('.query-sheet').count()==5
        assert not page.locator('#read details pre').is_visible()
        page.locator('#read summary').click()
        assert page.locator('#read tbody tr').count()==5
        page.locator('#read .copy-sql').click()
        page.wait_for_function("!!document.querySelector('#read .copy-feedback').dataset.state")
        assert page.locator('#read .copy-feedback').get_attribute('data-state') in ('copied','manual')
        page.locator('#self-overdue summary').click()
        assert '0 行' in page.locator('#self-overdue .result-count').inner_text()
        page.locator('#language').click()
        assert page.locator('h1').inner_text()=='Query foundations'
        assert '0 row(s)' in page.locator('#self-overdue .result-count').inner_text()
        page.locator('.excel-pager a[href$="joins/"]').click()
        assert page.locator('h1').inner_text()=='Aggregation and joins'
        assert page.locator('.query-sheet').count()==5
        page.locator('#fanout summary').click()
        assert page.locator('#fanout tbody tr').inner_text().split()==['7','59000']
        if width<=390:
            assert page.locator('#fanout .sql-scroll-hint').is_visible()
            assert page.locator('#fanout pre').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            assert page.locator('#fanout .copy-sql').evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(21, 40, 62)'

        page.locator('#left summary').click()
        assert page.locator('#left tbody tr').count()==5
        assert page.locator('#left tbody tr').last.inner_text().split()==['E','0','0']
        audit('joins-en')
        if out and width in (390,1440):page.locator('#fanout').screenshot(path=str(out/f'sql-fanout-{width}.png'))
        page.locator('.excel-pager a[href$="analysis/"]').click()
        assert page.locator('h1').inner_text()=='CTEs, windows and reporting'
        assert page.locator('.query-sheet').count()==6
        page.locator('#reconcile summary').click()
        assert page.locator('#reconcile tbody tr').inner_text().split()==['48000','31000','17000','48000','7000']
        page.locator('#rank summary').click()
        assert page.locator('#rank tbody tr').last.inner_text().split()==['E','0','4','5']
        page.locator('#running summary').click()
        assert page.locator('#running tbody tr').last.inner_text().split()==['5','2000','31000']
        with page.expect_download() as download:page.locator('a[download][href$="answers.sql"]').click()
        assert download.value.path().read_bytes()==(ROOT/'learn/sql/files/answers.sql').read_bytes()
        page.locator('#language').click()
        assert page.locator('h1').inner_text()=='CTE、窗口与经营报告'
        assert page.locator('#reconcile tbody tr').inner_text().split()==['48000','31000','17000','48000','7000']
        page.locator('#self-brief summary').click()
        assert page.locator('#self-brief tbody tr').inner_text().split()==['9','12','2','8000','at','risk']
        audit('analysis-zh')
        if out and width in (390,1440):page.locator('#reconcile').screenshot(path=str(out/f'sql-reconciliation-{width}.png'))
        assert not errors,errors
        page.close()
if __name__=='__main__':
    out=Path(os.environ['NONLIFE_SCREENSHOTS']) if os.environ.get('NONLIFE_SCREENSHOTS') else None
    if out:out.mkdir(parents=True,exist_ok=True)
    with serve(ROOT) as origin,sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
        check(browser,origin,out);browser.close()
    print('SQL course: 3 downloads, actual links, result table checks, copy feedback, bilingual and four viewports passed.')
