"""Verify the actual entry path, every filter, archive and responsive pages."""
import json,os,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import serve, ROOT
from test_python_browser import width_audit
def run(browser,origin,out):
    archive=ROOT/'learn/power-bi/files/powerbi-practice.zip'
    with zipfile.ZipFile(archive) as z:
        expected=json.loads(z.read('expected.json'))
    for width in (320,390,820,1440):
        page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        def verify(name):
            width_audit(page,width,name+'/initial')
            page.evaluate('document.fonts.ready')
            width_audit(page,width,name+'/settled')
            if out and width in (390,1440):page.screenshot(path=str(out/f'powerbi-{name}-{width}.png'),animations='disabled')
        page.goto(origin+'/learn/zh/')
        page.locator('#open-powerbi').click()
        assert page.url.endswith('/power-bi/')
        verify('home')
        with page.expect_download() as download:page.locator('a[download]').click()
        assert download.value.path().read_bytes()==archive.read_bytes()
        page.locator('.sql-lessons a[href$="model/"]').click();verify('model')
        assert page.locator('.bi-model').is_visible()
        page.locator('details summary').click();assert page.locator('details strong').all_inner_texts()==['5','7','59000']
        page.locator('.excel-pager a[href$="measures/"]').click();verify('measures')
        assert page.locator('pre.formula').count()==8
        page.locator('.excel-pager a[href$="dashboard/"]').click()
        for state,values in expected.items():
            page.locator('#status').select_option(state)
            for key in ('budget','actual','forecast','delayed','done'):
                assert page.locator('#'+key).inner_text()==f"{values[key]:,}",(state,key,values)
            assert page.locator('#ratio').inner_text()==f"{100*values['spend_ratio']:.1f}%"
            assert page.locator('#evidence tr').count()==values['tasks']
            assert page.locator('#evidence .delayed-row').count()==values['delayed']
            assert page.locator('#bars .bi-task').count()==values['tasks']
        verify('pending')
        page.locator('#language').click()
        assert page.locator('h1').inner_text()=='Risk dashboard'
        assert page.locator('#status').input_value()=='pending'
        assert page.locator('#status option:checked').inner_text()=='Pending'
        assert page.locator('#forecast').inner_text()=='11,000'
        verify('pending-en')
        page.locator('#status').select_option('all');verify('all-en')
        page.locator('#language').click()
        assert page.locator('#delayed').inner_text()=='3'
        page.locator('.excel-pager a[href$="quarterly/"]').click();verify("real-financials")
        assert page.locator("#bi-quarter-select option").count()==19
        assert page.locator("#bi-q-yoy").inner_text()=="42.26%"
        with page.expect_download() as download:page.locator('a[download]').click()
        assert download.value.suggested_filename=="powerbi-quarterly.zip"
        assert download.value.path().read_bytes()==(ROOT/'learn/power-bi/files/powerbi-quarterly.zip').read_bytes()
        page.locator("#bi-quarter-select").select_option("2022Q1")
        assert page.locator("#bi-q-yoy").inner_text()=="—"
        page.locator("#language").click()
        assert page.locator("#bi-quarter-select").input_value()=="2022Q1"
        assert page.locator("#bi-q-prior").inner_text()=="—"
        verify("real-financials-en")
        assert not errors,errors
        page.close()
if __name__=='__main__':
    out=Path(os.environ['NONLIFE_SCREENSHOTS']) if os.environ.get('NONLIFE_SCREENSHOTS') else None
    if out:out.mkdir(parents=True,exist_ok=True)
    with serve(ROOT) as origin, sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
        run(browser,origin,out)
        browser.close()
    print('Power BI browser: four viewports, all four filters, bilingual navigation and archive passed.')
