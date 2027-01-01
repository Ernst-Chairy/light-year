"""Capture the existing five evidence-lab pages and verify original data/model controls."""
from pathlib import Path
from urllib.parse import urlparse
import base64, mimetypes
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('/tmp/market-entry-views');OUT.mkdir(exist_ok=True)
HOST='https://learn.light-year.space'
PAGES=['','macro/','trade/','financial-model/','working-capital/']
def route(r):
    u=urlparse(r.request.url)
    if u.hostname not in ('learn.light-year.space','light-year.space','www.light-year.space'):return r.abort()
    path=u.path
    if path in ('/','/zh/'):path='/learn'+path
    elif path.startswith(('/market-entry/','/career-roadmap/')):path='/learn'+path
    if path.endswith('/'):path+='index.html'
    f=ROOT/path.lstrip('/')
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
    return r.fulfill(status=404,body='Not found')
def run():
    files=list((ROOT/'learn/market-entry').rglob('index.html'))
    assert len(files)==5 and all('/learn/market-entry/course.css' in f.read_text() for f in files)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for lang in ('en','zh-CN'):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={'width':width,'height':900 if width>=820 else 844},locale='zh-CN' if lang=='zh-CN' else 'en-US',reduced_motion='reduce',accept_downloads=True)
                ctx.route('**/*',route);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                def capture(name,focus=None):
                    if width not in (390,820,1440):return
                    if focus:
                        fixed=page.locator('.library-sky').bounding_box()
                        page.locator(focus).scroll_into_view_if_needed()
                        page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                        assert page.locator('.library-sky').bounding_box()==fixed
                    page.screenshot(path=OUT/f'entry-{name}-{lang}-{width}.png',animations='disabled')
                for path in PAGES:
                    name=path.rstrip('/') or 'overview'
                    page.goto(HOST+'/market-entry/'+path,wait_until='domcontentloaded')
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                    page.locator('#learn-bookmark-action').wait_for(state='visible')
                    page.evaluate('document.fonts.ready')
                    assert page.locator('h1').is_visible()
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--market-study-paper').trim()")=='#e4eaf0'
                    assert page.locator("#library-nav a").count()==3
                    assert page.locator(".course-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/learn/market-entry/","/learn/market-entry/macro/","/learn/market-entry/trade/","/learn/market-entry/financial-model/"]
                    assert page.locator("body").get_attribute("data-learn-sky")=="course"
                    sky=page.locator(".library-sky")
                    assert sky.evaluate("e=>getComputedStyle(e).position==='fixed' && e.getBoundingClientRect().width===innerWidth && e.getBoundingClientRect().height===innerHeight")
                    assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).backgroundImage.includes(matchMedia('(orientation:landscape)').matches?'/home/art/library-nebula-landscape.webp':'/home/art/library-nebula.webp') && getComputedStyle(e).animationName==='none'")
                    assert page.locator("#library-sky-toggle").is_hidden()
                    header=page.locator(".library-navwrap").bounding_box()
                    assert header["height"]==(82 if width>1080 else 74 if width>760 else 66),(name,lang,width,header)
                    left=max(.078*width,(width-1250)/2) if width>1080 else (.06 if width>850 else .05 if width>760 else .056)*width
                    assert abs(header["x"]-left)<2
                    assert abs(page.locator(".library-brand img").bounding_box()["width"]-(39 if width>850 else 34 if width>375 else 31))<.1
                    assert page.locator(".library-brand").inner_text()=="Light-year"
                    assert page.locator("#language").bounding_box()["height"]==42
                    assert page.locator("#language").inner_text()==("EN" if lang=="zh-CN" else "中")
                    assert page.locator("#library-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==[("/zh/" if lang=="zh-CN" else "/")+"#bookmarks","/career-roadmap/",("/zh/" if lang=="zh-CN" else "/")+"#courses"]
                    assert page.locator(".library-footer a").count()==0
                    assert page.locator(".library-footer").inner_text()==page.evaluate("'© '+new Date().getFullYear()+' Isaac Cheney'")
                    if width<=900:
                        assert page.locator("#library-menu").is_visible() and page.locator("#library-nav").is_hidden()
                        page.locator("#library-menu").press("Enter")
                        assert page.locator("#library-nav").is_visible()
                        assert page.locator("#library-nav a").evaluate_all("es=>es.every(e=>e.getBoundingClientRect().left>=0&&e.getBoundingClientRect().right<=innerWidth+1)")
                        page.keyboard.press("Escape")
                        assert page.locator("#library-nav").is_hidden()
                    else:
                        assert page.locator("#library-nav").is_visible() and page.locator("#library-menu").is_hidden()
                    page.evaluate("document.activeElement.blur()")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    assert page.locator('select').evaluate_all('a=>a.every(e=>e.getBoundingClientRect().height>=44)')
                    capture(name)
                    fixed=sky.bounding_box()
                    if (name,width,lang) in (("macro",390,"zh-CN"),("financial-model",1440,"en")):
                        page.emulate_media(reduced_motion="no-preference")
                        toggle=page.locator("#library-sky-toggle")
                        toggle.wait_for(state="visible")
                        page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.market-main .sheet').getBoundingClientRect().top+scrollY-180),behavior:'instant'})")
                        matrix=page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")
                        a=page.screenshot(path=str(OUT/f"entry-motion-{lang}-{width}-a.png"))
                        page.wait_for_timeout(5200)
                        b=page.screenshot(path=str(OUT/f"entry-motion-{lang}-{width}-b.png"))
                        assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")!=matrix
                        changed=page.evaluate("""async ([a,b])=>{
                            const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                            const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                        }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                        assert changed>.02,(lang,width,changed)
                        print(f"Market entry sky actual 5.2s pixel change {lang} {width}: {changed:.1%}")
                        assert sky.bounding_box()==fixed
                        toggle.press("Enter")
                        assert toggle.get_attribute("aria-pressed")=="true"
                        assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                        toggle.press("Enter")
                        assert toggle.get_attribute("aria-pressed")=="false"
                        page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                    if not path:
                        assert page.locator('.market-rooms article').count()==4
                        assert page.locator('.market-facts strong').all_text_contents()==['4','64','0']
                        if width==390:
                            with page.expect_download() as info:page.locator('a[download]').click()
                            assert info.value.path().read_bytes()==(ROOT/'learn/market-entry/files/market-entry-practice.zip').read_bytes()
                    elif path=='macro/':
                        assert page.locator('#year').input_value()=='2025'
                        assert page.locator('#bars .bar-row').first.get_attribute('data-country')=='IDN'
                        assert page.locator('#bars .bar-row').first.locator('strong').inner_text()=='275.6'
                        page.locator('#metric').select_option('gdp_growth_pct')
                        assert page.locator('#bars .bar-row').first.get_attribute('data-country')=='VNM'
                        assert page.locator('#bars .bar-row').first.locator('strong').inner_text()=='8.02'
                        page.locator('#year').select_option('2024')
                        assert page.locator('#bars .bar-row').first.locator('strong').inner_text()=='7.04'
                        assert page.locator('.market-table tbody tr:visible').count()==4
                        capture('macro-chart','#bars')
                    elif path=='trade/':
                        assert page.locator('.market-facts strong').all_inner_texts()==['12','0','—']
                        assert page.locator('a[href="https://comtrade.un.org/en/license-agreement"]').count()==1
                    elif path=='financial-model/':
                        assert page.locator('#fin-operating_profit').inner_text()=='34,000'
                        assert page.locator('#fin-funding_gap').inner_text()=='39,000'
                        assert page.locator('#fin-receivables').inner_text()=='54,000'
                        assert page.locator('#fin-rows tr').count()==6
                        for case,profit,gap in [('lag-only','34,000','78,500'),('downside','-11,500','82,900'),('upside','70,300','38,300')]:
                            page.locator('#fin-case').select_option(case)
                            assert page.locator('#fin-operating_profit').inner_text()==profit
                            assert page.locator('#fin-funding_gap').inner_text()==gap
                            if case=='downside':capture('financial-chart','#fin-bars')
                    elif path=='working-capital/':
                        assert page.locator('#wc-profit').inner_text()=='34,000'
                        assert page.locator('#wc-gap').inner_text()=='71,000'
                        assert page.locator('#wc-bars .wc-bar').count()==8
                        assert page.locator('#wc-balances tr').count()==8
                        page.locator('#wc-case').select_option('net60')
                        assert page.locator('#wc-gap').inner_text()=='20,000'
                        assert page.locator('#wc-cash_m6').inner_text()=='13,000'
                        assert page.locator('#wc-peak_ap').inner_text()=='66,000'
                        capture('working-capital-chart','#wc-bars')
                        page.locator('#language').click()
                        assert page.locator('#wc-case').input_value()=='net60' and page.locator('#wc-gap').inner_text()=='20,000'
                        page.locator('#language').click()
                        page.locator('#wc-case').select_option('net30');assert page.locator('#wc-gap').inner_text()=='39,000'
                        page.locator('#wc-case').select_option('immediate');assert page.locator('#wc-cash_m6').inner_text()=='-20,000'
                        assert page.locator('.wc-table table').evaluate('(e)=>e.scrollWidth<=e.parentElement.clientWidth+1')
                        if width==390:
                            page.locator('details').first.locator('summary').click()
                            with page.expect_download() as info:page.locator('a[href$="working-capital-reference.csv"]').click()
                            assert info.value.path().read_bytes()==(ROOT/'learn/market-entry/files/working-capital-reference.csv').read_bytes()
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                page.goto(HOST+'/market-entry/')
                page.locator('.market-rooms a[href$="macro/"]').click()
                page.wait_for_url('**/market-entry/macro/')
                assert page.locator('#bars .bar-row').count()==4
                if width==390:
                    page.goto(HOST+"/market-entry/macro/?ref=example#main")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.locator("#learn-bookmark-action").click()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/market-entry/macro/"]
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/market-entry/macro/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-market-entry").click()
                    page.wait_for_url("**/market-entry/")
                    page.locator("#library-menu").click()
                    page.locator('#library-nav a[data-library-link="courses"]').click()
                    page.wait_for_url("**/#courses")
                    assert page.locator("#open-market-entry").is_visible()
                assert not errors,errors
                ctx.close()
        browser.close()
    print('60 bilingual market-entry page views, original WDI values/years, trade coverage, 4 financial and 4 capital scenarios, both exact downloads, unified mast, local bookmarks and fixed visible motion verified.')
if __name__=='__main__':run()
