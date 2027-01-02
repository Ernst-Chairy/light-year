"""Bilingual SQL folio screenshot and existing interactions in a real browser."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, subprocess, sys, base64, os, hashlib
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/sql-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","basics":"basics/","joins":"joins/","analysis":"analysis/","quarterly":"quarterly/","market":"market/"}
COUNTS={"basics":5,"joins":5,"analysis":6,"quarterly":6,"market":5}
def serve_fixture(r,path):
    if path in ("/","/zh/"):path="/learn"+path
    elif path.startswith(("/sql/","/career-roadmap/")):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    return serve_fixture(r,url.path)

DOWNLOAD_NAMES=("rollout.sql","run_sql.py","answers.sql","quarterly.sql","quarterly-answers.sql","quarterly-brief.md","market.sql","market-answers.sql")
# Chromium's native <a download> requests bypass context.route(). Do not let a
# pre-merge check fetch unchanged or stale production files. Serve the exact
# same generated pages and their real download paths from a candidate-only
# loopback server; continue testing all other interactions on the public-shaped
# fixture above. Only these explicit public course files are served by HTTP.
DOWNLOAD_HTTP={
    "/sql/":"learn/sql/index.html",
    "/sql/analysis/":"learn/sql/analysis/index.html",
    "/sql/quarterly/":"learn/sql/quarterly/index.html",
    "/sql/market/":"learn/sql/market/index.html",
    **{prefix+name:"learn/sql/files/"+name for prefix in ("/learn/sql/files/","/sql/files/") for name in DOWNLOAD_NAMES},
}

@contextmanager
def candidate_download_server():
    requests=[]
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path=urlparse(self.path).path
            local=DOWNLOAD_HTTP.get(path)
            if not local:
                self.send_error(404);return
            data=(ROOT/local).read_bytes()
            suffix=Path(local).suffix
            kind={".sql":"application/sql",".py":"application/octet-stream",".md":"text/markdown; charset=utf-8",".html":"text/html; charset=utf-8"}[suffix]
            requests.append((path,hashlib.sha256(data).hexdigest()))
            self.send_response(200)
            self.send_header("Content-Type",kind)
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store")
            self.end_headers();self.wfile.write(data)
        def log_message(self,*args):pass
    server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}",requests
    finally:
        server.shutdown();server.server_close();thread.join()

def loopback_download_route(origin,r):
    url=urlparse(r.request.url)
    if url.scheme!="http" or url.netloc!=urlparse(origin).netloc:return r.abort()
    if url.path in DOWNLOAD_HTTP:return r.continue_()
    # CSS, scripts and fonts use the same checkout fixture, never live assets.
    return serve_fixture(r,url.path)

def verify_downloads(page,download_page,origin,requests,lang,names):
    # This must be the same actual generated page, not a test-created anchor.
    download_page.goto(origin+urlparse(page.url).path,wait_until="domcontentloaded")
    download_page.wait_for_function("document.documentElement.lang === "+repr(lang))
    for suffix in names:
        selector=f'a[download][href$="{suffix}"]'
        href=page.locator(selector).get_attribute("href")
        assert href in ("/learn/sql/files/"+suffix,"/sql/files/"+suffix),href
        assert download_page.locator(selector).get_attribute("href")==href
        before=len(requests)
        with download_page.expect_download() as info:
            download_page.locator(selector).click()
        download=info.value
        assert download.suggested_filename==suffix
        assert download.url==origin+href,download.url
        actual=download.path().read_bytes()
        expected=(ROOT/"learn/sql/files"/suffix).read_bytes()
        actual_sha=hashlib.sha256(actual).hexdigest()
        expected_sha=hashlib.sha256(expected).hexdigest()
        assert actual==expected,(lang,suffix,download.url,actual_sha,expected_sha)
        assert (href,expected_sha) in requests[before:],(lang,suffix,download.url,requests[before:])
        print(f"SQL download {lang} {suffix}: {download.url} {len(actual)} bytes SHA256 {actual_sha}",flush=True)

def run():
    subprocess.run([sys.executable,str(ROOT/"scripts/test_sql_runner.py")],check=True)
    pages=list((ROOT/"learn/sql").rglob("index.html"))
    assert len(pages)==6
    assert all('/learn/sql/course.css' in f.read_text() for f in pages)
    with candidate_download_server() as (download_origin,download_requests),sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.getenv("CHROME_PATH","/usr/bin/google-chrome"),args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                download_ctx=browser.new_context(viewport={"width":width,"height":844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True) if width==390 else None
                if download_ctx:
                    download_ctx.route("**/*",lambda r:loopback_download_route(download_origin,r))
                    download_page=download_ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/sql/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("#library-nav a").count()==3
                    assert page.locator(".course-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/learn/sql/","/learn/sql/basics/","/learn/sql/joins/","/learn/sql/analysis/","/learn/sql/quarterly/","/learn/sql/market/"]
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
                        page.screenshot(path=str(OUT/f"sql-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":
                        assert page.locator(".route-card").count()==5
                        assert page.locator('.route-card a[href="/learn/sql/quarterly/","/learn/sql/market/"]').count()==1
                        assert page.locator('.route-card a[href="/learn/sql/market/"]').count()==1
                        assert page.locator(".sql-schema>div").count()==6
                        assert page.locator(".sql-facts strong").all_text_contents()==["10","16 + 11","5"]
                    else:
                        assert page.locator(".query-sheet").count()==COUNTS[name]
                        for detail in page.locator(".query-sheet details").all():
                            detail.locator("summary").click()
                            assert detail.locator("pre code").is_visible()
                            assert detail.locator("pre code").evaluate("e=>getComputedStyle(e).whiteSpace==='pre'")
                            assert detail.locator(".table-wrap").is_visible()
                            assert detail.locator(".formula,.table-wrap").evaluate_all("""els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')""")
                        first=page.locator(".query-sheet details").first
                        first.locator(".copy-sql").click()
                        page.wait_for_function("!!document.querySelector('.copy-feedback').dataset.state")
                        assert first.locator(".copy-feedback").get_attribute("data-state") in ("copied","manual")
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                        if width in (390,820,1440):
                            fixed=sky.bounding_box()
                            first.locator(".formula").scroll_into_view_if_needed()
                            assert sky.bounding_box()==fixed
                            page.screenshot(path=str(OUT/f"sql-{name}-query-{lang}-{width}.png"),animations="disabled")
                            if (name,width,lang) in (("joins",390,"zh-CN"),("analysis",1440,"en")):
                                page.emulate_media(reduced_motion="no-preference")
                                toggle=page.locator("#library-sky-toggle")
                                toggle.wait_for(state="visible")
                                page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.query-sheet details[open] .formula').getBoundingClientRect().top+scrollY-180),behavior:'instant'})")
                                matrix=page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")
                                a=page.screenshot(path=str(OUT/f"sql-motion-{lang}-{width}-a.png"))
                                page.wait_for_timeout(5200)
                                b=page.screenshot(path=str(OUT/f"sql-motion-{lang}-{width}-b.png"))
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")!=matrix
                                changed=page.evaluate("""async ([a,b])=>{
                                    const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                    const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                                }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                                assert changed>.02,(lang,width,changed)
                                print(f"SQL sky actual 5.2s pixel change {lang} {width}: {changed:.1%}")
                                assert sky.bounding_box()==fixed
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="true"
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="false"
                                page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                            first.locator(".table-wrap").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"sql-{name}-result-{lang}-{width}.png"),animations="disabled")
                        if name=="basics":
                            assert page.locator("#read tbody tr").count()==5
                            assert "0" in page.locator("#self-overdue .result-count").inner_text()
                        elif name=="joins":
                            assert page.locator("#fanout tbody tr").inner_text().split()==["7","59000"]
                            assert page.locator("#left tbody tr").count()==5
                        elif name=="analysis":
                            assert page.locator("#reconcile tbody tr").inner_text().split()==["48000","31000","17000","48000","7000"]
                            assert page.locator("#running tbody tr").last.inner_text().split()==["5","2000","31000"]
                        elif name=="quarterly":
                            assert page.locator("#quarter-grain tbody tr").inner_text().split()==["19","19","2022Q1","2026Q3","19","0"]
                            assert page.locator("#quarter-keys tbody tr").first.inner_text().split()==["2022Q4","8091","139865","55842"]
                            assert page.locator("#quarter-join tbody tr").count()==19
                            assert page.locator("#quarter-join tbody tr").first.inner_text().split()==["2022Q1","76322","NULL","NULL","NULL","NULL","NULL"]
                            assert page.locator("#quarter-gap tbody tr").nth(1).inner_text().split()[-1]=="NULL"
                            assert page.locator("#quarter-roll tbody tr").first.inner_text().split()==["2022Q1","1","NULL","NULL","NULL"]
                            assert page.locator("#quarter-roll tbody tr").last.inner_text().split()[:4]==["2026Q3","4","1201816","44.56"]
                            assert page.locator("#quarter-brief tbody tr").first.inner_text().split()==["2026Q3","314073","5.04","42.26","42.63","1201816","44.56"]
                            assert page.locator('a[href="https://career.light-year.space/cases/business-performance/company-quarter.csv"]').count()==1
                            page.locator("#quarter-gap details summary").click()
                            assert not page.locator("#quarter-gap pre").is_visible()
                            page.locator("#quarter-gap details summary").click()
                            assert page.locator("#quarter-gap tbody tr").nth(1).inner_text().split()[-1]=="NULL"
                        elif name=="market":
                            assert page.locator("#market-grain tbody tr").inner_text().split()==["720","713","7"]
                            assert page.locator("#market-missing tbody tr").count()==7
                            assert page.locator("#market-common tbody tr").first.inner_text().split()==["MYS","2024","30659850"]
                            assert page.locator("#market-growth tbody tr").first.inner_text().split()==["VNM","9.97"]
                            assert page.locator("#market-negative tbody tr").inner_text().split()==["THA","2020","-0.86"]
                            assert page.locator('a[href="https://career.light-year.space/cases/market-entry-project/market-data.csv"]').count()==1
                    if width==390 and name in ("overview","analysis","quarterly","market"):
                        names=("rollout.sql","run_sql.py") if name=="overview" else ("answers.sql",) if name=="analysis" else ("quarterly.sql","run_sql.py","quarterly-answers.sql","quarterly-brief.md") if name=="quarterly" else ("market.sql","run_sql.py","market-answers.sql")
                        verify_downloads(page,download_page,download_origin,download_requests,lang,names)
                page.goto(HOST+"/sql/")
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator(".route-card a").first.click()
                page.wait_for_url("**/sql/basics/")
                assert page.locator(".query-sheet").count()==5
                page.locator('.excel-pager a[href$="joins/"]').click()
                page.wait_for_url("**/sql/joins/")
                assert page.locator(".query-sheet").count()==5
                if width==390:
                    page.goto(HOST+"/sql/basics/?ref=example#main")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.locator("#learn-bookmark-action").click()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/sql/basics/"]
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/sql/basics/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-sql").click()
                    page.wait_for_url("**/sql/")
                    page.locator("#library-menu").click()
                    page.locator('#library-nav a[data-library-link="courses"]').click()
                    page.wait_for_url("**/#courses")
                    assert page.locator("#open-sql").is_visible()
                    page.locator("#open-sql").click()
                    page.wait_for_url("**/sql/")
                    page.locator('.route-card a[href="/learn/sql/quarterly/","/learn/sql/market/"]').click()
                    page.wait_for_url("**/sql/quarterly/")
                    page.locator("#learn-bookmark-action").click()
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/sql/quarterly/"]
                    page.reload()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/sql/quarterly/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-sql").click()
                    page.locator('.route-card a[href="/learn/sql/market/"]').click()
                    page.wait_for_url("**/sql/market/")
                    page.locator("#learn-bookmark-action").click()
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/sql/market/"]
                    page.reload()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/sql/market/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                assert not errors,errors
                if download_ctx:download_ctx.close()
                ctx.close()
        browser.close()
    print("72 actual bilingual page checks; all original 16 plus six actual-quarter and five market result disclosures, copy feedback, original and new byte-identical downloads, original SQLite read-only runner, library mast, fixed visible motion, local bookmarks and bilingual navigation verified.")
if __name__=="__main__":run()
