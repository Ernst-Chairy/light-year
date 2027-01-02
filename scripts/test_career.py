"""Public Career resources. Test the entrance first, then both languages and actual downloads."""
import csv, io, os, sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import serve, ROOT

PATHS=('project','management','bi','finance','market-development')
CASES=('rollout','margin')
FILES=('channel-ledger.csv','rollout-tasks.csv','reconcile.sql','decision-note.md','analysis-brief.md','evidence-brief.md','market-discovery-brief.md')

def figures():
    f=ROOT/'career/files'
    with (f/'channel-ledger.csv').open() as source:
        rows=list(csv.DictReader(source))
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE channel_ledger(month TEXT,channel TEXT,units INT,unit_price_cny INT,unit_procurement_cny INT,total_freight_cny INT)')
    db.executemany('INSERT INTO channel_ledger VALUES(?,?,?,?,?,?)',[tuple(r.values()) for r in rows])
    queries=[s.strip() for s in '\n'.join(l for l in (f/'reconcile.sql').read_text().splitlines() if not l.startswith('--')).split(';') if s.strip()]
    assert [db.execute(q).fetchall() for q in queries]==[[],[(0,)],[('M1',18000,5500,30.56),('M2',21000,5100,24.29)]]
    db.execute('INSERT INTO channel_ledger SELECT * FROM channel_ledger LIMIT 1')
    assert db.execute(queries[0]).fetchall()==[('M1','A',2)]
    with (f/'rollout-tasks.csv').open() as source:
        tasks=list(csv.DictReader(source))
    for vendor,train,exp in [(3,0,12),(1,0,10),(3,-2,12)]:
        ends={}
        for r in tasks:
            key=r['task']; ends[key]=max([ends[k] for k in r['predecessors'].split('|') if k] or [0])+int(r['baseline_workdays'])+({'B':vendor,'C':train}.get(key,0))
        assert ends['E']==exp

