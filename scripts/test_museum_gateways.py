"""Browser review of the five native exhibit entrances, preserving routes and controls."""
import base64
import mimetypes
import os
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from test_career_poetic_nav import verify_reading_edge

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
    elif host=='career' and path.split('/')[1] in ('jobs','paths','projects','cases','evidence','media'):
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
                assert page.locator('.library-landscape').evaluate("i=>i.naturalWidth===1672 && i.naturalHeight===941 && i.src.includes('/home/art/library-night.webp')")
                assert page.locator('.library-landscape').evaluate("i=>getComputedStyle(i).objectFit==='cover' && getComputedStyle(i).position==='absolute'")
                course_paths=['english','japanese','non-life','excel','sql','python','power-bi','project-management','market-entry']
                assert page.locator('.available-courses .course-link').evaluate_all("links=>links.map(a=>a.href)")==[f'https://learn.light-year.space/{s}/' for s in course_paths]
                assert page.locator('.available-courses .course-card').count()==9
                assert page.locator('[data-shelf="practice"] .course-card').count()==6
                assert page.locator('#library-nav a').evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==['#bookmarks','/learn/career-roadmap/','#courses']
                assert page.locator('#library-nav a').all_text_contents()==(['Bookmarks','Roadmap','Library'] if lang=='en' else ['书签','路线','藏书'])
                assert page.locator('#bookmarks').evaluate("e=>e.compareDocumentPosition(document.querySelector('#roadmap')) & Node.DOCUMENT_POSITION_FOLLOWING")
                assert page.locator('#roadmap').evaluate("e=>e.compareDocumentPosition(document.querySelector('#courses')) & Node.DOCUMENT_POSITION_FOLLOWING")
                assert page.locator('#saved-empty').is_visible()
                assert page.locator('.library-shelf').count()==3
                assert page.locator('.library-shelf[open]').count()==3
                assert page.locator('.planned-grid .planned,.steps article,.rhythm li').count()==0
                assert page.locator('.library-footer a').count()==0
                assert page.locator('.library-footer').inner_text()==page.evaluate("'© '+new Date().getFullYear()+' Isaac Cheney'")
                assert page.locator('#reading-return').is_hidden()
            if host=='career':
                assert page.locator('#career-compass-style').text_content().strip()==(ROOT/'career/compass-home.css').read_text().strip()
                page.wait_for_function("document.body.classList.contains('voyage-enhanced')")
                assert page.locator('.voyage-stage').evaluate("e=>getComputedStyle(e).position==='fixed' && e.getBoundingClientRect().width===innerWidth && e.getBoundingClientRect().height===innerHeight")
                assert page.locator('.voyage-scene').evaluate("e=>getComputedStyle(e).backgroundImage.includes('/career/media/career-night-lighthouse.webp')")
                assert page.evaluate("""async()=>{const i=new Image();i.src='/career/media/career-night-lighthouse.webp';await i.decode();return [i.naturalWidth,i.naturalHeight]}""")==[1672,941]
                assert page.locator('.compass').get_attribute('viewBox')=='0 0 360 360'
                assert page.locator('.compass').evaluate("e=>getComputedStyle(e).animationName==='none'")
                path_routes=['project','management','bi','finance','market-development']
                assert page.locator('.career-door .career-door-link').evaluate_all("links=>links.map(a=>a.getAttribute('href'))")==['/career/projects/','/career/paths/','/career/cases/']
                assert page.locator('.portfolio-dossier,.path .source,.resource-pair .step-link').count()==0
                assert page.locator('#voyage-nav a').count()==5
                assert page.locator('#voyage-nav a').evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==['/career/','/career/projects/','/career/paths/','/career/cases/','/career/jobs/']
                assert page.locator('#voyage-nav a').all_text_contents()==(['Career','Projects','Paths','Cases','Radar'] if lang=='en' else ['远航','项目','航线','案例','雷达'])
                assert page.locator('.voyage-footer a').count()==0 and 'Isaac Cheney' in page.locator('.voyage-footer').inner_text()
                assert page.locator('#evidence,#sources,.career-utility').count()==0
                assert page.locator('#voyage-nav a[aria-current="page"]').get_attribute('href')=='/career/'
                assert page.locator('.career-door-number').all_text_contents()==['01','02','03','04']
                if lang!='en':assert page.locator('.career-door h2,.career-radar-strip h2').all_text_contents()==['项目展示','职业航线','案例练习','岗位雷达']
            widths=(320,360,390,430,768,820,1024,1440,1920) if host in ('universe','epoch','learn','career') else (320,390,820,1440)
            for width in widths:
                page.set_viewport_size({'width':width,'height':844 if host in ('universe','epoch','learn','career') and width<=430 else 900})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(host,lang,width)
                assert page.locator('h1').first.is_visible()
                if host=='career':
                    cta=page.locator('.hero .primary').bounding_box()
                    first=page.locator('.career-feature').bounding_box()
                    assert cta['y']+cta['height']<=460,(width,lang,cta)
                    assert page.locator('.career-door-number').evaluate_all('xs=>xs.every(x=>{const r=document.createRange();r.selectNodeContents(x);return getComputedStyle(x).whiteSpace==="nowrap" && r.getClientRects().length===1 && r.getBoundingClientRect().width<=x.getBoundingClientRect().width+1})'),(width,lang,'number wraps')
                    if width in (390,1440):
                        assert first['y']+first['height']<=844,(width,lang,first)
                    mast=page.locator('.voyage-navwrap').bounding_box()
                    expected_left=max(.078*width,(width-1250)/2) if width>1080 else (.06 if width>850 else .05 if width>760 else .056)*width
                    assert mast['height']==(82 if width>1080 else 74 if width>760 else 66),(width,mast)
                    assert abs(mast['x']-expected_left)<2,(width,mast)
                    assert abs(page.locator('.voyage-brand img').bounding_box()['width']-(39 if width>850 else 34 if width>375 else 31))<.1
                    assert page.locator('#language').bounding_box()['height']==42
                    assert page.locator('.voyage-scene').evaluate("e=>{const r=e.getBoundingClientRect(),x=r.left+r.width*.916,y=r.top+r.height*.388;return x>=0&&x<=innerWidth&&y>=0&&y<=innerHeight}"),(width,lang,'lantern cropped')
                    assert page.locator('#voyage-motion').is_hidden()
                    assert page.locator('.voyage-beam').evaluate("e=>getComputedStyle(e).animationName==='none'")
                    if width<=900:
                        assert page.locator('#voyage-menu').is_visible() and page.locator('#voyage-nav').is_hidden()
                        page.locator('#voyage-menu').press('Enter')
                        assert page.locator('#voyage-nav').is_visible()
                        assert page.locator('#voyage-nav a').evaluate_all("es=>es.every(e=>e.getBoundingClientRect().left>=0&&e.getBoundingClientRect().right<=innerWidth+1)")
                        page.keyboard.press('Escape')
                        assert page.locator('#voyage-nav').is_hidden()
                    else:
                        assert page.locator('#voyage-nav').is_visible() and page.locator('#voyage-menu').is_hidden()
                    page.evaluate("document.activeElement.blur()")
                    if width in (390,820,1440):
                        page.evaluate("window.scrollTo(0,0)")
                        page.screenshot(path=OUT/f'career-{width}-{lang}.png',animations='disabled')
                        fixed=page.locator('.voyage-stage').bounding_box()
                        page.evaluate("window.scrollTo({top:document.querySelector('#paths').offsetTop,behavior:'instant'})")
                        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                        assert page.locator('.voyage-stage').bounding_box()==fixed
                        page.screenshot(path=OUT/f'career-pathways-{width}-{lang}.png',animations='disabled')
                        page.locator('#cases').scroll_into_view_if_needed()
                        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                        assert page.locator('.voyage-stage').bounding_box()==fixed
                        page.screenshot(path=OUT/f'career-workbench-{width}-{lang}.png',animations='disabled')
                        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                        if width in (390,1440):verify_reading_edge(page,228,menu=width==390)
                    if width==390 and lang=='zh' or width==1440 and lang=='en':
                        page.emulate_media(reduced_motion='no-preference')
                        toggle=page.locator('#voyage-motion')
                        toggle.wait_for(state='visible')
                        page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('#paths').offsetTop-110),behavior:'instant'})")
                        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                        sky=page.locator('.voyage-stage');fixed=sky.bounding_box()
                        layers=page.locator('.voyage-beam,.voyage-water,.voyage-reflection')
                        phase=layers.evaluate_all("es=>es.map(e=>[getComputedStyle(e).transform,getComputedStyle(e).opacity])")
                        a=page.screenshot(path=OUT/f'career-motion-{width}-{lang}-a.png')
                        page.wait_for_timeout(5200)
                        b=page.screenshot(path=OUT/f'career-motion-{width}-{lang}-b.png')
                        assert sky.bounding_box()==fixed
                        after=layers.evaluate_all("es=>es.map(e=>[getComputedStyle(e).transform,getComputedStyle(e).opacity])")
                        assert all(x!=y for x,y in zip(phase,after)),(width,lang,phase,after)
                        changed=page.evaluate("""async ([a,b])=>{
                          const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                          const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                        }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                        assert changed>.025,(lang,width,changed)
                        print(f'Career night sea actual 5.2s pixel change {lang} {width}: {changed:.1%}',flush=True)
                        page.mouse.click(3,200)
                        assert page.locator('.voyage-spark').count()>=1
                        toggle.press('Enter');assert toggle.get_attribute('aria-pressed')=='true'
                        assert layers.evaluate_all("es=>es.every(e=>getComputedStyle(e).animationPlayState==='paused')")
                        toggle.press('Enter');assert toggle.get_attribute('aria-pressed')=='false'
                        page.emulate_media(reduced_motion='reduce');toggle.wait_for(state='hidden')
                        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                if host=='learn':
                    header=page.locator('.library-navwrap').bounding_box()
                    logo=page.locator('.library-brand img').bounding_box()
                    assert header['height']==(82 if width>1080 else 74 if width>760 else 66),(width,header)
                    assert abs(logo['width']-(39 if width>850 else 34 if width>375 else 31))<.1
                    expected_left=max(.078*width,(width-1250)/2) if width>1080 else (.06 if width>850 else .05 if width>760 else .056)*width
                    assert abs(header['x']-expected_left)<2,(width,header['x'],expected_left)
                    assert page.locator('#language').bounding_box()['height']==42
                    assert page.locator('.library-priority .primary').evaluate("e=>getComputedStyle(e).textShadow==='none'")
                    assert page.locator('.library-hero .library-landscape').bounding_box()['width']==width
                    assert page.locator('.available-courses .course-visual .visual-mark').evaluate_all("""marks=>marks.every(m=>{
                        const r=document.createRange();r.selectNodeContents(m);
                        const glyphs=[...r.getClientRects()],g=m.parentElement.getBoundingClientRect();
                        return glyphs.length===1 && glyphs[0].left>=g.left-1 && glyphs[0].right<=g.right+1;
                    })"""),(width,lang,'wrapped book spine')
                    assert page.locator('.course-visual').evaluate_all("es=>es.every(e=>Math.abs(e.getBoundingClientRect().height-(innerWidth<=375?53:58))<1)"),(width,lang,'nonuniform spine height')
                    assert page.locator('.library-sky').evaluate("(e)=>getComputedStyle(e).position==='fixed' && e.getBoundingClientRect().height===innerHeight && e.getBoundingClientRect().width===innerWidth")
                    assert page.locator('.library-nebula').evaluate("e=>getComputedStyle(e).backgroundImage.includes(matchMedia('(orientation:landscape)').matches?'/home/art/library-nebula-landscape.webp':'/home/art/library-nebula.webp') && getComputedStyle(e).animationName==='none'")
                    if page.evaluate("matchMedia('(orientation:landscape)').matches"):
                        # A native wide plate may scale to fill, but parallax must
                        # not inflate its rendered resolution or expose an edge.
                        assert page.locator('.library-nebula').evaluate("""e=>{
                          const r=e.getBoundingClientRect(),s=getComputedStyle(e);
                          return s.backgroundSize==='cover' && r.left<=0 && r.top<=0 &&
                            r.right>=innerWidth && r.bottom>=innerHeight &&
                            Math.max(r.width/1672,r.height/941)<=1.08*Math.max(innerWidth/1672,innerHeight/941);
                        }"""),(width,lang,'unbounded landscape backing')
                    assert page.locator('#library-sky-toggle').is_hidden()
                    assert page.locator('.library-shelf').evaluate_all("es=>es.every(e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)')")
                    assert page.evaluate("()=>new Promise((resolve,reject)=>{const wide=matchMedia('(orientation:landscape)').matches,i=new Image();i.onload=()=>resolve(i.naturalWidth===(wide?1672:1024)&&i.naturalHeight===(wide?941:1536));i.onerror=reject;i.src=wide?'/home/art/library-nebula-landscape.webp':'/home/art/library-nebula.webp'})")
                    if lang=='zh':
                        assert page.locator('.library-motto').evaluate("""e=>{
                          const node=e.firstChild,chars=[...node.textContent],bounds=chars.map((c,i)=>{const r=document.createRange();r.setStart(node,i);r.setEnd(node,i+1);return r.getBoundingClientRect()});
                          const i=node.textContent.indexOf('自己'),y=bounds.at(-1).top,last=bounds.filter(r=>Math.abs(r.top-y)<1);
                          return Math.abs(bounds[i].top-bounds[i+1].top)<1 && last.length>=4;
                        }"""),(width,lang,'orphan quote or broken 自己')
                    if width<=900:
                        assert page.locator('#library-menu').is_visible() and page.locator('#library-nav').is_hidden()
                        page.locator('#library-menu').press('Enter')
                        assert page.locator('#library-nav').is_visible()
                        assert page.locator('#library-menu').get_attribute('aria-expanded')=='true'
                        page.keyboard.press('Escape')
                        assert page.locator('#library-nav').is_hidden()
                    else:
                        assert page.locator('#library-nav').is_visible() and page.locator('#library-menu').is_hidden()
                    first=page.locator('.library-shelf').first
                    first.locator('summary').press('Enter')
                    assert first.get_attribute('open') is None and first.locator('.course-link').first.is_hidden()
                    first.locator('summary').press('Enter')
                    assert first.get_attribute('open') is not None
                    assert page.locator('.course-visual').first.evaluate("e=>getComputedStyle(e).transitionDuration==='0s'")
                    page.evaluate('document.activeElement.blur()')
                    if width in (390,820,1440):
                        page.evaluate("window.scrollTo(0,0)")
                        page.screenshot(path=OUT/f'learn-{width}-{lang}.png',animations='disabled')
                        page.emulate_media(reduced_motion='no-preference')
                        toggle=page.locator('#library-sky-toggle')
                        toggle.wait_for(state='visible')
                        sky=page.locator('.library-sky')
                        nebula=page.locator('.library-nebula')
                        sky_initial=sky.bounding_box()
                        catalogue_y=page.locator('#courses').bounding_box()['y']
                        a=nebula.evaluate("e=>getComputedStyle(e).transform")
                        page.wait_for_function("a=>getComputedStyle(document.querySelector('.library-nebula')).transform!==a",arg=a)
                        toggle.press('Enter')
                        assert toggle.get_attribute('aria-pressed')=='true'
                        assert nebula.evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                        toggle.press('Enter')
                        assert toggle.get_attribute('aria-pressed')=='false'
                        page.evaluate('document.activeElement.blur()')
                        page.evaluate("window.scrollTo(0,document.querySelector('#courses').offsetTop - document.querySelector('.library-mast').offsetHeight)")
                        page.wait_for_function("y=>document.querySelector('#courses').getBoundingClientRect().y < y-200",arg=catalogue_y)
                        assert sky.bounding_box()==sky_initial,(width,lang,'sky moved with scrolling')
                        page.screenshot(path=OUT/f'learn-catalogue-{width}-{lang}.png')
                        # Actual stable viewport, five-second separation; measure visible pixels,
                        # not merely an animation name or a changing computed matrix.
                        page.evaluate("window.scrollTo({top:document.querySelector('#courses').offsetTop - document.querySelector('.library-mast').offsetHeight,behavior:'instant'})")
                        frame_a=page.screenshot(path=OUT/f'learn-motion-{width}-{lang}-a.png')
                        initial=nebula.evaluate("e=>getComputedStyle(e).transform")
                        page.wait_for_timeout(5200)
                        frame_b=page.screenshot(path=OUT/f'learn-motion-{width}-{lang}-b.png')
                        assert nebula.evaluate("e=>getComputedStyle(e).transform")!=initial
                        changed=page.evaluate("""async ([a,b])=>{
                            const read=async data=>{const im=new Image();im.src='data:image/png;base64,'+data;await im.decode();const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d');x.drawImage(im,0,0);return x.getImageData(0,0,c.width,c.height).data};
                            const [p,q]=await Promise.all([read(a),read(b)]);let n=0;
                            for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;
                            return n/(p.length/4);
                        }""",[base64.b64encode(frame_a).decode(),base64.b64encode(frame_b).decode()])
                        assert changed>.035,(width,lang,'insufficient visible change in five seconds',changed)
                        print(f'Learn sky actual 5.2s pixel change {width} {lang}: {changed:.1%}')
                        assert sky.bounding_box()==sky_initial
                        page.mouse.click(5,round(page.viewport_size['height']*.51))
                        assert page.locator('.library-spark').count()==1,(width,lang,'empty-space click feedback')
                        page.locator('.library-spark').wait_for(state='detached')
                        page.emulate_media(reduced_motion='reduce')
                        assert nebula.evaluate("e=>getComputedStyle(e).animationName==='none'")
                        toggle.wait_for(state='hidden')
                        page.locator('#open-sql').scroll_into_view_if_needed()
                        page.screenshot(path=OUT/f'learn-business-{width}-{lang}.png',animations='disabled')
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
                # The editorial Journal front places its controls inside a native details disclosure.
                assert not page.locator('#blog-search').is_visible()
                page.locator('.journal-search summary').click()
                assert page.locator('#blog-search').is_visible()
                page.locator('#blog-search').fill('plan')
                assert page.locator('.journal-card:visible').count()>0
                page.locator('#blog-reset').click()
                assert page.locator('#blog-search').input_value()==''
                page.locator('.journal-search summary').click()
                assert not page.locator('#blog-search').is_visible()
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
                page.locator('.library-hero a[href="#courses"]').click()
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
                if page.locator('#library-menu').is_visible():page.locator('#library-menu').click()
                page.locator('nav a[href="#bookmarks"]').click()
                assert page.url.endswith('#bookmarks')
                page.goto(url)
                page.locator('#open-career-roadmap').click()
                assert page.locator('body').get_attribute('data-learn-sky')=='roadmap'
                assert page.locator('.road-motto').inner_text()==('From understanding to creation' if lang=='en' else '从理解走向创造')
                assert page.locator('.week-card').count()==4 and page.locator('#road-count').inner_text()=='0 / 24'
                assert page.locator('.planned-grid .planned').count()==3
                assert page.locator('.steps article').count()==4 and page.locator('.rhythm li').count()==4
                for w in (390,820,1440):
                    page.set_viewport_size({'width':w,'height':844 if w==390 else 900})
                    page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    fixed=page.locator('.library-sky').bounding_box()
                    page.screenshot(path=OUT/f'learn-roadmap-{w}-{lang}.png',animations='disabled')
                    page.locator('.week-card').last.scroll_into_view_if_needed()
                    assert page.locator('.library-sky').bounding_box()==fixed
                    header=page.locator('.library-navwrap').bounding_box()
                    assert header['height']==(82 if w>1080 else 74 if w>760 else 66)
                    assert page.locator('#language').bounding_box()['height']==42
                    assert page.locator('.library-footer a').count()==0
                    assert page.locator('.roadmap-main .primary').first.evaluate("e=>getComputedStyle(e).textShadow==='none'")
                    page.screenshot(path=OUT/f'learn-roadmap-scroll-{w}-{lang}.png',animations='disabled')
                page.locator('#routine summary').click()
                assert page.locator('#routine').get_attribute('open') is not None
                # Reading marker remembers one exact public route, no query or fragment.
                page.goto('https://learn.light-year.space/excel/cleaning/?ref=private#content')
                page.wait_for_function("localStorage.getItem('light-year.learn.last-route.v1') === '/excel/cleaning/'")
                page.locator('#learn-bookmark-action').wait_for(state='visible')
                page.locator('#learn-bookmark-action').click()
                assert page.locator('#learn-bookmark-action').get_attribute('aria-pressed')=='true'
                assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==['/excel/cleaning/']
                page.reload()
                page.locator('#learn-bookmark-action').wait_for(state='visible')
                assert page.locator('#learn-bookmark-action').get_attribute('aria-pressed')=='true'
                page.goto(url)
                assert page.locator('#reading-return').is_visible()
                assert page.locator('#reading-link').get_attribute('href')=='/excel/cleaning/'
                assert page.locator('#saved-routes a').get_attribute('href')=='/excel/cleaning/'
                page.locator('#language').click()
                assert page.locator('#reading-link').get_attribute('href')=='/excel/cleaning/'
                assert page.locator('#saved-routes a').get_attribute('href')=='/excel/cleaning/'
                page.locator('#reading-link').click()
                assert page.url.endswith('/excel/cleaning/')
                # Each course uses one of the five existing public controllers.
                for chapter in ['non-life/models/frequency/','japanese/lessons/greetings/','english/lessons/introduction/','sql/joins/','python/quality/','power-bi/measures/','project-management/control/','market-entry/macro/','career-roadmap/week-2/']:
                    page.goto('https://learn.light-year.space/'+chapter)
                    page.wait_for_function("path=>localStorage.getItem('light-year.learn.last-route.v1')===path",arg='/'+chapter)
                    page.locator('#learn-bookmark-action').wait_for(state='visible')
                    assert page.locator('#learn-bookmark-return').get_attribute('href') in ('/#bookmarks','/zh/#bookmarks')
                    if chapter=='career-roadmap/week-2/':
                        page.locator('#learn-bookmark-action').click()
                        assert page.locator('#learn-bookmark-action').get_attribute('aria-pressed')=='true'
                        if not page.locator('html').get_attribute('lang').startswith(lang):page.locator('#language').click()
                        assert page.locator('html').get_attribute('lang').startswith(lang)
                        assert page.locator('body').get_attribute('data-learn-sky')=='roadmap-week'
                        for w in (390,820,1440):
                            page.set_viewport_size({'width':w,'height':844 if w==390 else 900})
                            page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                            assert page.locator('.library-navwrap').bounding_box()['height']==(82 if w>1080 else 74 if w>760 else 66)
                            assert page.locator('.library-footer a').count()==0 and page.locator('.road-day').count()==6
                            sky=page.locator('.library-sky').bounding_box()
                            page.screenshot(path=OUT/f'learn-roadmap-week2-{w}-{lang}.png',animations='disabled')
                            page.locator('.road-day').first.scroll_into_view_if_needed()
                            assert page.locator('.library-sky').bounding_box()==sky
                            page.screenshot(path=OUT/f'learn-roadmap-week2-scroll-{w}-{lang}.png',animations='disabled')
                        page.set_viewport_size({'width':390,'height':844})
                        page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
                        page.screenshot(path=OUT/f'learn-chapter-bookmark-390-{lang}.png',animations='disabled')
                assert len(page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1'))"))==10
                assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                page.goto(url)
                page.locator('#recent-shelf summary').click()
                assert page.locator('#recent-routes li').count()==10
                assert page.locator('#saved-routes li').count()==2
                for w in (390,820,1440):
                    page.set_viewport_size({'width':w,'height':844 if w==390 else 900})
                    page.locator('#bookmarks').scroll_into_view_if_needed()
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    page.screenshot(path=OUT/f'learn-bookmarks-{w}-{lang}.png',animations='disabled')
                page.locator('#saved-routes button[data-remove-route="/excel/cleaning/"]').click()
                assert page.locator('#saved-routes li').count()==1
                page.locator('#saved-routes a').click()
                page.locator('#learn-bookmark-action').wait_for(state='visible')
                assert page.locator('#learn-bookmark-action').get_attribute('aria-pressed')=='true'
                page.locator('#learn-bookmark-action').click()
                assert page.locator('#learn-bookmark-action').get_attribute('aria-pressed')=='false'
                page.goto(url)
                assert page.locator('#saved-routes li').count()==0
                assert page.locator('#reading-link').get_attribute('href')=='/career-roadmap/week-2/'
                page.locator('#reading-clear').click()
                assert page.locator('#reading-return').is_hidden()
                assert page.evaluate("localStorage.getItem('light-year.learn.last-route.v1')") is None
                page.locator('#recent-shelf summary').click()
                page.locator('#recent-clear').click()
                assert page.locator('#recent-routes li').count()==0
                assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1'))")==[]
                page.evaluate("localStorage.setItem('light-year.learn.last-route.v1','https://example.org/private');localStorage.setItem('light-year.learn.bookmarks.v1',JSON.stringify(['https://example.org/private','/private/','/excel/cleaning/?ref=private']))")
                page.reload()
                assert page.locator('#reading-return').is_hidden() and page.locator('#saved-routes li').count()==0
                page.evaluate("localStorage.setItem('light-year.learn.last-route.v1','/excel/cleaning/');localStorage.removeItem('light-year.learn.recent.v1')")
                page.reload()
                assert page.locator('#reading-link').get_attribute('href')=='/excel/cleaning/'
                assert page.locator('#recent-routes a').get_attribute('href')=='/excel/cleaning/'
                page.evaluate("localStorage.removeItem('light-year.learn.last-route.v1')")
                touch=browser.new_page(viewport={'width':390,'height':844},locale='zh-CN' if lang=='zh' else 'en-US',has_touch=True,reduced_motion='no-preference')
                touch.route('**/*',serve)
                touch.goto(url)
                touch.locator('#library-menu').tap()
                assert touch.locator('#library-nav').is_visible()
                touch.locator('nav a[href="#courses"]').tap()
                assert touch.locator('#library-nav').is_hidden()
                touch.locator('.library-shelf').first.locator('summary').tap()
                assert touch.locator('.library-shelf').first.get_attribute('open') is None
                touch.locator('.library-shelf').first.locator('summary').tap()
                touch.locator('#open-english').tap()
                touch.wait_for_url('**/english/')
                assert touch.url.endswith('/english/')
                touch.close()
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
                page.set_viewport_size({'width':1440,'height':900})
                for room,selector,expected in (
                    ('paths','#paths a[href^="/career/paths/"]',5),
                    ('projects','#projects .portfolio-dossier',3),
                    ('cases','#cases a[href^="/career/cases/"]',4),
                    ('jobs','.job-card',total),
                ):
                    page.locator(f'#voyage-nav a[href="/career/{room}/"]').click()
                    assert page.url.endswith(f'/{room}/') and not '#' in page.url
                    assert page.locator('h1').is_visible()
                    assert page.locator(selector).count()==expected,(room,selector,page.locator(selector).count())
                    if room=='paths':
                        assert page.locator(selector).evaluate_all("links=>links.map(a=>a.getAttribute('href'))")==[f'/career/paths/{path}/' for path in path_routes]
                    if room=='cases':
                        assert page.locator(selector).evaluate_all("links=>links.map(a=>a.getAttribute('href'))")==[
                            '/career/cases/rollout/','/career/cases/margin/','/career/cases/global-e-bridge/','/career/cases/sea-market-screen/',
                        ]
                    assert page.locator(f'#voyage-nav a[aria-current="page"][href="/career/{room}/"]').count()==1
                    assert page.locator('html').get_attribute('lang').startswith(lang)
                    if room=='jobs':
                        for w in (390,1440):
                            page.set_viewport_size({'width':w,'height':844 if w==390 else 900})
                            verify_reading_edge(page,630,menu=w==390)
                    if room!='jobs':
                        for w in (390,820,1440):
                            page.set_viewport_size({'width':w,'height':844 if w==390 else 900})
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(room,w,lang)
                            assert page.locator('.voyage-stage').evaluate("e=>getComputedStyle(e).position==='fixed'")
                            page.screenshot(path=OUT/f'career-directory-{room}-{w}-{lang}.png',animations='disabled')
                        start=page.locator('html').get_attribute('lang')
                        page.locator('#language').click()
                        assert page.locator('html').get_attribute('lang')!=start and page.url.endswith(f'/{room}/')
                        page.locator('#language').click()
                        assert page.locator('html').get_attribute('lang')==start
                page.locator('#voyage-nav a[href="/career/"]').click()
                assert page.url in ('https://career.light-year.space/','https://career.light-year.space/zh/','https://career.light-year.space/career/','https://career.light-year.space/career/zh/')
                assert page.locator('#voyage-nav a[aria-current="page"]').get_attribute('href')=='/career/'
                for path in path_routes:
                    page.goto('https://career.light-year.space/paths/')
                    page.locator(f'#paths a[href="/career/paths/{path}/"]').click()
                    assert page.url.endswith(f'/paths/{path}/') and page.locator('h1').is_visible()
                    assert page.locator('#career-compass-style').count()==0
                for project in ('business-performance','market-entry-project'):
                    page.goto('https://career.light-year.space/projects/')
                    page.locator(f'#projects a[href="/career/cases/{project}/"]').click()
                    assert page.url.endswith(f'/cases/{project}/') and page.locator('h1').is_visible()
                    assert page.locator('#career-compass-style').count()==0
                    assert page.locator('body').get_attribute('data-career-room')=='cases'
                    assert page.locator('body .voyage-stage').evaluate("e=>getComputedStyle(e).position==='fixed'")
                    assert page.locator('main a[download]').count()>=4
                    for project_width in (390,820,1440):
                        page.set_viewport_size({'width':project_width,'height':844 if project_width==390 else 900})
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(project,lang,project_width)
                        assert page.locator('h1').is_visible()
                        page.screenshot(path=OUT/f'{project}-{project_width}-{lang}.png',animations='disabled')
                        if project_width in (390,1440):verify_reading_edge(page,430,menu=False)
                    if project=='business-performance':
                        assert page.locator('.bp-figure svg').count()==4
                        assert page.locator('#bp-period option').count()==19
                        assert page.locator('#bp-country option').count()==28
                        original_period=page.locator('#bp-company-drill').inner_text()
                        page.locator('#bp-period').select_option('2022Q1')
                        assert page.locator('#bp-company-drill').inner_text()!=original_period
                        original_country=page.locator('#bp-market-drill').inner_text()
                        page.locator('#bp-country').select_option('IE')
                        assert page.locator('#bp-market-drill').inner_text()!=original_country
                        assert page.locator('a[download][href="europe-demand.csv"]').count()==1
                        assert page.locator('a[download][href="business-performance.xlsx"]').count()==1
                    else:
                        assert page.locator('figure.case-chart img').count()==5
                        assert page.locator('figure.case-chart img').evaluate_all("async imgs=>{await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.every(i=>i.complete&&i.naturalWidth>0)}")
                        detail=page.locator('details.case-chart-data').first
                        assert not detail.locator('table').is_visible()
                        detail.locator('summary').click()
                        assert detail.locator('table').is_visible()
                        detail.locator('summary').click()
                        assert page.locator('a[download][href="research-pack.zip"]').count()==1
                        assert page.locator('a[download][href="market-model.xlsx"]').count()==1
                    before_lang=page.locator('html').get_attribute('lang')
                    page.locator('#language').click()
                    assert page.locator('html').get_attribute('lang')!=before_lang
                    page.locator('#language').click()
                    assert page.locator('html').get_attribute('lang')==before_lang
                page.goto('https://career.light-year.space/projects/')
                page.locator('#projects a[href="/career/projects/profile/"]').click()
                assert page.url.endswith('/projects/profile/')
                assert page.locator('h1').inner_text()=='Isaac'
                assert page.locator('#voyage-nav a[aria-current="page"]').get_attribute('href')=='/career/projects/'
                assert page.locator('.rp-mini-bar svg rect').evaluate_all("a=>a.map(r=>r.getAttribute('width'))")==['100','18.8','81.2']
                assert page.locator('main a[href="/career/cases/business-performance/"]').count()==1
                assert page.locator('main a[href="/career/cases/market-entry-project/"]').count()==1
                assert page.locator('main a[download],main a[href^="mailto:"],main a[href^="tel:"]').count()==0
                for profile_width in (320,390,820,1440):
                    page.set_viewport_size({'width':profile_width,'height':844 if profile_width<=390 else 900})
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(profile_width,lang)
                    assert page.locator('.voyage-stage').evaluate("e=>getComputedStyle(e).position==='fixed'")
                    if profile_width in (390,1440):page.screenshot(path=OUT/f'career-profile-{lang}-{profile_width}.png',animations='disabled',full_page=True)
                    if profile_width in (390,1440):verify_reading_edge(page,390,menu=False)
                before=page.locator('html').get_attribute('lang')
                page.locator('#language').click()
                assert page.locator('html').get_attribute('lang')!=before
                page.locator('#language').click()
                assert page.locator('html').get_attribute('lang')==before
                page.goto('https://career.light-year.space/cases/')
                page.locator('#cases a[href="/career/cases/rollout/"]').click()
                baseline=page.locator('#rollout-result').inner_text()
                page.locator('#recovery').select_option('vendor')
                assert page.locator('#rollout-result').inner_text()!=baseline
                page.goto('https://career.light-year.space/cases/')
                page.locator('#cases a[href="/career/cases/margin/"]').click()
                assert page.url.endswith('/cases/margin/') and page.locator('h1').is_visible()
                page.goto('https://career.light-year.space/cases/')
                page.locator('#cases a[href="/career/cases/global-e-bridge/"]').click()
                assert page.url.endswith('/cases/global-e-bridge/') and page.locator('#bridge-form').is_visible()
                page.goto('https://career.light-year.space/cases/')
                page.locator('#cases a[href="/career/cases/sea-market-screen/"]').click()
                assert page.url.endswith('/cases/sea-market-screen/') and page.locator('#sea-gate').is_visible()
                page.goto('https://career.light-year.space/cases/')
                page.locator('main a[href="/career/evidence/"]').click()
                assert page.url.endswith('/evidence/') and page.locator('#count').inner_text()=='0 / 4'
                page.locator('#checks input').first.check()
                assert page.locator('#count').inner_text()=='1 / 4'
                page.locator('#clear').click()
                assert page.locator('#count').inner_text()=='0 / 4'
                assert not errors,errors
            print('Reviewed',host,lang,flush=True)
            page.close()
    browser.close()
