"""Verify original project-delivery lessons and all scenario figures at bilingual viewport sizes."""
from pathlib import Path
from urllib.parse import urlparse
import base64, mimetypes, re, html, hashlib, os, zipfile, csv
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/pm-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","planning":"planning/","control":"control/","evidence":"evidence/"}
EXPECTED={"baseline":(["9","0","48,000","7,000","0","48,000"],"2–6",9,3),
          "hold":(["12","2","48,000","7,000","8,000","56,000"],"2–9",12,3),
          "vendor":(["10","0","54,000","1,000","0","54,000"],"2–7",10,3),
          "training":(["12","2","50,000","5,000","8,000","58,000"],"2–9",12,1)}
def serve_fixture(r,path):
    if path in ("/","/zh/"):path="/learn"+path
    elif path.startswith(("/project-management/","/career-roadmap/")):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    return serve_fixture(r,url.path)

# Native anchor downloads bypass Playwright interception. Test the actual
# candidate HTML and bytes on an exact local HTTP origin, never production.
DOWNLOADS=("tasks.csv","budget.csv","expenses.csv","risks.csv","pm-evidence-practice.xlsx","pm-evidence-reference.xlsx")
DOWNLOAD_HTTP={"/project-management/":"learn/project-management/index.html","/project-management/evidence/":"learn/project-management/evidence/index.html",
    **{prefix+name:"learn/project-management/files/"+name for prefix in ("/learn/project-management/files/","/project-management/files/") for name in DOWNLOADS}}
@contextmanager
def download_server():
    requests=[]
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path=urlparse(self.path).path;local=DOWNLOAD_HTTP.get(path)
            if not local:self.send_error(404);return
            data=(ROOT/local).read_bytes()
            kind={".html":"text/html; charset=utf-8",".csv":"text/csv; charset=utf-8",".xlsx":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}[Path(local).suffix]
            requests.append((path,hashlib.sha256(data).hexdigest()))
            self.send_response(200);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(data)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(data)
        def log_message(self,*a):pass
    server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    try:yield f"http://127.0.0.1:{server.server_port}",requests
    finally:server.shutdown();server.server_close();thread.join()
def loopback_route(origin,r):
    u=urlparse(r.request.url)
    if u.scheme!="http" or u.netloc!=urlparse(origin).netloc:return r.abort()
    if u.path in DOWNLOAD_HTTP:return r.continue_()
    return serve_fixture(r,u.path)
