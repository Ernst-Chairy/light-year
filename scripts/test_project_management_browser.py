"""Run actual navigation, original practice downloads, scenario and language checks."""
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
            if out and width in (390,1440):page.screenshot(path=str(out/f'pm-{name}-{width}.png'),animations='disabled')
        page.goto(origin+'/learn/zh/')
        assert page.locator('#open-pm').get_attribute('href')=='/learn/project-management/'
        assert page.locator('.available-courses .course-card').count()==8
        page.locator('#open-pm').click()
        assert page.url.endswith('/project-management/')
        audit('overview')
        for name in ('tasks.csv','budget.csv','expenses.csv','risks.csv'):
            with page.expect_download() as download:page.locator(f'a[download][href$="{name}"]').click()
            assert download.value.path().read_bytes()==(ROOT/'pm-src'/name).read_bytes(),name
        page.locator('.route-card a[href$="planning/"]').click()
        assert page.url.endswith('/planning/')
        audit('planning')
        assert page.locator('.wbs-branch').count()==3
        assert page.locator('.gantt-cell.critical').count()==9
        assert page.locator('.gantt-cell.scheduled').count()==3
        assert page.locator('[data-interval="B"]').inner_text()=='2–6'
        if width<=390:
            chart=page.locator('.gantt-wrap')
            assert page.locator('.gantt-scroll-hint').is_visible()
            assert chart.evaluate('e=>e.scrollWidth>e.clientWidth')
            chart.focus()
            chart.evaluate('e=>e.scrollLeft=e.scrollWidth')
            assert chart.evaluate('e=>e.scrollLeft+e.clientWidth>=e.scrollWidth-1')
            assert page.evaluate('window.scrollX===0')
            chart.evaluate('e=>e.scrollLeft=0')

        if out and width==1440:page.locator('.gantt-wrap').screenshot(path=str(out/'pm-baseline-gantt.png'))
        assert not page.locator('details').first.locator('p').is_visible()
        page.locator('details summary').first.click()
        assert '两条路径' in page.locator('details[open] p').inner_text()
        page.locator('#language').click()
        assert page.locator('html').get_attribute('lang')=='en'
        assert 'both paths are critical' in page.locator('details[open] p').inner_text()
        page.locator('.excel-pager a[href$="control/"]').click()
        assert page.locator('h1').inner_text()=='Budget, risk and decisions'
        selector=page.locator('#pm-scenario')
        keys=('finish','late','direct','headroom','loss','total')
        expected={'baseline':(['9','0','48,000','7,000','0','48,000'],'2–6',9,3),
                  'hold':(['12','2','48,000','7,000','8,000','56,000'],'2–9',12,3),
                  'vendor':(['10','0','54,000','1,000','0','54,000'],'2–7',10,3),
                  'training':(['12','2','50,000','5,000','8,000','58,000'],'2–9',12,1)}
        for k,(vals,interval,crit,other) in expected.items():
            selector.select_option(k)
            assert [page.locator('#metric-'+x).inner_text() for x in keys]==vals,k
            assert page.locator('[data-interval="B"]').inner_text()==interval
            assert page.locator('.gantt-cell.critical').count()==crit
            assert page.locator('.gantt-cell.scheduled').count()==other
            audit('control-en-'+k) if k=='vendor' else None
        selector.select_option('vendor')
        page.locator('#language').click()
        assert page.locator('#metric-total').inner_text()=='54,000'
        assert page.locator('h1').inner_text()=='预算、风险与决策'
        assert selector.input_value()=='vendor'
        page.locator('details').nth(1).locator('summary').click()
        assert '62,000' in page.locator('details[open] p').inner_text()
        audit('control-zh')
        if out and width in (390,1440):
            page.locator('.scenario-metrics').scroll_into_view_if_needed()
            page.locator('.scenario-metrics').screenshot(path=str(out/f'pm-control-metrics-{width}.png'))
            page.locator('.gantt-wrap').scroll_into_view_if_needed()
            page.locator('.gantt-wrap').screenshot(path=str(out/f'pm-control-gantt-{width}.png'))
        assert not errors,errors
        page.close()
if __name__=='__main__':
    out=Path(os.environ['NONLIFE_SCREENSHOTS']) if os.environ.get('NONLIFE_SCREENSHOTS') else None
    if out:out.mkdir(parents=True,exist_ok=True)
    with serve(ROOT) as origin,sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
        check(browser,origin,out);browser.close()
    print('Project delivery: four downloads, WBS, critical path, scenarios, feedback, language and four viewports passed.')
