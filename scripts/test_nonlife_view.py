"""Browser checks for the dedicated Non-life folio: real published files and existing controls."""
from pathlib import Path
from urllib.parse import urlparse
import base64
import mimetypes
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/nonlife-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"/non-life/","directory":"/non-life/chapters/",
       "concept":"/non-life/models/frequency/","formulas":"/non-life/models/frequency/formulas/",
       "practice":"/non-life/models/frequency/practice/","lab":"/non-life/models/frequency/lab/","calculator":"/non-life/models/contract/lab/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname!="learn.light-year.space":
        return r.abort()
    path=url.path
    if path in ("/","/zh/"): path="/learn"+path
    elif path.startswith(("/non-life/","/career-roadmap/")): path="/learn"+path
    if path.endswith("/"): path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file(): return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def assert_layout(page,name,lang,width):
    assert page.locator("html").get_attribute("lang")==lang
    assert page.locator("h1").is_visible()
    assert page.locator(".course-nav a").count()==5
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
    assert page.locator(".library-sky").evaluate("e=>getComputedStyle(e).position==='fixed' && e.getBoundingClientRect().width===innerWidth && e.getBoundingClientRect().height===innerHeight")
    assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).backgroundImage.includes(matchMedia('(orientation:landscape)').matches?'/home/art/library-nebula-landscape.webp':'/home/art/library-nebula.webp') && getComputedStyle(e).animationName==='none'")
    assert page.locator("#library-sky-toggle").is_hidden()
    assert page.locator('link[href="/learn/non-life/course.css?v=4"]').count()==1
    assert page.locator("body").get_attribute("data-learn-sky")=="non-life"
    assert page.locator(".library-brand").inner_text()=="Light-year"
    header=page.locator(".library-navwrap").bounding_box()
    assert header["height"]==(82 if width>1080 else 74 if width>760 else 66),(name,lang,width,header)
    left=max(.078*width,(width-1250)/2) if width>1080 else (.06 if width>850 else .05 if width>760 else .056)*width
    assert abs(header["x"]-left)<2,(name,lang,width,header)
    assert abs(page.locator(".library-brand img").bounding_box()["width"]-(39 if width>850 else 34 if width>375 else 31))<.1
    assert page.locator("#language").bounding_box()["height"]==42
    assert page.locator("#language").inner_text()==("EN" if lang=="zh-CN" else "中")
    assert page.locator("#library-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==[("/zh/" if lang=="zh-CN" else "/")+"#bookmarks","/career-roadmap/",("/zh/" if lang=="zh-CN" else "/")+"#courses"]
    assert page.locator(".course-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/learn/non-life/"+p for p in ("","chapters/","tools/","practice/","revision/")]
    assert page.locator(".library-footer a").count()==0
    assert page.locator(".library-footer").inner_text()==page.evaluate("'© '+new Date().getFullYear()+' Isaac Cheney'")
    assert page.locator("#learn-bookmark-action").is_visible()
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
    if name=="overview":
        assert page.locator(".unit-card").count()==4
        assert page.locator(".unit-card .note").first.is_visible()
    if name=="directory": assert page.locator(".module-row:visible").count()==12
    if name in ("concept","formulas","practice"):
        assert page.locator(".lesson-path a").count()==4
    if name in ("formulas","practice"):
        assert page.locator(".katex").count()>0
        assert page.locator(".lesson-path a").count()==4
        assert page.locator(".katex-mathml math").count()==page.locator(".katex").count()
        assert page.locator(".equation").evaluate_all("""els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')""")
    if name=="practice": assert page.locator(".practice-card").count()==3
    if name=="lab": assert page.locator("#graph-lambda svg").is_visible()
    if name=="calculator": assert page.locator("#claim-calc").is_visible()
def run():
    assert len(list((ROOT/"learn/non-life").rglob("index.html")))==54
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                height=900 if width>=820 else 844
                ctx=browser.new_context(viewport={"width":width,"height":height},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                for name,path in PAGES.items():
                    page.goto(HOST+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.evaluate("document.fonts.ready")
                    assert_layout(page,name,lang,width)
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"nonlife-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="directory":
                        page.locator("#search").fill("107")
                        assert page.locator(".module-row:visible").count()==1
                        assert page.locator("#bayes").is_visible()
                        page.locator("#search").fill("")
                        assert page.locator(".module-row:visible").count()==12
                        page.locator("#frequency input.done-check").check()
                        assert "1 / 12" in page.locator("#count").inner_text()
                        page.locator("#reset").click()
                        assert "0 / 12" in page.locator("#count").inner_text()
                    elif name=="formulas" and width in (390,820,1440):
                        sky=page.locator(".library-sky")
                        fixed=sky.bounding_box()
                        page.locator(".equation").first.scroll_into_view_if_needed()
                        assert sky.bounding_box()==fixed
                        page.screenshot(path=str(OUT/f"nonlife-formula-detail-{lang}-{width}.png"),animations="disabled")
                        if (width,lang) in ((390,"zh-CN"),(1440,"en")):
                            page.emulate_media(reduced_motion="no-preference")
                            toggle=page.locator("#library-sky-toggle")
                            toggle.wait_for(state="visible")
                            page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.equation').getBoundingClientRect().top+scrollY-180),behavior:'instant'})")
                            initial_matrix=page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")
                            a=page.screenshot(path=str(OUT/f"nonlife-motion-{lang}-{width}-a.png"))
                            page.wait_for_timeout(5200)
                            b=page.screenshot(path=str(OUT/f"nonlife-motion-{lang}-{width}-b.png"))
                            assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")!=initial_matrix
                            changed=page.evaluate("""async ([a,b])=>{
                                const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                            }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                            assert changed>.02,(lang,width,changed)
                            print(f"Non-life sky actual five-second pixel change {lang} {width}: {changed:.1%}")
                            assert sky.bounding_box()==fixed
                            toggle.press("Enter")
                            assert toggle.get_attribute("aria-pressed")=="true"
                            assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                            toggle.press("Enter")
                            assert toggle.get_attribute("aria-pressed")=="false"
                            page.emulate_media(reduced_motion="reduce")
                            toggle.wait_for(state="hidden")
                    elif name=="practice":
                        page.locator(".practice-card summary").first.click()
                        assert page.locator(".practice-card details[open] .solution-body").first.is_visible()
                        assert page.locator(".practice-card details[open] output").first.inner_text().strip()
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                        if width in (390,820,1440):
                            page.locator(".practice-card details[open] .solution-body").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"nonlife-solution-{lang}-{width}.png"),animations="disabled")
                    elif name=="lab":
                        before=page.locator("#chart-lambda-out").inner_text()
                        page.locator("#chart-lambda").press("ArrowRight")
                        assert page.locator("#chart-lambda-out").inner_text()!=before
                        assert page.locator("#graph-lambda svg").is_visible()
                    elif name=="calculator":
                        page.locator('#claim-calc input[name="x"]').fill("700")
                        page.locator('#claim-calc button[type="submit"]').click()
                        assert page.locator("#claim-out").inner_text()=="320.00"
                        if width in (390,820,1440):
                            page.locator("#claim-calc").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"nonlife-calculator-result-{lang}-{width}.png"),animations="disabled")
                # Actual shared language control and route from overview through chapter.
                page.goto(HOST+PAGES["overview"])
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator(".course-nav a").nth(1).click()
                page.wait_for_url("**/non-life/chapters/")
                page.locator("#frequency .module-title").click()
                page.wait_for_url("**/non-life/models/frequency/")
                page.locator(".lesson-path a").nth(1).click()
                page.wait_for_url("**/non-life/models/frequency/formulas/")
                assert page.locator(".equation").count()>0
                if width==390:
                    # Every existing document uses the same live shell. Exercise both
                    # languages on all 54 URLs; no file content is rewritten.
                    paths=sorted((ROOT/"learn/non-life").rglob("index.html"))
                    for file in paths:
                        path="/"+str(file.parent.relative_to(ROOT/"learn"))+"/"
                        page.goto(HOST+path,wait_until="domcontentloaded")
                        page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                        page.locator("#learn-bookmark-action").wait_for(state="visible")
                        assert page.locator("h1").is_visible(),path
                        assert page.locator(".library-navwrap").bounding_box()["height"]==66,path
                        assert page.locator(".course-nav a").count()==5,path
                        assert page.locator("#library-nav a").count()==3,path
                        assert page.locator(".library-footer a").count()==0,path
                        assert page.locator(".library-sky").evaluate("e=>getComputedStyle(e).position==='fixed'"),path
                        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(path,lang)
                    # Actual existing route bookmark/return/removal, recent paths and
                    # the user's real Learn homepage entrance, all in isolated CI.
                    page.goto(HOST+PAGES["formulas"]+"?ref=example#main")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.locator("#learn-bookmark-action").click()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==[PAGES["formulas"]]
                    assert len(page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1'))"))==10
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")==PAGES["formulas"]
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-course").click()
                    page.wait_for_url("**/non-life/")
                    assert page.locator("h1").is_visible()
                    page.locator("#library-menu").click()
                    page.locator('#library-nav a[data-library-link="courses"]').click()
                    page.wait_for_url("**/#courses")
                    assert page.locator("#open-course").is_visible()
                assert not errors,errors
                ctx.close()
        browser.close()
    print("54-file family; 84 representative plus 108 bilingual mobile URL smoke checks, local progress/search/bookmarks, same mast, visible fixed sky and static KaTeX/interactive chart/solution verified.")
if __name__=="__main__":run()
