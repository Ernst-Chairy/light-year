"""Validate every existing Power BI lesson, DAX source and slicer at bilingual viewport sizes."""
from pathlib import Path
from urllib.parse import urlparse
import base64,mimetypes,zipfile,json,html,re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/powerbi-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","model":"model/","measures":"measures/","dashboard":"dashboard/","quarterly":"quarterly/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path in ("/","/zh/"):path="/learn"+path
    elif path.startswith(("/power-bi/","/career-roadmap/")):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    archive=ROOT/"learn/power-bi/files/powerbi-practice.zip"
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        expected=json.loads(z.read("expected.json"))
    src=(ROOT/"learn/power-bi/measures/index.html").read_text(encoding="utf-8")
    original=[html.unescape(x) for x in re.findall(r'<pre class="formula"[^>]*><code>(.*?)</code></pre>',src,re.S)]
    assert len(original)==8
    pages=list((ROOT/"learn/power-bi").rglob("index.html"))
    assert len(pages)==5
    assert all('/learn/power-bi/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                for name,path in PAGES.items():
                    page.goto(HOST+"/power-bi/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("#library-nav a").count()==3
                    assert page.locator(".course-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/learn/power-bi/","/learn/power-bi/model/","/learn/power-bi/measures/","/learn/power-bi/dashboard/","/learn/power-bi/quarterly/"]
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
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"powerbi-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":
                        assert page.locator(".route-card").count()==4
                        assert page.locator(".sql-facts strong").all_text_contents()==["48000","31000","3"]
                        if width==390:
                            with page.expect_download() as info:page.locator('a[download]').click()
                            assert info.value.path().read_bytes()==archive.read_bytes()
                    elif name=="model":
                        assert page.locator(".bi-model").is_visible()
                        page.locator("details summary").click()
                        assert page.locator("details strong").all_inner_texts()==["5","7","59000"]
                        if width in (390,820,1440):
                            page.locator(".bi-model").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"powerbi-model-detail-{lang}-{width}.png"),animations="disabled")
                    elif name=="measures":
                        panes=page.locator("pre.formula")
                        assert panes.count()==8
                        assert panes.locator("code").all_text_contents()==original
                        assert panes.evaluate_all("""els=>els.every(e=>getComputedStyle(e).whiteSpace==='pre' && getComputedStyle(e.querySelector('code')).whiteSpace==='pre' && e.getBoundingClientRect().right<=innerWidth+1)""")
                        if width<=390:
                            assert panes.evaluate_all("""els=>els.some(e=>e.scrollWidth>e.clientWidth+1)""")
                            assert panes.nth(6).evaluate("""e=>{e.scrollLeft=e.scrollWidth;return e.scrollLeft>0}""")
                            panes.nth(6).evaluate("e=>e.scrollLeft=0")
                        if width in (390,820,1440):
                            fixed=sky.bounding_box()
                            panes.last.scroll_into_view_if_needed()
                            assert sky.bounding_box()==fixed
                            if (name,width,lang) in (("measures",390,"zh-CN"),("measures",1440,"en")):
                                page.emulate_media(reduced_motion="no-preference")
                                toggle=page.locator("#library-sky-toggle")
                                toggle.wait_for(state="visible")
                                page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.sheet pre.formula').getBoundingClientRect().top+scrollY-180),behavior:'instant'})")
                                matrix=page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")
                                a=page.screenshot(path=str(OUT/f"powerbi-motion-{lang}-{width}-a.png"))
                                page.wait_for_timeout(5200)
                                b=page.screenshot(path=str(OUT/f"powerbi-motion-{lang}-{width}-b.png"))
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")!=matrix
                                changed=page.evaluate("""async ([a,b])=>{
                                    const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                    const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                                }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                                assert changed>.02,(lang,width,changed)
                                print(f"Power BI sky actual 5.2s pixel change {lang} {width}: {changed:.1%}")
                                assert sky.bounding_box()==fixed
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="true"
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="false"
                                page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                            page.screenshot(path=str(OUT/f"powerbi-dax-{lang}-{width}.png"),animations="disabled")
                    elif name=="dashboard":
                        assert page.locator(".bi-chart").is_visible()
                        for state,values in expected.items():
                            page.locator("#status").select_option(state)
                            for key in ("budget","actual","forecast","delayed","done"):
                                assert page.locator("#"+key).inner_text()==f"{values[key]:,}"
                            assert page.locator("#ratio").inner_text()==f"{100*values['spend_ratio']:.1f}%"
                            assert page.locator("#evidence tr").count()==values["tasks"]
                            assert page.locator("#evidence .delayed-row").count()==values["delayed"]
                            assert page.locator("#bars .bi-task").count()==values["tasks"]
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                            if width in (390,820,1440) and state=="pending":
                                page.screenshot(path=str(OUT/f"powerbi-pending-{lang}-{width}.png"),animations="disabled")
                                page.locator(".bi-chart").scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"powerbi-chart-{lang}-{width}.png"),animations="disabled")
                                page.locator(".table-wrap").scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"powerbi-evidence-{lang}-{width}.png"),animations="disabled")
                        page.locator("#status").select_option("pending")
                        page.locator("#language").click()
                        assert page.locator("#status").input_value()=="pending"
                        assert page.locator("#forecast").inner_text()=="11,000"
                        page.locator("#language").click()
                        page.locator("#status").select_option("all")
                    elif name=="quarterly":
                        assert page.locator("pre.formula").count()==9
                        assert page.locator("#bi-quarter-select option").count()==19
                        assert page.locator("#bi-q-revenue").inner_text()=="314,073"
                        assert page.locator("#bi-q-prior").inner_text()=="220,779"
                        assert page.locator("#bi-q-yoy").inner_text()=="42.26%"
                        assert page.locator("#bi-q-margin").inner_text()=="42.63%"
                        assert page.locator("#bi-q-opmargin").inner_text()=="10.21%"
                        assert page.locator("#bi-q-delta").inner_text()=="-2.50"
                        assert page.locator("#bi-q-source").get_attribute("href").endswith("global-e-continues-gmv-revenue-and-profit-growth-third-quarter")
                        page.locator("#bi-quarter-select").select_option("2022Q1")
                        assert page.locator("#bi-q-revenue").inner_text()=="76,322"
                        assert page.locator("#bi-q-prior").inner_text()=="—"
                        assert page.locator("#bi-q-yoy").inner_text()=="—"
                        assert page.locator("#bi-q-delta").inner_text()=="—"
                        assert page.locator("#bi-quarter-bars .bi-track i").count()==1
                        page.locator("#language").click()
                        assert page.locator("#bi-quarter-select").input_value()=="2022Q1"
                        assert page.locator("#bi-q-yoy").inner_text()=="—"
                        page.locator("#language").click()
                        page.locator("#bi-quarter-select").select_option("2025Q3")
                        assert page.locator("#bi-q-revenue").inner_text()=="220,779"
                        assert page.locator("#bi-quarter-bars .bi-track i").count()==2
                        assert page.locator("#bi-q-source").get_attribute("href").endswith("global-e-reports-third-quarter-2025-results")
                        assert page.locator('a[download]').get_attribute('href')=="/learn/power-bi/files/powerbi-quarterly.zip"
                        page.locator("details summary").all()[4].press("Enter")
                        assert "865,159" in page.locator("details").last.inner_text()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/power-bi/")
                page.locator(".route-card a").first.click()
                page.wait_for_url("**/power-bi/model/")
                assert page.locator(".bi-model").is_visible()
                page.locator('.excel-pager a[href$="measures/"]').click()
                page.wait_for_url("**/power-bi/measures/")
                assert page.locator("pre.formula").count()==8
                if width==390:
                    page.goto(HOST+"/power-bi/model/?ref=example#main")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.locator("#learn-bookmark-action").click()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/power-bi/model/"]
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/power-bi/model/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-powerbi").click()
                    page.wait_for_url("**/power-bi/")
                    page.locator("#library-menu").click()
                    page.locator('#library-nav a[data-library-link="courses"]').click()
                    page.wait_for_url("**/#courses")
                    assert page.locator("#open-powerbi").is_visible()
                assert not errors,errors
                ctx.close()
        browser.close()
    print("60 bilingual responsive page checks; all eight original DAX texts/indentation, real archive download, model reconciliation and all four actual dashboard filters with verified data; unified mast, local bookmarks and fixed visible motion verified.")
if __name__=="__main__":run()