def verify_downloads(page,local,origin,requests,lang,names,sheets):
    local.goto(origin+urlparse(page.url).path,wait_until="domcontentloaded")
    local.wait_for_function("document.documentElement.lang === "+repr(lang))
    for suffix in names:
        selector=f'a[download][href$="{suffix}"]'
        href=page.locator(selector).first.get_attribute("href")
        assert href in ("/learn/project-management/files/"+suffix,"/project-management/files/"+suffix)
        target=local.locator(selector).first
        assert target.get_attribute("href")==href
        if not target.is_visible():
            local.locator("details").filter(has=target).locator("summary").click()
        before=len(requests)
        with local.expect_download() as info:target.click()
        d=info.value
        assert d.suggested_filename==suffix
        assert d.url==origin+href,d.url
        actual=Path(d.path()).read_bytes();expected=(ROOT/"learn/project-management/files"/suffix).read_bytes()
        asha=hashlib.sha256(actual).hexdigest();esha=hashlib.sha256(expected).hexdigest()
        assert actual==expected,(lang,suffix,d.url,asha,esha)
        assert (href,esha) in requests[before:]
        if suffix.endswith(".xlsx"):
            with zipfile.ZipFile(d.path()) as z:
                assert "xl/workbook.xml" in z.namelist()
                assert len([n for n in z.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")])==sheets
        else:
            assert actual==(ROOT/"pm-src"/suffix).read_bytes()
        print(f"PM download {lang} {suffix}: {len(actual)} bytes SHA256 {asha}",flush=True)

def run():
    pages=list((ROOT/"learn/project-management").rglob("index.html"))
    assert len(pages)==4
    assert all('/learn/project-management/course.css' in f.read_text() for f in pages)
    with download_server() as (origin,requests),sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.getenv("CHROME_PATH","/usr/bin/google-chrome"),args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                dw=browser.new_context(viewport={"width":width,"height":844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True) if width==390 else None
                if dw:dw.route("**/*",lambda r:loopback_route(origin,r));local=dw.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/project-management/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("#library-nav a").count()==3
                    assert page.locator(".course-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/learn/project-management/","/learn/project-management/planning/","/learn/project-management/control/","/learn/project-management/evidence/"]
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
                        page.screenshot(path=str(OUT/f"pm-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":
                        assert page.locator(".route-card").count()==3
                        assert page.locator('.route-card a[href="/learn/project-management/evidence/"]').count()==1
                        assert page.locator(".pm-facts strong").all_text_contents()==["10","55,000","4,000"]
                        if width==390:verify_downloads(page,local,origin,requests,lang,DOWNLOADS[:4],0)
                    elif name=="evidence":
                        assert page.locator(".evidence-exercise").count()==5
                        assert page.locator(".evidence-exercise details[open]").count()==0
                        for detail in page.locator(".evidence-exercise details").all():detail.locator("summary").press("Enter")
                        assert page.locator(".evidence-exercise details[open]").count()==5
                        assert page.locator("#classify tbody td:last-child").all_text_contents()==["9","2","2","2"]
                        assert page.locator("#change tbody tr").inner_text().split()==["2023","Q2","2022","Q4","2"]
                        assert page.locator("#cutoff tbody tr").count()==3
                        assert "2027-06-30" in page.locator("#cutoff tbody tr").last.inner_text()
                        assert page.locator('.evidence-exercise pre.formula,.evidence-exercise .table-wrap').evaluate_all("els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')")
                        assert page.locator('a[href="https://career.light-year.space/cases/market-entry-project/milestones.csv"]').count()==1
                        assert page.locator('a[href="https://career.light-year.space/cases/market-entry-project/project-evidence.csv"]').count()==1
                        ref=page.locator('a[download][href$="pm-evidence-reference.xlsx"]')
                        assert not ref.is_visible()
                        page.locator("#evidence-reference summary").click()
                        assert ref.is_visible()
                        if width==390:verify_downloads(page,local,origin,requests,lang,DOWNLOADS[4:],5)
                        if width in (390,820,1440):
                            page.locator("#classify table").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"pm-evidence-classify-{lang}-{width}.png"),animations="disabled")
                    else:
                        assert page.locator("details").count()==3
                        for detail in page.locator("details").all():detail.locator("summary").click()
                        assert page.locator("details[open]").count()==3
                        src=(ROOT/"learn/project-management"/path/"index.html").read_text(encoding="utf-8")
                        original=[html.unescape(x) for x in re.findall(r'<pre class="formula"[^>]*><code>(.*?)</code></pre>',src,re.S)]
                        assert len(original)==2
                        assert page.locator("pre.formula code").all_text_contents()==original
                        assert page.locator("pre.formula").evaluate_all("""els=>els.every(e=>getComputedStyle(e).whiteSpace==='pre' && getComputedStyle(e.querySelector('code')).whiteSpace==='pre' && e.getBoundingClientRect().right<=innerWidth+1)""")
                        assert page.locator(".table-wrap").evaluate_all("""els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')""")
                        gantt=page.locator(".gantt-wrap")
                        assert gantt.is_visible()
                        if width<=390:
                            assert page.locator(".gantt-scroll-hint").is_visible()
                            assert gantt.evaluate("e=>e.scrollWidth>e.clientWidth")
                            assert gantt.evaluate("""e=>{e.scrollLeft=e.scrollWidth;return e.scrollLeft>0}""")
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                            gantt.evaluate("e=>e.scrollLeft=0")
                        if width in (390,820,1440):
                            fixed=sky.bounding_box()
                            page.locator("pre.formula").first.scroll_into_view_if_needed()
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            assert sky.bounding_box()==fixed
                            if (name,width,lang) in (("control",390,"zh-CN"),("planning",1440,"en")):
                                page.emulate_media(reduced_motion="no-preference")
                                toggle=page.locator("#library-sky-toggle")
                                toggle.wait_for(state="visible")
                                page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.sheet pre.formula').getBoundingClientRect().top+scrollY-180),behavior:'instant'})")
                                matrix=page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")
                                a=page.screenshot(path=str(OUT/f"pm-motion-{lang}-{width}-a.png"))
                                page.wait_for_timeout(5200)
                                b=page.screenshot(path=str(OUT/f"pm-motion-{lang}-{width}-b.png"))
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")!=matrix
                                changed=page.evaluate("""async ([a,b])=>{
                                    const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                    const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                                }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                                assert changed>.02,(lang,width,changed)
                                print(f"PM sky actual 5.2s pixel change {lang} {width}: {changed:.1%}")
                                assert sky.bounding_box()==fixed
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="true"
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="false"
                                page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                            page.screenshot(path=str(OUT/f"pm-{name}-formula-{lang}-{width}.png"),animations="disabled")
                            page.locator(".table-wrap").first.scroll_into_view_if_needed()
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            page.screenshot(path=str(OUT/f"pm-{name}-table-{lang}-{width}.png"),animations="disabled")
                            gantt.scroll_into_view_if_needed()
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            page.screenshot(path=str(OUT/f"pm-{name}-gantt-{lang}-{width}.png"),animations="disabled")
                        if name=="planning":
                            assert page.locator(".wbs-branch").count()==3
                            assert page.locator(".gantt-cell.critical").count()==9
                            assert page.locator(".gantt-cell.scheduled").count()==3
                            assert page.locator('[data-interval="B"]').inner_text()=="2–6"
                            if width in (390,820,1440):
                                page.locator(".wbs").scroll_into_view_if_needed()
                                page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                                page.screenshot(path=str(OUT/f"pm-wbs-{lang}-{width}.png"),animations="disabled")
                        else:
                            selector=page.locator("#pm-scenario")
                            keys=("finish","late","direct","headroom","loss","total")
                            for k,(vals,interval,crit,other) in EXPECTED.items():
                                selector.select_option(k)
                                assert [page.locator("#metric-"+x).inner_text() for x in keys]==vals
                                assert page.locator('[data-interval="B"]').inner_text()==interval
                                assert page.locator(".gantt-cell.critical").count()==crit
                                assert page.locator(".gantt-cell.scheduled").count()==other
                                if width in (390,820,1440) and k=="vendor":
                                    page.locator(".scenario-metrics").scroll_into_view_if_needed()
                                    page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                                    page.screenshot(path=str(OUT/f"pm-vendor-{lang}-{width}.png"),animations="disabled")
                                    gantt.scroll_into_view_if_needed()
                                    page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                                    page.screenshot(path=str(OUT/f"pm-vendor-gantt-{lang}-{width}.png"),animations="disabled")
                            selector.select_option("vendor")
                            page.locator("#language").click()
                            assert page.locator("html").get_attribute("lang")!=lang
                            assert selector.input_value()=="vendor" and page.locator("#metric-total").inner_text()=="54,000"
                            page.locator("#language").click()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/project-management/")
                page.locator(".route-card a").first.click()
                page.wait_for_url("**/project-management/planning/")
                assert page.locator(".wbs").is_visible()
                page.locator('.excel-pager a[href$="control/"]').click()
                page.wait_for_url("**/project-management/control/")
                assert page.locator("#pm-scenario").is_visible()
                if width==390:
                    page.goto(HOST+"/project-management/planning/?ref=example#main")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.locator("#learn-bookmark-action").click()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/project-management/planning/"]
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/project-management/planning/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-pm").click()
                    page.wait_for_url("**/project-management/")
                    page.locator("#library-menu").click()
                    page.locator('#library-nav a[data-library-link="courses"]').click()
                    page.wait_for_url("**/#courses")
                    assert page.locator("#open-pm").is_visible()
                    page.locator("#open-pm").click()
                    page.locator('.route-card a[href="/learn/project-management/evidence/"]').click()
                    page.wait_for_url("**/project-management/evidence/")
                    page.locator("#learn-bookmark-action").click()
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/project-management/evidence/"]
                    page.reload()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/project-management/evidence/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                assert not errors,errors
                if dw:dw.close()
                ctx.close()
        browser.close()
    print("48 bilingual responsive page checks, original four CSVs and two real-evidence workbook downloads, all WBS/Gantt rows, exact formulas and four decision scenarios, unified mast, local bookmarks and fixed visible motion verified.")
if __name__=="__main__":run()
