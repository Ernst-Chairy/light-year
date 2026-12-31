"""Browser review of the five native exhibit entrances, preserving routes and controls."""
import mimetypes
import os
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path('/tmp/portal-views')
ROUTES = {'journal':'blog','learn':'learn','career':'career','universe':'universe','epoch':'epoch'}

def serve(route):
    url = urlparse(route.request.url)
    host = url.hostname.split('.')[0]
    if url.hostname != f'{host}.light-year.space' or host not in ROUTES:
        return route.abort()
    path = url.path
    if path in ('/','/zh/'):
        path = f'/{ROUTES[host]}{path}'
    elif host=='learn' and path.split('/')[1] in ('non-life','japanese','english','excel','project-management','sql','python','power-bi','career-roadmap','market-entry'):
        path = '/learn'+path
    elif host=='career' and path.split('/')[1] in ('jobs','paths','cases','evidence'):
        path='/career'+path
    if path.endswith('/'):
        path += 'index.html'
    file = (ROOT / path.lstrip('/')).resolve()
    if not file.is_relative_to(ROOT) or not file.is_file():
        return route.fulfill(status=404, body='Not found')
    return route.fulfill(path=file, content_type=mimetypes.guess_type(file.name)[0])

with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome')
    OUT.mkdir(parents=True,exist_ok=True)
    scope=os.getenv('MUSEUM_SCOPE')
    for host in ((scope,) if scope in ('universe','epoch','learn','career') else ROUTES):
        for lang in ('en','zh'):
            page = browser.new_page(locale='zh-CN',reduced_motion='reduce')
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.route('**/*',serve)
            url = f'https://{host}.light-year.space/' + ('zh/' if lang=='zh' else '')
            response = page.goto(url)
            assert response.ok,(host,lang,response.status)
            assert page.locator('html').get_attribute('lang').startswith(lang)
            page.evaluate('document.fonts.ready')
            page.evaluate('Promise.all([...document.images].map(i=>{i.loading="eager";return i.decode()}))')
            if host=='universe':
                assert page.locator('#solar-observatory-style').text_content().strip()==(ROOT/'universe/observatory-home.css').read_text().strip()
                assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
                assert page.locator('.atlas-cover img').evaluate("i=>i.naturalWidth===1774 && i.naturalHeight===887 && getComputedStyle(i).animationName==='none' && i.src.includes('/home/art/solar-atlas-cover.webp')")
                chapter_paths=['scale','planets','worlds','spaceflight','settlement','light-time']
                assert page.locator('.atlas-tile').evaluate_all("links=>links.map(a=>a.getAttribute('href'))")==[f'/universe/{s}/' for s in chapter_paths]
                assert page.locator('.atlas-tile .tile-number:visible').count()==6
                assert page.locator('.atlas-gateway .hero-links a').evaluate_all("links=>links.map(a=>a.getAttribute('href'))")==['/universe/planets/','/universe/spaceflight/updates/']
                assert page.locator('.stats>div').count()==4
                assert page.locator('.atlas-quiet a[href="/universe/sources/"]').count()==1
                assert page.locator('footer a[href="https://light-year.space/orrery/"]').count()==1
                assert page.locator('.site-nav a').count()==6
            if host=='epoch':
                assert page.locator('#epoch-illuminated-style').text_content().strip()==(ROOT/'epoch/illuminated-home.css').read_text().strip()
                assert page.title()=='Victoria Epoch · Light-year Space'
                assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
                assert page.locator('.epoch-cover-image img').evaluate("i=>i.naturalWidth===1774 && i.naturalHeight===887 && getComputedStyle(i).animationName==='none' && i.src.includes('/home/art/victoria-epoch-cover.webp')")
                era_paths=['revolution','restoration','nations','global-capital','great-war','fragile-peace']
                assert page.locator('.epoch-era-tile').evaluate_all("links=>links.map(a=>a.getAttribute('href'))")==[f'/epoch/chronicle/{s}/' for s in era_paths]
                assert page.locator('.epoch-era-tile>.eyebrow').all_text_contents()==['1789–1815','1815–1848','1848–1871','1871–1914','1914–1919','1919–1939']
                assert page.locator('.epoch-hero-actions a').evaluate_all("links=>links.map(a=>a.getAttribute('href'))")==['/epoch/chronicle/','/epoch/dossiers/']
                assert page.locator('.epoch-home-summary .stats strong').all_text_contents()==['6','66','11']
                assert page.locator('.mast nav a').count()==5
            if host=='learn':
                assert page.locator('#learn-library-style').text_content().strip()==(ROOT/'learn/lamplit-library.css').read_text().strip()
                assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
                assert page.locator('.study-cover img').evaluate("i=>i.naturalWidth===718 && i.naturalHeight===356 && getComputedStyle(i).animationName==='none' && i.src.includes('/home/art/study.webp')")
                course_paths=['non-life','japanese','english','excel','project-management','sql','python','power-bi']
                assert page.locator('.available-courses .course-link').evaluate_all("links=>links.map(a=>a.href)")==[f'https://learn.light-year.space/{s}/' for s in course_paths]
                assert page.locator('.available-courses .course-card').count()==8
                assert page.locator('#courses .count-label strong').inner_text()=='08'
                assert page.locator('.planned-grid .planned').count()==3
                assert page.locator('.career-route-banner').count()==2
                assert page.locator('.steps article').count()==4
                assert page.locator('.rhythm li').count()==4
            if host=='career':
                assert page.locator('#career-compass-style').text_content().strip()==(ROOT/'career/compass-home.css').read_text().strip()
                assert page.evaluate("getComputedStyle(document.body,'::before').position")=='fixed'
                assert page.locator('.compass').get_attribute('viewBox')=='0 0 360 360'
                assert page.locator('.compass').evaluate("e=>getComputedStyle(e).animationName==='none'")
                path_routes=['project','management','bi','finance']
                assert page.locator('.path .source').evaluate_all("links=>links.map(a=>a.getAttribute('href'))")==[f'/career/paths/{s}/' for s in path_routes]
                assert page.locator('.resource-pair .step-link').count()==2
                assert page.locator('.header nav a').count()==5
            widths=(320,360,390,430,768,820,1024,1440,1920) if host in ('universe','epoch','learn','career') else (320,390,820,1440)
            for width in widths:
                page.set_viewport_size({'width':width,'height':844 if host in ('universe','epoch','learn','career') and width<=430 else 900})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(host,lang,width)
                assert page.locator('h1').first.is_visible()
                if host=='career':
                    cta=page.locator('.hero .primary').bounding_box()
                    first=page.locator('.path').first.bounding_box()
                    assert cta['y']+cta['height']<=460,(width,lang,cta)
                    if width in (390,1440):
                        assert first['y']+first['height']<=844,(width,lang,first)
                    if width<=430:
                        assert page.locator('.header nav a').evaluate_all("links=>[...links.reduce((rows,a)=>{const y=Math.round(a.getBoundingClientRect().y);rows.set(y,(rows.get(y)||0)+1);return rows},new Map()).values()]")==[3,2]
                    if width in (390,820,1440):
                        page.evaluate("window.scrollTo(0,0)")
                        page.screenshot(path=OUT/f'career-{width}-{lang}.png',animations='disabled')
                        page.evaluate("window.scrollTo(0,document.querySelector('#paths').offsetTop)")
                        page.screenshot(path=OUT/f'career-pathways-{width}-{lang}.png',animations='disabled')
                        page.locator('#cases').scroll_into_view_if_needed()
                        page.screenshot(path=OUT/f'career-workbench-{width}-{lang}.png',animations='disabled')
                        page.evaluate("window.scrollTo(0,0)")
                if host=='learn':
                    assert page.locator('.study-cover img').evaluate("i=>Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height-718/356)<.025 && getComputedStyle(i).objectFit==='contain'")
                    assert page.locator('.study-cover figcaption').is_visible()
                    if width<=430:
                        assert page.locator('.available-courses .course-visual .visual-mark').evaluate_all("""marks=>marks.every(m=>{
                            const r=document.createRange();r.selectNodeContents(m);
                            const glyphs=[...r.getClientRects()],g=m.parentElement.getBoundingClientRect();
                            return glyphs.length===1 && glyphs[0].left>=g.left-1 && glyphs[0].right<=g.right+1;
                        })"""),(width,lang,'course visual mark wraps or overflows')
                        if lang=='zh':
                            assert page.locator('.available-courses .course-visual .status').evaluate_all("""marks=>marks.every(m=>{
                                const r=document.createRange();r.selectNodeContents(m);
                                const glyphs=[...r.getClientRects()],g=m.parentElement.getBoundingClientRect();
                                return glyphs.length===1 && glyphs[0].left>=g.left-1 && glyphs[0].right<=g.right+1;
                            })"""),(width,lang,'course status wraps or overflows')
                    first=page.locator('.available-courses .course-card').first.bounding_box()
                    if width==390:
                        assert first['y']+first['height']<=844,(width,lang,first,page.evaluate("['.header','.hero','.hero-copy','.study-cover','#courses .section-head'].map(s=>[s,document.querySelector(s).getBoundingClientRect().height])"))
                    if width==1440:
                        assert first['y']+first['height']<=900,(width,lang,first)
                    if width in (390,820,1440):
                        page.evaluate("window.scrollTo(0,0)")
                        page.screenshot(path=OUT/f'learn-{width}-{lang}.png',animations='disabled')
                        page.evaluate("window.scrollTo(0,document.querySelector('#courses').offsetTop)")
                        page.screenshot(path=OUT/f'learn-catalogue-{width}-{lang}.png',animations='disabled')
                        if width in (390,1440):
                            page.locator('#open-sql').scroll_into_view_if_needed()
                            page.screenshot(path=OUT/f'learn-business-{width}-{lang}.png',animations='disabled')
                            page.evaluate("window.scrollTo(0,document.querySelector('#roadmap').offsetTop)")
                            page.screenshot(path=OUT/f'learn-roadmap-{width}-{lang}.png',animations='disabled')
                            page.locator('#routine').scroll_into_view_if_needed()
                            page.screenshot(path=OUT/f'learn-rhythm-{width}-{lang}.png',animations='disabled')
                        page.evaluate("window.scrollTo(0,0)")
                if host=='epoch':
                    assert page.locator('.epoch-era-tile>.eyebrow').first.is_visible()
                    assert page.locator('.epoch-era-tile>.eyebrow').count()==6
                    assert page.locator('.epoch-cover-image img').evaluate("i=>Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height-2)<.025 && getComputedStyle(i).objectFit==='contain'")
                    assert page.locator('.epoch-cover-image figcaption').is_visible()
                    assert page.locator('.epoch-directory').evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length===1")
                    first=page.locator('.epoch-era-tile').first.bounding_box()
                    if width==390:
                        assert first['y']+first['height']<=844,(width,lang,first,page.evaluate("['.mast','.epoch-gateway','.cover-identity','.epoch-cover-image','.cover-note','.epoch-hero-actions','#periods h2','#periods .root-lede'].map(s=>[s,document.querySelector(s).getBoundingClientRect().height])"))
                    if width==1440:
                        assert first['y']+first['height']<=900,(width,lang,first)
                    if width in (390,820,1440):
                        page.evaluate("window.scrollTo(0,0)")
                        page.screenshot(path=OUT/f'epoch-{width}-{lang}.png',animations='disabled')
                        page.evaluate("window.scrollTo(0,document.querySelector('#periods').offsetTop)")
                        page.screenshot(path=OUT/f'epoch-register-{width}-{lang}.png',animations='disabled')
                        if width in (390,1440):
                            page.locator('.epoch-home-summary .stats').scroll_into_view_if_needed()
                            page.screenshot(path=OUT/f'epoch-reference-{width}-{lang}.png',animations='disabled')
                        page.evaluate("window.scrollTo(0,0)")
                if host=='universe':
                    assert page.locator('.atlas-cover img').evaluate("i=>Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height-2)<.025 && getComputedStyle(i).objectFit==='contain'")
                    assert page.locator('.atlas-cover figcaption').is_visible()
                    assert page.locator('.atlas-tile').evaluate_all("a=>a.every(e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)')")
                    assert page.locator('.atlas-directory').evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length")==1
                    if width in (390,820,1440):
                        page.evaluate("window.scrollTo(0,0)")
                        page.screenshot(path=OUT/f'solar-{width}-{lang}.png',animations='disabled')
                        page.evaluate("window.scrollTo(0,document.querySelector('#topics').offsetTop)")
                        page.screenshot(path=OUT/f'solar-directory-{width}-{lang}.png',animations='disabled')
                        if width in (390,1440):
                            page.locator('.stats').scroll_into_view_if_needed()
                            page.screenshot(path=OUT/f'solar-reference-{width}-{lang}.png',animations='disabled')
                        page.evaluate("window.scrollTo(0,0)")
                    first=page.locator('.atlas-tile').first.bounding_box()
                    if width in (390,1440):
                        assert first['y']<700,(width,lang,first,page.evaluate("['.site-header','.site-nav','.atlas-gateway','.gateway-copy','.atlas-cover','#topics .section-head'].map(s=>[s,document.querySelector(s).getBoundingClientRect().height])"))
                    if width==390:
                        assert first['y']+first['height']<=844,(width,lang,first)
                    if width<=520 and lang=='en':
                        assert page.locator('.site-nav a').evaluate_all("links=>[...links.reduce((rows,a)=>{const y=Math.round(a.getBoundingClientRect().y);rows.set(y,(rows.get(y)||0)+1);return rows},new Map()).values()]")==[3,3]
                elif host not in ('epoch','learn','career') and width in (390,1440):
                    page.screenshot(path=OUT/f'museum-{host}-{width}-{lang}.png',full_page=True,animations='disabled')
            if host=='journal':
                page.locator('#blog-search').fill('plan')
                assert page.locator('.journal-card:visible').count()>0
                page.locator('#blog-reset').click()
                assert page.locator('#blog-search').input_value()==''
            if host=='universe':
                page.goto(url+'?ref=review')
                page.locator('#language').click()
                other='zh' if lang=='en' else 'en'
                assert page.url=='https://universe.light-year.space/'+('zh/' if other=='zh' else '')+'?ref=review'
                assert page.locator('html').get_attribute('lang').startswith(other)
                page.reload()
                assert page.locator('html').get_attribute('lang').startswith(other)
                page.goto(url)
                page.locator('.atlas-gateway .primary').click()
                assert page.url.endswith('/planets/')
                assert page.locator('#solar-observatory-style').count()==0
                assert page.locator('.world-card:visible').count()==8
                assert page.locator('html').get_attribute('lang').startswith(lang)
                page.locator('.planet-filter[data-filter="rock"]').click()
                assert page.locator('.world-card:visible').count()==4
                page.locator('#planet-search').fill('Mars')
                assert page.locator('#mars').is_visible() and 0<page.locator('.world-card:visible').count()<4
                page.locator('#mars .profile-link').click()
                assert page.url.endswith('/planets/mars/') and page.locator('article#mars').count()==1
                page.goto(url)
                page.locator('.atlas-gateway .outline').click()
                assert page.url.endswith('/spaceflight/updates/') and page.locator('.update-card').count()>0
                for chapter in chapter_paths:
                    page.goto(url)
                    page.locator(f'.atlas-tile[href="/universe/{chapter}/"]').click()
                    assert page.url.endswith(f'/{chapter}/'),(chapter,page.url)
                    assert page.locator('h1').is_visible() and page.locator('#solar-observatory-style').count()==0
                    if chapter=='light-time':
                        old=page.locator('#mars-two').inner_text()
                        page.locator('#mars-distance').evaluate("e=>{e.value=400.2;e.dispatchEvent(new Event('input',{bubbles:true}))}")
                        assert page.locator('#mars-value').inner_text()=='400.2'
                        assert page.locator('#mars-two').inner_text()!=old
                page.goto(url)
                page.locator('.atlas-quiet a').click()
                assert page.url.endswith('/sources/') and page.locator('h1').is_visible()
                assert not errors,errors
            if host=='epoch':
                page.goto(url+'?ref=review')
                page.locator('#language').click()
                other='zh' if lang=='en' else 'en'
                assert page.url=='https://epoch.light-year.space/'+('zh/' if other=='zh' else '')+'?ref=review'
                assert page.locator('html').get_attribute('lang').startswith(other)
                page.reload()
                assert page.locator('html').get_attribute('lang').startswith(other)
                page.goto(url)
                page.locator('.epoch-hero-actions .action').click()
                assert page.url.endswith('/chronicle/')
                assert page.locator('#epoch-illuminated-style').count()==0
                assert page.locator('article.entry:visible').count()==66
                page.locator('.era-btn[data-era="0"]').click()
                assert page.locator('article.entry:visible').count()==4
                page.locator('#region').select_option('france')
                assert 0<page.locator('article.entry:visible').count()<=4
                page.locator('#reset').click()
                page.locator('#search').fill('Zollverein')
                assert 0<page.locator('article.entry:visible').count()<66
                assert page.locator('#e62').is_visible()
                page.locator('#e62 .entry-open a').click()
                assert page.url.endswith('/restoration/#e62') and page.locator('#e62').count()==1
                assert page.locator('#e62 .references a').count()>0
                page.goto(url)
                page.locator('.epoch-hero-actions .epoch-secondary').click()
                assert page.url.endswith('/dossiers/') and page.locator('h1').is_visible()
                for era in era_paths:
                    page.goto(url)
                    page.locator(f'.epoch-era-tile[href="/epoch/chronicle/{era}/"]').click()
                    assert page.url.endswith(f'/{era}/'),(era,page.url)
                    assert page.locator('h1').is_visible() and page.locator('article.entry').count()>0
                    assert page.locator('#epoch-illuminated-style').count()==0
                page.goto(url)
                page.locator('.epoch-home-summary a[href="/epoch/method/"]').click()
                assert page.url.endswith('/method/') and page.locator('h1').is_visible()
                page.goto(url)
                page.locator('.epoch-home-summary a[href="/epoch/sources/"]').click()
                assert page.url.endswith('/sources/') and page.locator('h1').is_visible()
                assert not errors,errors
            if host=='learn':
                page.goto(url+'?ref=review')
                page.locator('#language').click()
                other='zh' if lang=='en' else 'en'
                assert page.url=='https://learn.light-year.space/'+('zh/' if other=='zh' else '')+'?ref=review'
                assert page.locator('html').get_attribute('lang').startswith(other)
                page.reload()
                assert page.locator('html').get_attribute('lang').startswith(other)
                page.goto(url)
                page.locator('.hero a[href="#courses"]').click()
                assert page.url.endswith('#courses')
                page.locator('#open-course').click()
                assert page.url.endswith('/non-life/') and page.locator('h1').is_visible()
                assert page.locator('#learn-library-style').count()==0
                page.locator('a[href="/learn/non-life/chapters/"]').first.click()
                assert page.url.endswith('/chapters/')
                assert page.locator('article.module-row').count()==12
                page.locator('#search').fill('frequency')
                assert page.locator('article.module-row#frequency').is_visible()
                assert 0<page.locator('article.module-row:visible').count()<12
                for route in course_paths:
                    page.goto(url)
                    page.locator(f'.available-courses .course-link[href="https://learn.light-year.space/{route}/"]').click()
                    assert page.url.endswith(f'/{route}/'),(route,page.url)
                    assert page.locator('h1').first.is_visible() and page.locator('#learn-library-style').count()==0
                page.goto(url)
                page.locator('#open-excel').click()
                page.locator('a[href="/learn/excel/cleaning/"]').first.click()
                assert page.url.endswith('/cleaning/')
                assert page.locator('a[href="/learn/excel/files/commercial-excel-practice.xlsx"]').count()>0
                page.goto(url)
                page.locator('#open-career-roadmap').click()
                assert page.url.endswith('/career-roadmap/') and page.locator('h1').is_visible()
                page.goto(url)
                page.locator('#open-market-entry').click()
                assert page.url.endswith('/market-entry/') and page.locator('h1').is_visible()
                page.goto(url)
                page.locator('nav a[href="#routine"]').click()
                assert page.url.endswith('#routine')
                assert not errors,errors
            if host=='career':
                page.goto(url+'?ref=review')
                page.locator('#language').click()
                other='zh' if lang=='en' else 'en'
                assert page.url=='https://career.light-year.space/'+('zh/' if other=='zh' else '')+'?ref=review'
                assert page.locator('html').get_attribute('lang').startswith(other)
                page.reload()
                assert page.locator('html').get_attribute('lang').startswith(other)
                page.goto(url)
                page.locator('.hero .primary').click()
                assert page.url.endswith('/jobs/') and page.locator('#career-compass-style').count()==0
                total=page.locator('.job-card').count()
                assert total>=54
                page.locator('#job-state').select_option('all')
                assert page.locator('.job-card:visible').count()==total
                page.locator('#job-cat').select_option('overseas')
                assert 0<page.locator('.job-card:visible').count()<total
                assert page.locator('.job-card:visible').evaluate_all("a=>a.every(e=>e.dataset.cat==='overseas')")
                page.locator('#job-order').select_option('recent')
                assert page.locator('.job-card').evaluate_all("a=>a.every((e,i)=>!i||a[i-1].dataset.checked>=e.dataset.checked)")
                page.locator('#job-cat').select_option('all')
                page.locator('#job-search').fill('Roborock')
                assert page.locator('#roborock-latam-gtm-2027').is_visible()
                assert 0<page.locator('.job-card:visible').count()<total
                page.locator('#reset-jobs').click()
                assert page.locator('#job-search').input_value()=='' and page.locator('#job-state').input_value()=='current'
                page.locator('.radar-meta a').click()
                assert page.url.endswith('/jobs/briefings/') and page.locator('h1').is_visible()
                for path in path_routes:
                    page.goto(url)
                    page.locator(f'.path .source[href="/career/paths/{path}/"]').click()
                    assert page.url.endswith(f'/paths/{path}/') and page.locator('h1').is_visible()
                    assert page.locator('#career-compass-style').count()==0
                page.goto(url)
                page.locator('#cases a[href="/career/cases/rollout/"]').click()
                baseline=page.locator('#rollout-result').inner_text()
                page.locator('#recovery').select_option('vendor')
                assert page.locator('#rollout-result').inner_text()!=baseline
                page.goto(url)
                page.locator('#cases a[href="/career/cases/margin/"]').click()
                assert page.url.endswith('/cases/margin/') and page.locator('h1').is_visible()
                page.goto(url)
                page.locator('#evidence a').click()
                assert page.url.endswith('/evidence/') and page.locator('#count').inner_text()=='0 / 4'
                page.locator('#checks input').first.check()
                assert page.locator('#count').inner_text()=='1 / 4'
                page.locator('#clear').click()
                assert page.locator('#count').inner_text()=='0 / 4'
                assert not errors,errors
            print('Reviewed',host,lang,flush=True)
            page.close()
    browser.close()
