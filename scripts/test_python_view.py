"""Scoped real-browser check for the original Python study course."""
from pathlib import Path
from urllib.parse import urlparse
import base64,mimetypes,zipfile
from playwright.sync_api import sync_playwright
from test_design import serve
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/python-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","basics":"basics/","quality":"quality/","report":"report/","market":"market/"}
COUNTS={"basics":3,"quality":3,"report":2,"market":4}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path in ("/","/zh/"):path="/learn"+path
    elif path.startswith(("/python/","/career-roadmap/")):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f==ROOT/"learn/python/files/python-market-evidence.zip":
        assert f.is_file()
        return r.fulfill(status=200,body=f.read_bytes(),headers={"content-type":"application/zip","content-disposition":'attachment; filename="python-market-evidence.zip"'})
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    pages=list((ROOT/"learn/python").rglob("index.html"))
    assert len(pages)==5
    assert all('/learn/python/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                for name,path in PAGES.items():
                    page.goto(HOST+"/python/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("#library-nav a").count()==3
                    assert page.locator(".course-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/learn/python/","/learn/python/basics/","/learn/python/quality/","/learn/python/report/","/learn/python/market/"]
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
                        page.screenshot(path=str(OUT/f"python-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":
                        assert page.locator(".route-card").count()==4
                        assert page.locator(".sql-facts strong").all_text_contents()==["4","5","4","6","5","3"]
                    else:
                        assert page.locator("details").count()==COUNTS[name]
                        for detail in page.locator("details").all():
                            detail.locator("summary").click()
                            assert detail.locator("pre").is_visible()
                            assert detail.locator(".formula,.table-wrap").evaluate_all("""els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')""")
                        first=page.locator(".copy-sql").first
                        first.click()
                        page.wait_for_function("!!document.querySelector('.copy-feedback').dataset.state")
                        assert page.locator(".copy-feedback").first.get_attribute("data-state") in ("copied","manual")
                        if width in (390,820,1440):
                            fixed=sky.bounding_box()
                            page.locator("details[open] .formula").first.scroll_into_view_if_needed()
                            assert sky.bounding_box()==fixed
                            if (name,width,lang) in (("quality",390,"zh-CN"),("quality",1440,"en")):
                                page.emulate_media(reduced_motion="no-preference")
                                toggle=page.locator("#library-sky-toggle")
                                toggle.wait_for(state="visible")
                                page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.sheet details[open] .formula').getBoundingClientRect().top+scrollY-180),behavior:'instant'})")
                                matrix=page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")
                                a=page.screenshot(path=str(OUT/f"python-motion-{lang}-{width}-a.png"))
                                page.wait_for_timeout(5200)
                                b=page.screenshot(path=str(OUT/f"python-motion-{lang}-{width}-b.png"))
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")!=matrix
                                changed=page.evaluate("""async ([a,b])=>{
                                    const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                    const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                                }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                                assert changed>.02,(lang,width,changed)
                                print(f"Python sky actual 5.2s pixel change {lang} {width}: {changed:.1%}")
                                assert sky.bounding_box()==fixed
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="true"
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="false"
                                page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                            page.screenshot(path=str(OUT/f"python-{name}-code-{lang}-{width}.png"),animations="disabled")
                            if page.locator(".table-wrap:visible").count():
                                page.locator(".table-wrap:visible").last.scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"python-{name}-table-{lang}-{width}.png"),animations="disabled")
                        if name=="basics":
                            assert page.locator("#import tbody tr").count()==6
                            assert page.locator("#missing tbody tr").count()==3
                        elif name=="quality":
                            assert page.locator("#dedup strong").all_inner_texts()==["34000","31000","3000"]
                            assert page.locator("#fanout strong").all_inner_texts()==["5","7","59000"]
                            assert page.locator("#merge tbody tr").count()==5
                        elif name=="report":
                            assert page.locator("#forecast strong").all_inner_texts()==["48000","7000","2"]
                            assert page.locator("#forecast tbody tr").count()==5
                            assert page.locator("#running tbody").first.locator("tr").count()==4
                            assert page.locator(".cost-chart svg").is_visible()
                            if width in (390,820,1440):
                                page.locator(".cost-chart").scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"python-chart-{lang}-{width}.png"),animations="disabled")
                        elif name=="market":
                            assert page.locator("#market-coverage tbody tr").count()==9
                            assert page.locator("#market-pivot strong").all_inner_texts()==["80","75","5"]
                            assert page.locator("#market-ports tbody tr").count()==5
                            assert "30659850" in page.locator("#market-ports tbody").inner_text()
                            assert page.locator("#market-reconcile strong").all_inner_texts()==["9","80","5"]
                            if width==390:
                                page.locator("#learn-bookmark-action").click()
                                assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                                assert "/python/market/" in page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")
                                page.locator("#learn-bookmark-action").click()
                                assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="false"
                                archive=ROOT/"learn/python/files/python-market-evidence.zip"
                                assert page.locator('a[download][href$="python-market-evidence.zip"]').get_attribute("href")=="/learn/python/files/python-market-evidence.zip"
                                # Chromium's download request can leave Playwright's
                                # HTTPS route-interception context (observed canceled
                                # downloads). Verify the unchanged real page and actual
                                # click over the repository's real HTTP test server.
                                with serve(ROOT) as origin:
                                    real=browser.new_page(viewport={"width":width,"height":844},locale="zh-CN" if lang=="zh-CN" else "en-US",accept_downloads=True,reduced_motion="reduce")
                                    assert real.goto(origin+"/learn/python/market/").ok
                                    download_link=real.locator('a[download][href$="python-market-evidence.zip"]')
                                    assert download_link.is_visible()
                                    with real.expect_download() as info:download_link.click()
                                    assert info.value.path().read_bytes()==archive.read_bytes()
                                    real.close()
                    if width==390 and name=="overview":
                        with page.expect_download() as info:
                            page.locator('a[download][href$="python-practice.zip"]').click()
                        download=info.value
                        assert download.path().read_bytes()==(ROOT/"learn/python/files/python-practice.zip").read_bytes()
                        with zipfile.ZipFile(download.path()) as z:assert len(z.namelist())==9 and z.testzip() is None
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                    if name=="quality" and width in (320,390):
                        panels=page.locator("details[open] pre.formula")
                        layout=panels.evaluate_all("""els=>els.map(e=>[getComputedStyle(e).whiteSpace,getComputedStyle(e.querySelector('code')).whiteSpace,e.getBoundingClientRect().right,innerWidth,e.scrollWidth,e.clientWidth])""")
                        assert all(x[0]==x[1]=="pre" and x[2]<=x[3]+1 for x in layout),(lang,width,layout)
                        assert panels.evaluate_all("""els=>els.some(e=>e.scrollWidth>e.clientWidth+1)""")
                        long_panel=panels.filter(has_text="assert").first
                        assert long_panel.evaluate("e=>e.querySelector('code').textContent.includes('assert')")
                        source=(ROOT/"learn/python/quality/index.html").read_text(encoding="utf-8")
                        import re,html
                        original=[html.unescape(x) for x in re.findall(r'<pre class="formula"[^>]*><code>(.*?)</code></pre>',source,re.S)]
                        assert panels.locator("code").all_text_contents()==original
                        assert any("\n    " in code for code in original)
                        assert long_panel.evaluate("""e=>{e.scrollLeft=e.scrollWidth;return e.scrollLeft>0}""")
                        if width==390:
                            long_panel.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"python-quality-code-scrolled-{lang}-{width}.png"),animations="disabled")
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/python/")
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator(".route-card a").first.click()
                page.wait_for_url("**/python/basics/")
                assert page.locator("details").count()==3
                page.locator('.excel-pager a[href$="quality/"]').click()
                page.wait_for_url("**/python/quality/")
                assert page.locator("details").count()==3
                if width==390:
                    page.goto(HOST+"/python/basics/?ref=example#main")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.locator("#learn-bookmark-action").click()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/python/basics/"]
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/python/basics/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-python").click()
                    page.wait_for_url("**/python/")
                    page.locator("#library-menu").click()
                    page.locator('#library-nav a[data-library-link="courses"]').click()
                    page.wait_for_url("**/#courses")
                    assert page.locator("#open-python").is_visible()
                assert not errors,errors
                ctx.close()
        browser.close()
    print("60 actual bilingual route checks; eleven method disclosures, actual outcomes, code copy, original nine-member practice pack and new real-data archive actual download, language/navigation, local bookmarks, unified mast and fixed visible motion verified.")
if __name__=="__main__":run()