def check(browser,base,live=False,out=None):
    for width in (390,820,1440):
        page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda err: errors.append(str(err)))
        def capture(label):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(label,width)
            if out:page.screenshot(path=str(out/f'career-{label}-{width}.png'),animations='disabled')
        page.goto(base.rstrip('/')+'/zh/');page.locator('#paths-heading').wait_for();capture('home')
        page.locator('.hero a[href*="/jobs/"]').click()
        assert page.url.rstrip('/').endswith('/jobs')
        page.locator('#job-list .job-card').first.wait_for()
        page.locator('#job-state').select_option('all')
        cards=page.locator('.job-card')
        assert cards.count()>0
        assert page.locator('.job-card:visible').count()==cards.count()
        capture('jobs')
        page.locator('#job-search').fill('小米')
        assert page.locator('.job-card:visible').count()==cards.evaluate_all("els=>els.filter(e=>e.dataset.search.includes('小米')).length")
        assert all('xiaomi' in s.lower() for s in page.locator('.job-card:visible').evaluate_all("(els)=>els.map(e=>e.id)"))
        page.locator('#job-search').fill('不可能匹配的线索123')
        assert page.locator('#job-empty').is_visible()
        page.locator('#reset-jobs').click()
        page.locator('#job-cat').select_option('overseas')
        page.locator('#job-state').select_option('all')
        assert page.locator('.job-card:visible').count()==cards.evaluate_all("els=>els.filter(e=>e.dataset.cat==='overseas').length")
        page.locator('#job-state').select_option('verify')
        assert page.locator('.job-card:visible').count()==cards.evaluate_all("els=>els.filter(e=>e.dataset.cat==='overseas' && e.dataset.effective==='verify').length")
        assert all(s=='verify' for s in page.locator('.job-card:visible').evaluate_all("els=>els.map(e=>e.dataset.effective)"))
        page.locator('#reset-jobs').click()
        page.locator('#language').click();assert page.locator('html').get_attribute('lang')=='en'
        assert 'Graduate job radar' in page.locator('h1').inner_text()
        assert 'leads' in page.locator('#job-count').inner_text()
        capture('jobs-en')
        page.locator('.radar-meta a').click()
        assert page.url.rstrip('/').endswith('/jobs/briefings')
        dated_links=page.locator('.resource-pair a')
        assert dated_links.count()>=2
        latest=dated_links.first.get_attribute('href')
        assert latest>=dated_links.last.get_attribute('href')
        page.locator('.resource-pair a').first.click()
        assert '/jobs/briefings/' in page.url
        assert page.locator('h1').inner_text().isascii()
        assert page.locator('.lesson').count()>=3
        capture('briefing')
        if latest.endswith('/2026-12-30/'):
            assert '50 public graduate leads' in page.locator('.intro .lead').inner_text()
            assert page.locator('a[href*="early-careers-programmes/explore-programme"]').count()==1
            assert page.locator('a[href*="graduates/university-graduate-opportunities"]').count()==1
            page.locator('#language').click()
            assert '50条' in page.locator('.intro .lead').inner_text()
            assert '原题' in page.locator('.lesson').nth(3).inner_text()
            capture('briefing-zh')
            page.locator('#language').click()
        page.locator('.crumb a').last.click()
        page.locator('.resource-pair a[href*="/2026-12-29/"]').click()
        assert 'First edition' in page.locator('h1').inner_text()
        page.goto(base);assert page.locator('html').get_attribute('lang')=='en'
        page.locator('#paths a[href="/career/paths/"]').click()
        assert page.url.rstrip('/').endswith('/paths')
        for key in PATHS:
            page.locator('#path-'+key+' .source').click()
            assert page.url.rstrip('/').endswith('/paths/'+key)
            assert page.locator('html').get_attribute('lang')=='en'
            assert page.locator('main .lesson').count()>=3
            assert page.locator('h1').inner_text().isascii()
            capture(key)
            page.locator('.reader .crumb a').first.click()
        page.goto(base.rstrip('/')+'/cases/')
        for key in CASES:
            page.locator(f'#cases a[href*="/{key}/"]').click()
            assert page.url.rstrip('/').endswith('/cases/'+key)
            capture(key)
            if key=='margin' and width==390:
                for phone in (320,390):
                    page.set_viewport_size({'width':phone,'height':844})
                    region=page.get_by_role('region',name='Channel trading ledger')
                    region.scroll_into_view_if_needed()
                    assert page.locator('.scroll-hint').is_visible()
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    assert region.evaluate('el=>el.scrollWidth>el.clientWidth')
                    # A single-line header has one fragment, even when it contains a space.
                    assert region.locator('th').evaluate_all(
                        "ths=>ths.every(th=>{const r=document.createRange();r.selectNodeContents(th);return r.getClientRects().length===1})")
                    region.focus()
                    region.evaluate("el=>el.scrollLeft=0")  # the previous size may have ended at the right edge
                    if out:region.screenshot(path=str(out/f'career-table-start-{phone}.png'))
                    for _ in range(25):
                        if region.evaluate('el=>el.scrollLeft+el.clientWidth>=el.scrollWidth-1'):break
                        page.keyboard.press('ArrowRight')
                        page.wait_for_timeout(80)
                    assert region.evaluate('el=>el.scrollLeft+el.clientWidth>=el.scrollWidth-1')
                    assert region.locator('th').last.inner_text()=='Freight'
                    assert page.evaluate('window.scrollX===0')
                    if out:region.screenshot(path=str(out/f'career-table-end-{phone}.png'))
                page.set_viewport_size({'width':width,'height':900})
            if key=='rollout':
                s=page.locator('#recovery');result=page.locator('#rollout-result')
                for val,finish,cost in [('vendor',10,'54,000'),('training',12,'58,000'),('hold',12,'56,000')]:
                    s.select_option(val);v=result.inner_text();assert f'day {finish}.' in v and cost in v,v
                s.select_option('vendor')
            else:
                s=page.locator('#price');result=page.locator('#margin-result')
                for val,expected in [('98','5,460'),('100','5,700'),('95','5,100')]:
                    s.select_option(val);assert expected in result.inner_text()
                s.select_option('98')
            page.locator('#language').click();assert page.locator('html').get_attribute('lang')=='zh-CN'
            assert any('\u4e00'<=c<='\u9fff' for c in result.inner_text());assert s.input_value() in ('vendor','98')
            page.locator('button[type=reset]').click()
            assert s.input_value() in ('hold','95')
            page.locator('#language').click()
            with page.expect_download() as file:page.locator('a[download]').first.click()
            name=file.value.suggested_filename
            assert file.value.path().read_bytes()==(ROOT/'career/files'/name).read_bytes()
            page.locator('.reader .crumb a').first.click()
        page.locator('main a[href="/career/evidence/"]').click();page.locator('#track').select_option('bi');page.locator('.check input').first.check()
        assert page.locator('#count').inner_text()=='1 / 4'
        page.reload();assert page.locator('#count').inner_text()=='0 / 4'
        assert not errors,errors
        assert page.evaluate('Object.keys(localStorage)')==['light-year.language']
        page.close()

if __name__=='__main__':
    figures()
    out=Path(os.environ['CAREER_SHOTS']) if os.environ.get('CAREER_SHOTS') else None
    if out:out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('DESIGN_CHROME') or None)
        if os.environ.get('CAREER_LIVE'):check(browser,'https://career.light-year.space/',True,out)
        else:
            with serve(ROOT) as server:check(browser,server+'/career/',False,out)
        browser.close()
    print('Career: four public paths, two interactive case files, download bytes, 3 viewports, bilingual controls, checklist reset, SQL and schedule arithmetic passed.')
