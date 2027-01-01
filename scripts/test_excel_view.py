"""Real browser checks for the existing Excel learning guide."""
from pathlib import Path
from urllib.parse import urlparse
import base64, mimetypes, zipfile, csv
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/excel-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","cleaning":"cleaning/","analysis":"analysis/","resources":"resources/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path in ("/","/zh/"):path="/learn"+path
    elif path.startswith(("/excel/","/career-roadmap/")):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    pages=list((ROOT/"learn/excel").rglob("index.html"))
    assert len(pages)==4
    assert all('/learn/excel/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                for name,path in PAGES.items():
                    page.goto(HOST+"/excel/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("#library-nav a").count()==3
                    assert page.locator(".course-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/learn/excel/","/learn/excel/cleaning/","/learn/excel/analysis/"]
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
                        page.screenshot(path=str(OUT/f"excel-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":
                        assert page.locator(".route-card").count()==2
                        page.locator("details summary").first.click()
                        assert page.locator('details[open] a[download]').is_visible()
                        if width==390:
                            for suffix in ("commercial-excel-practice.xlsx","commercial-excel-reference.xlsx","orders.csv","products.csv"):
                                with page.expect_download() as info:
                                    page.locator(f'a[download][href$="{suffix}"]').first.click()
                                download=info.value
                                assert download.suggested_filename==suffix
                                assert Path(download.path()).read_bytes()==(ROOT/"learn/excel/files"/suffix).read_bytes()
                                if suffix.endswith(".xlsx"):
                                    with zipfile.ZipFile(download.path()) as z:
                                        assert "xl/workbook.xml" in z.namelist()
                                        assert len([n for n in z.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")])==9
                                else:
                                    with open(download.path(),encoding="utf-8-sig",newline="") as f:assert len(list(csv.reader(f)))==(14 if suffix=="orders.csv" else 3)
                    if name in ("cleaning","analysis"):
                        assert page.locator(".formula").count()>=3
                        assert page.locator(".formula code").evaluate_all("es=>es.every(e=>getComputedStyle(e).whiteSpace==='pre')")
                        assert page.locator(".table-wrap").count()>=1
                        assert page.locator(".formula,.table-wrap").evaluate_all("""els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1 && getComputedStyle(e).overflowX==='auto')""")
                        page.locator("details summary").first.click()
                        assert page.locator("details[open]").count()>=1
                        if width in (390,820,1440):
                            fixed=sky.bounding_box()
                            page.locator(".formula").first.scroll_into_view_if_needed()
                            assert sky.bounding_box()==fixed
                            page.screenshot(path=str(OUT/f"excel-{name}-formula-{lang}-{width}.png"),animations="disabled")
                            if (name,width,lang) in (("cleaning",390,"zh-CN"),("analysis",1440,"en")):
                                page.emulate_media(reduced_motion="no-preference")
                                toggle=page.locator("#library-sky-toggle")
                                toggle.wait_for(state="visible")
                                page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.formula').getBoundingClientRect().top+scrollY-180),behavior:'instant'})")
                                matrix=page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")
                                a=page.screenshot(path=str(OUT/f"excel-motion-{lang}-{width}-a.png"))
                                page.wait_for_timeout(5200)
                                b=page.screenshot(path=str(OUT/f"excel-motion-{lang}-{width}-b.png"))
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")!=matrix
                                changed=page.evaluate("""async ([a,b])=>{
                                    const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                    const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                                }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                                assert changed>.02,(lang,width,changed)
                                print(f"Excel sky actual 5.2s pixel change {lang} {width}: {changed:.1%}")
                                assert sky.bounding_box()==fixed
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="true"
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="false"
                                page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                            page.locator(".table-wrap").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"excel-{name}-table-{lang}-{width}.png"),animations="disabled")
                            page.locator("details[open]").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"excel-{name}-answer-{lang}-{width}.png"),animations="disabled")
                    if name=="analysis":
                        assert page.locator(".bar-row").count()==2
                        assert page.locator(".bar-row strong").evaluate_all("""els=>els.every(e=>getComputedStyle(e).whiteSpace==='nowrap')""")
                    if name=="resources":
                        assert page.locator(".study-room").count()>=1
                        page.locator("details summary").first.click()
                        assert page.locator("details[open]").count()>=1
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/excel/")
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator(".route-card a").first.click()
                page.wait_for_url("**/excel/cleaning/")
                assert page.locator(".formula").count()>=3
                page.locator(".course-nav a").nth(2).click()
                page.wait_for_url("**/excel/analysis/")
                page.locator("details").filter(has=page.locator(".margin-visual")).locator("summary").click()
                assert page.locator(".margin-visual").is_visible()
                assert page.locator(".bar-row strong").all_text_contents()==["35.34%","27.29%"]
                assert page.locator(".bar-fill").first.bounding_box()["width"]>page.locator(".bar-fill").last.bounding_box()["width"]
                if width==390:
                    page.goto(HOST+"/excel/cleaning/?ref=example#main")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.locator("#learn-bookmark-action").click()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/excel/cleaning/"]
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/excel/cleaning/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-excel").click()
                    page.wait_for_url("**/excel/")
                    page.locator("#library-menu").click()
                    page.locator('#library-nav a[data-library-link="courses"]').click()
                    page.wait_for_url("**/#courses")
                    assert page.locator("#open-excel").is_visible()
                assert not errors,errors
                ctx.close()
        browser.close()
    print("48 responsive bilingual page checks; exact four downloads, original nine-sheet workbooks, formulas, tables and graph values, real bookmarks, gateway navigation and fixed visible sky verified.")
if __name__=="__main__":run()
