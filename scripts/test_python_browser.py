"""Browser regression for independent Python lesson pages and archive."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import serve, ROOT
def width_audit(page, width, name):
    # Keep the original 1px document-wide limit. Report which visible box
    # exceeds the viewport, rather than silently hiding overflow.
    result=page.evaluate("""() => ({
       viewport:innerWidth, scroll:document.documentElement.scrollWidth,
       lang:document.documentElement.lang, fonts:document.fonts.status,
       code:[...document.querySelectorAll('pre.formula,pre.formula code,.table-wrap')].slice(0,10).map(el=>{
         const r=el.getBoundingClientRect(), c=getComputedStyle(el);
         return {tag:el.tagName,width:Math.round(r.width),right:Math.round(r.right),
           scroll:el.scrollWidth,whiteSpace:c.whiteSpace,overflowX:c.overflowX,overflowWrap:c.overflowWrap};
       }),
       offenders:[...document.querySelectorAll('body *')].filter(el=>{
         const r=el.getBoundingClientRect();
         if(!r.width || !r.height || r.right<=innerWidth+1) return false;
         return !el.closest('.table-wrap, .formula');
       }).slice(0,12).map(el=>({
         tag:el.tagName, cls:String(el.className).slice(0,100),
         text:(el.innerText||'').slice(0,55),
         right:Math.round(el.getBoundingClientRect().right),
         width:Math.round(el.getBoundingClientRect().width)
       }))
    })""")
    assert result['scroll']<=result['viewport']+1,(width,name,result)

def check_narrow_overview(browser, origin):
    # Test both a fresh and a blocked display-font path; text must fit in both
    # languages even when users have a font-loading failure. Main checks still
    # exercise the click path and the original width assertion.
    for width in (320, 360, 390):
        for fallback in (False, True):
            page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':900},reduced_motion='reduce')
            if fallback:
                page.route('**/home/type/cormorant.woff', lambda route: route.abort())
            page.goto(origin+'/learn/python/',wait_until='domcontentloaded')
            width_audit(page,width,f'overview/initial fallback={fallback}')
            page.evaluate('document.fonts.ready')
            width_audit(page,width,f'overview/ready fallback={fallback}')
            for lang,title in [('en','Python for business analysis'),('zh-CN','Python 经营分析实战')]:
                page.locator('#language').click()
                assert page.locator('h1').inner_text()==title
                width_audit(page,width,f'overview/{lang}/initial fallback={fallback}')
                page.evaluate('document.fonts.ready')
                width_audit(page,width,f'overview/{lang}/ready fallback={fallback}')
                for link in page.locator('.download-pair>a').all():
                    box=link.bounding_box()
                    assert box and box['x']>=-1 and box['x']+box['width']<=width+1,(width,lang,box)
                assert page.locator('.download-pair>a[download]').is_visible()
            page.close()

def check_critical_code_fallback(browser, origin):
    # A cold or failed stylesheet load must not turn an unwrapped shell command
    # into document-wide horizontal overflow. Test the inline layout rule
    # without relying on the external course styles or any font.
    for width in (320,390):
        page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':900},reduced_motion='reduce')
        page.route('**/*.css',lambda route:route.abort())
        page.goto(origin+'/learn/python/',wait_until='domcontentloaded')
        for lang in ('zh-CN','en'):
            assert page.locator('html').get_attribute('lang')==lang
            width_audit(page,width,'critical-code/no-external-css/'+lang)
            pre=page.locator('pre.formula').first
            assert pre.evaluate("e=>getComputedStyle(e).whiteSpace")== 'pre-wrap'
            assert pre.evaluate("e=>getComputedStyle(e).overflowX")== 'auto'
            assert pre.evaluate("e=>e.getBoundingClientRect().right") <= width+1
            assert 'python.exe -m pip install -r requirements.txt' in pre.inner_text()
            page.locator('#language').click()
        page.close()

def check(browser,origin,out):
    for width in (320,390,820,1440):
        page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        def audit(name):
            width_audit(page,width,name+'/initial')
            page.evaluate('document.fonts.ready')
            width_audit(page,width,name+'/ready')
            assert page.locator('h1').count()==1
            if out and width in (390,1440):page.screenshot(path=str(out/f'python-{name}-{width}.png'),animations='disabled')
        page.goto(origin+'/learn/zh/')
        assert page.locator('.available-courses .course-card').count()==8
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
        page.locator('.excel-pager a[href$="market/"]').click()
        assert page.locator('h1').inner_text()=='真实市场证据：五国数据对账'
        for name in ('coverage','pivot','ports','reconcile'):page.locator('#market-'+name+' summary').click()
        assert page.locator('#market-coverage tbody tr').count()==9
        assert page.locator('#market-pivot strong').all_inner_texts()==['80','75','5']
        assert page.locator('#market-ports tbody tr').count()==5
        assert page.locator('#market-reconcile strong').all_inner_texts()==['9','80','5']
        audit('market')
        with page.expect_download() as download:page.locator('a[download][href$="python-market-evidence.zip"]').click()
        assert download.value.path().read_bytes()==(ROOT/'learn/python/files/python-market-evidence.zip').read_bytes()
        page.locator('#language').click()
        assert page.locator('h1').inner_text()=='Real market evidence: five-country data audit'
        audit('market-en')
        assert not errors,errors
        page.close()
if __name__=='__main__':
    out=os.environ.get('NONLIFE_SCREENSHOTS')
    shots=Path(out) if out else None
    if shots:shots.mkdir(parents=True,exist_ok=True)
    with serve(ROOT) as origin,sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
        check(browser,origin,shots);check_narrow_overview(browser,origin);check_critical_code_fallback(browser,origin);browser.close()
    print('Python course browser navigation, download, reveal, copy, chart and language and narrow overview with loaded/blocked fonts passed.')
