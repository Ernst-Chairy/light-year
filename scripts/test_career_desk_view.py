"""Verify Career's original pathways, synthetic cases and ephemeral evidence checklist."""
from pathlib import Path
from urllib.parse import urlparse
import base64, mimetypes, re, html, csv, sqlite3
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
from test_career_poetic_nav import verify_reader_focus
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/desk-views"); OUT.mkdir(exist_ok=True)
HOST="https://career.light-year.space"
PAGES={"project":"paths/project/","management":"paths/management/","bi":"paths/bi/","finance":"paths/finance/","market-development":"paths/market-development/","margin":"cases/margin/","rollout":"cases/rollout/","evidence":"evidence/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("career.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith(("/paths/","/projects/","/cases/","/jobs/","/evidence/","/files/","/media/")):path="/career"+path
    if path=="/":path="/career/"
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
# Chrome can cancel a native attachment transfer when its HTTPS request is
# fulfilled by Playwright's interception layer. Keep the exact virtual-host
# HTTP-byte check and use a real loopback static server to exercise the same
# native authored anchor, with no mocked download response.
class QuietStatic(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def verify_native_download(page, href):
    assert href.startswith("/career/"),href
    expected=(ROOT/href.lstrip("/")).read_bytes()
    assert page.locator(f'a[download][href="{href}"]').count()>=1
    payload=page.evaluate("""async href=>{const r=await fetch(href);if(!r.ok)throw Error(r.status);return Array.from(new Uint8Array(await r.arrayBuffer()))}""",href)
    assert bytes(payload)==expected,href
    path=urlparse(page.url).path
    if not path.startswith("/career/"):path="/career"+path
    with ThreadingHTTPServer(("127.0.0.1",0),partial(QuietStatic,directory=str(ROOT))) as server:
        thread=Thread(target=server.serve_forever,daemon=True);thread.start()
        native=page.context.browser.new_page(accept_downloads=True,java_script_enabled=False)
        try:
            native.goto(f"http://127.0.0.1:{server.server_port}"+path)
            anchor=native.locator(f'a[download][href="{href}"]').first
            # Some original case downloads live inside closed worked-solution
            # disclosures. Open the native summaries in document order, as a
            # reader does; do not remove hidden state or force the link.
            for disclosure in anchor.locator("xpath=ancestor::details").all():
                if disclosure.get_attribute("open") is None:
                    disclosure.locator(":scope > summary").click()
                    assert disclosure.get_attribute("open") is not None,href
            assert anchor.is_visible(),href
            with native.expect_download() as info:anchor.click()
            assert info.value.suggested_filename==Path(href).name,href
            assert info.value.path().read_bytes()==expected,href
            print(f"Native HTTP download checked: {href}",flush=True)
        finally:
            native.close();server.shutdown();thread.join()
def verify_real_case(page, lang, width, native_download=True):
    source=ROOT/"career/cases/business-performance/company-quarter.csv"
    data={r["period"]:r for r in csv.DictReader(source.open()) if r["period"] in ("2025Q3","2026Q3")}
    assert len(data)==2
    page.goto(HOST+"/cases/",wait_until="domcontentloaded")
    page.locator('#cases a[href="/career/cases/global-e-bridge/"]').click()
    assert page.url.endswith("/cases/global-e-bridge/")
    page.wait_for_function("document.documentElement.lang === "+repr(lang))
    page.evaluate("document.fonts.ready")
    fields={"gmv":"gmv","revenue":"revenue","cogs":"cogs","gross":"gross_profit","rd":"rd","sales":"sales_marketing","ga":"ga","op":"operating_profit"}
    for key,column in fields.items():
        vals=page.locator(f'tr[data-key="{key}"] td').evaluate_all("es=>es.map(e=>Number(e.dataset.raw))")
        assert vals==[int(data[q][column]) for q in ("2025Q3","2026Q3")]
    # Run the actual SQL shown to the learner, independently using SQLite and original CSV.
    conn=sqlite3.connect(":memory:")
    cols=["period","gmv","revenue","cogs","gross_profit","rd","sales_marketing","ga","operating_profit"]
    conn.execute("CREATE TABLE company(period TEXT,"+",".join(x+" INTEGER" for x in cols[1:])+")")
    conn.executemany("INSERT INTO company VALUES("+",".join("?" for _ in cols)+")",[(q,*[int(data[q][x]) for x in cols[1:]]) for q in ("2025Q3","2026Q3")])
    sql=page.locator(".bridge-sql code").text_content()
    assert conn.execute(sql).fetchall()==[(35.01,42.26,78.37,79368.22,13925.78,-249.88,14994,14994)]
    conn.close()
    assert page.locator("#voyage-nav a[aria-current=page]").get_attribute("href")=="/career/cases/"
    assert page.locator("#career-poetic-mast").evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,lang)
    assert page.locator(".bridge-sheet").evaluate("e=>e.getBoundingClientRect().right<=innerWidth+1")
    if width in (390,1440):verify_reader_focus(page)
    storage=page.evaluate("JSON.stringify(localStorage)"); session=page.evaluate("JSON.stringify(sessionStorage)")
    requests=[];page.on("request",lambda r:requests.append((r.method,r.url,r.post_data)))
    assert page.locator(".bridge-answer[open]").count()==0
    page.locator("#bridge-check").click()
    assert page.locator(".bridge-feedback[data-result=empty]").count()==8
    page.locator("#q-gmv").fill("35.01");page.locator("#q-revenue").fill("0.42")
    page.locator('#q-meaning input[value=commission]').check()
    page.locator("#bridge-check").click()
    assert page.locator(".bridge-feedback[data-result=correct]").count()==1
    assert page.locator(".bridge-feedback[data-result=retry]").count()==2
    values={"gmv":"35.01","revenue":"42.26","ratio":"78.37","volume":"79368","mix":"13926","margin":"-249.88","op":"14994"}
    for key,val in values.items():page.locator("#q-"+key).fill(val)
    page.locator('#q-meaning input[value=identity]').check()
    page.locator("#bridge-check").click()
    assert page.locator(".bridge-feedback[data-result=correct]").count()==8
    assert "8 / 8" in page.locator("#bridge-score").inner_text()
    assert page.evaluate("JSON.stringify(localStorage)")==storage
    assert page.evaluate("JSON.stringify(sessionStorage)")==session
    if width in (390,1440):
        page.evaluate("""window.scrollTo({top:Math.max(0,document.querySelector('#bridge-form').getBoundingClientRect().top+scrollY-95),behavior:'instant'})""")
        page.screenshot(path=str(OUT/f"desk-global-e-answer-{lang}-{width}.png"))
    page.locator("#language").click();page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
    assert "8 / 8" in page.locator("#bridge-score").inner_text()
    assert page.locator("#q-gmv").input_value()=="35.01"
    assert "Correct" in page.locator("#f-gmv").inner_text() if lang=="zh-CN" else "正确" in page.locator("#f-gmv").inner_text()
    page.locator("#language").click();page.wait_for_function("document.documentElement.lang === "+repr(lang))
    page.locator("#bridge-form button[type=reset]").click()
    assert page.locator("#q-gmv").input_value()=="" and page.locator("#bridge-score").inner_text()==""
    assert page.locator('#q-meaning input:checked').count()==0
    page.locator(".bridge-answer summary").first.click()
    assert page.locator(".bridge-waterfall").is_visible()
    if width in (390,1440):
        page.evaluate("""window.scrollTo({top:Math.max(0,document.querySelector('#debrief').getBoundingClientRect().top+scrollY-90),behavior:'instant'})""")
        page.screenshot(path=str(OUT/f"desk-global-e-debrief-{lang}-{width}.png"))
    for detail in page.locator(".bridge-answer").all():
        if not detail.get_attribute("open") and not detail.evaluate("e=>e.open"):detail.locator("summary").click()
    assert page.locator(".bridge-answer[open]").count()==5
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    assert page.locator(".bridge-sql").evaluate("e=>e.getBoundingClientRect().right<=innerWidth+1")
    if width==390:
        for a in page.locator("a[download]").all():
            href=a.get_attribute("href")
            assert a.get_attribute("download") is not None
            payload=page.evaluate("""async href=>{const r=await fetch(href);if(!r.ok)throw Error(r.status);return Array.from(new Uint8Array(await r.arrayBuffer()))}""",href)
            assert bytes(payload)==(ROOT/href.lstrip("/")).read_bytes()
            if native_download:verify_native_download(page,href)
    # Language selection is the shared navigation preference, not a stored answer.
    assert all(method=="GET" and payload is None for method,url,payload in requests),requests
    page.reload(wait_until="domcontentloaded")
    assert page.locator("#q-gmv").input_value()=="" and page.locator("#bridge-score").inner_text()==""
    print(f"Global-e real-data case {lang} {width}px: public figures match CSV, SQLite eight calculations, 8 responses and reasoned solutions, reset and no saved answers",flush=True)

def verify_sea_case(page,lang,width,native_download=True):
    raw_csv=ROOT/"career/cases/market-entry-project/market-data.csv"
    original=list(csv.DictReader(raw_csv.open()))
    lookup={(x["iso3"],x["indicator"],x["year"]):x["value"] for x in original}
    assert len(lookup)==len(original)==720
    assert sum(bool(x["value"]) for x in original)==713
    page.goto(HOST+"/cases/",wait_until="domcontentloaded")
    links=page.locator('#cases a[href^="/career/cases/"]').evaluate_all("es=>es.map(e=>e.getAttribute('href'))")
    assert links==["/career/cases/rollout/","/career/cases/margin/","/career/cases/global-e-bridge/","/career/cases/sea-market-screen/"]
    page.locator('#cases a[href="/career/cases/sea-market-screen/"]').click()
    assert page.url.endswith("/cases/sea-market-screen/")
    page.wait_for_function("document.documentElement.lang === "+repr(lang));page.evaluate("document.fonts.ready")
    rows=page.locator("#sea-data tbody tr").evaluate_all("es=>es.map(e=>[e.dataset.iso,e.dataset.v21,e.dataset.v25,e.dataset.port24,e.dataset.port25])")
    assert len(rows)==5 and len({x[0] for x in rows})==5
    for code,a,b,c,d in rows:
        assert [a,b,c,d]==[lookup[code,"NV.IND.MANF.KD","2021"],lookup[code,"NV.IND.MANF.KD","2025"],lookup[code,"IS.SHP.GOOD.TU","2024"],lookup[code,"IS.SHP.GOOD.TU","2025"]]
        assert d==""
    assert page.locator("#sea-data tbody tr td:last-child span").all_text_contents()==["Missing" if lang=="en" else "缺失"]*5
    sector=list(csv.DictReader((ROOT/"career/cases/market-entry-project/sector-evidence.csv").open()))
    assert float(next(x["value"] for x in sector if x["metric"]=="Goods imports"))==455.01
    assert float(next(x["value"] for x in sector if x["metric"]=="Goods imports from China"))==186
    conn=sqlite3.connect(":memory:");conn.execute("CREATE TABLE wdi(iso3 TEXT, year TEXT, indicator TEXT, value TEXT)")
    conn.executemany("INSERT INTO wdi VALUES(?,?,?,?)",[(r["iso3"],r["year"],r["indicator"],r["value"]) for r in original])
    assert not conn.execute("SELECT iso3,year,indicator FROM wdi GROUP BY 1,2,3 HAVING COUNT(*)>1").fetchall()
    assert conn.execute(page.locator(".bridge-sql code").text_content()).fetchall()==[
        ("IDN",257.52,4.81,14.71,"PASS"),("MYS",102.26,4.36,30.66,"PASS"),("PHL",85.41,3.11,9.22,"CHECK"),("THA",116.34,-0.26,11.43,"CHECK"),("VNM",114.87,7.99,24.42,"PASS")
    ];conn.close()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    sheet=page.locator(".sea-data-sheet")
    assert sheet.evaluate("e=>getComputedStyle(e).overflowX==='auto' && e.getBoundingClientRect().right<=innerWidth+1")
    if width<=390:
        assert sheet.evaluate("e=>e.scrollWidth>e.clientWidth")
        assert sheet.evaluate("e=>{e.scrollLeft=e.scrollWidth;return e.scrollLeft>0}")
        assert sheet.locator("tbody tr th:first-child").first.evaluate("e=>getComputedStyle(e).position==='sticky' && getComputedStyle(e).backgroundColor==='rgb(25, 54, 75)'")
        sheet.evaluate("e=>e.scrollLeft=0")
    storage=page.evaluate("JSON.stringify(localStorage)");session=page.evaluate("JSON.stringify(sessionStorage)")
    requests=[];page.on("request",lambda r:requests.append((r.method,r.url,r.post_data)))
    actual=lambda:page.locator(".sea-result-row[data-pass=true]").evaluate_all("es=>es.map(e=>e.dataset.iso)")
    assert actual()==["IDN","MYS","VNM"]
    for key,expected in {"growth":["VNM"],"scale":["IDN"],"logistics":["MYS"],"balanced":["IDN","MYS","VNM"]}.items():
        page.locator(f'[data-preset="{key}"]').click()
        assert actual()==expected,(key,actual())
    page.locator("#sea-scale").select_option("300");assert actual()==[]
    page.locator("#sea-scale").select_option("0");page.locator("#sea-growth").select_option("none");page.locator("#sea-port").select_option("0")
    assert actual()==["IDN","MYS","PHL","THA","VNM"]
    page.locator('[data-preset="growth"]').click();assert actual()==["VNM"]
    if width in (390,820,1440):
        page.evaluate("""window.scrollTo({top:Math.max(0,document.querySelector('#screen').getBoundingClientRect().top+scrollY-90),behavior:'instant'})""")
        page.screenshot(path=str(OUT/f"desk-sea-screen-{lang}-{width}.png"))
    page.locator("#sea-check").click();assert page.locator("#sea-quiz .bridge-feedback[data-result=empty]").count()==6
    page.locator("#sea-q-cagr").fill("7.99");page.locator("#sea-q-missing").fill("0");page.locator('#sea-q-frontier input[value=VNM]').check()
    page.locator("#sea-check").click();assert page.locator("#sea-quiz .bridge-feedback[data-result=correct]").count()==1
    assert page.locator("#sea-quiz .bridge-feedback[data-result=retry]").count()==2
    for key,val in {"cagr":"7.99","scale":"2.24","missing":"5","import":"40.88"}.items():page.locator("#sea-q-"+key).fill(val)
    page.locator('#sea-q-frontier input[value="IDN,VNM"]').check()
    page.locator('#sea-q-decision input[value=diligence]').check()
    page.locator("#sea-check").click();assert page.locator("#sea-quiz .bridge-feedback[data-result=correct]").count()==6
    assert "6 / 6" in page.locator("#sea-score").inner_text()
    if width in (390,1440):
        page.evaluate("""window.scrollTo({top:Math.max(0,document.querySelector('#practice').getBoundingClientRect().top+scrollY-90),behavior:'instant'})""")
        page.screenshot(path=str(OUT/f"desk-sea-answers-{lang}-{width}.png"))
    assert page.evaluate("JSON.stringify(localStorage)")==storage and page.evaluate("JSON.stringify(sessionStorage)")==session
    page.locator("#language").click();page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
    assert actual()==["VNM"] and "6 / 6" in page.locator("#sea-score").inner_text()
    assert page.locator("#sea-q-cagr").input_value()=="7.99"
    page.locator("#language").click();page.wait_for_function("document.documentElement.lang === "+repr(lang))
    page.locator("#sea-quiz button[type=reset]").click();assert page.locator("#sea-score").inner_text()==""
    assert page.locator("#sea-q-cagr").input_value()=="" and page.locator("#sea-quiz input:checked").count()==0
    assert page.locator(".bridge-answer[open]").count()==0
    for summary in page.locator(".bridge-answer summary").all():summary.click()
    assert page.locator(".bridge-answer[open]").count()==5 and page.locator(".sea-gates-list dt").count()==3
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    if width in (390,1440):
        page.evaluate("""window.scrollTo({top:Math.max(0,document.querySelector('.sea-gates-list').getBoundingClientRect().top+scrollY-90),behavior:'instant'})""")
        page.screenshot(path=str(OUT/f"desk-sea-gates-{lang}-{width}.png"))
    if width==390:
        for a in page.locator("a[download]").all():
            href=a.get_attribute("href")
            payload=page.evaluate("""async href=>{const r=await fetch(href);if(!r.ok)throw Error(r.status);return Array.from(new Uint8Array(await r.arrayBuffer()))}""",href)
            assert bytes(payload)==(ROOT/href.lstrip("/")).read_bytes()
            if native_download:verify_native_download(page,href)
    assert all(method=="GET" and payload is None for method,url,payload in requests),requests
    page.reload(wait_until="domcontentloaded")
    assert actual()==["IDN","MYS","VNM"] and page.locator("#sea-score").inner_text()==""
    print(f"SEA market screen {lang} {width}px: 720 keys/713 source observations, exact five-country data and SQL, four presets/custom/empty result, six responses, three project gates, no saved answers",flush=True)

def run():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce",accept_downloads=True)
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                for name,path in PAGES.items():
                    page.goto(HOST+"/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    pathway=name in ("project","management","bi","finance","market-development")
                    if name in PAGES:
                        page.wait_for_function("document.body.classList.contains('voyage-enhanced')")
                        assert page.locator("#voyage-nav a").all_text_contents()==(["Career","Projects","Paths","Cases","Radar"] if lang=="en" else ["远航","项目","航线","案例","雷达"])
                        assert page.locator("#voyage-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/career/","/career/projects/","/career/paths/","/career/cases/","/career/jobs/"]
                        assert page.locator(".voyage-footer a").count()==0 and "Isaac Cheney" in page.locator(".voyage-footer").inner_text()
                        if name=="evidence":assert page.locator(".voyage-utility a[href='https://learn.light-year.space/']").count()==1
                        else:assert page.locator(".voyage-utility a[href='/career/evidence/']").count()==1
                        sky=page.locator(".voyage-stage")
                        assert sky.evaluate("e=>getComputedStyle(e).position==='fixed' && e.getBoundingClientRect().width===innerWidth && e.getBoundingClientRect().height===innerHeight")
                        assert page.locator(".voyage-scene").evaluate("e=>getComputedStyle(e).backgroundImage.includes('/career/media/career-night-lighthouse.webp')")
                        assert page.evaluate("""async()=>{const i=new Image();i.src='/career/media/career-night-lighthouse.webp';await i.decode();return [i.naturalWidth,i.naturalHeight]}""")==[1672,941]
                        assert page.locator(".voyage-beam").evaluate("e=>getComputedStyle(e).animationName==='none'")
                        assert page.locator("#voyage-motion").is_hidden()
                        header=page.locator(".voyage-navwrap").bounding_box()
                        expected_left=max(.078*width,(width-1250)/2) if width>1080 else (.06 if width>850 else .05 if width>760 else .056)*width
                        assert header["height"]==(82 if width>1080 else 74 if width>760 else 66),(width,header)
                        assert abs(header["x"]-expected_left)<2,(width,header)
                        assert abs(page.locator(".voyage-brand img").bounding_box()["width"]-(39 if width>850 else 34 if width>375 else 31))<.1
                        assert page.locator("#language").bounding_box()["height"]==42
                        if width<=900:
                            assert page.locator("#voyage-menu").is_visible() and page.locator("#voyage-nav").is_hidden()
                            page.locator("#voyage-menu").press("Enter")
                            assert page.locator("#voyage-nav").is_visible()
                            assert page.locator("#voyage-nav a").evaluate_all("es=>es.every(e=>e.getBoundingClientRect().left>=0&&e.getBoundingClientRect().right<=innerWidth+1)")
                            page.keyboard.press("Escape")
                            assert page.locator("#voyage-nav").is_hidden()
                        else:
                            assert page.locator("#voyage-nav").is_visible() and page.locator("#voyage-menu").is_hidden()
                        page.evaluate("document.activeElement.blur()")
                    else:
                        assert page.locator(".voyage-stage").count()==0
                        assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--desk-paper').trim()==='#eadfcb'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"career"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"desk-{name}-{lang}-{width}.png"),animations="disabled")
                    if pathway and width in (390,820,1440):
                        fixed=sky.bounding_box()
                        page.locator(".reader section.lesson").nth(1).scroll_into_view_if_needed()
                        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                        assert sky.bounding_box()==fixed
                        page.screenshot(path=str(OUT/f"desk-{name}-route-{lang}-{width}.png"),animations="disabled")
                        if (name,width,lang) in (("project",1440,"en"),("bi",390,"zh-CN")):
                            page.emulate_media(reduced_motion="no-preference")
                            toggle=page.locator("#voyage-motion");toggle.wait_for(state="visible")
                            page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.reader section.lesson:nth-of-type(2)').getBoundingClientRect().top+scrollY-150),behavior:'instant'})")
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            fixed=sky.bounding_box()
                            layers=page.locator(".voyage-water,.voyage-reflection,.voyage-beam")
                            phase=layers.evaluate_all("es=>es.map(e=>[getComputedStyle(e).transform,getComputedStyle(e).opacity])")
                            a=page.screenshot(path=str(OUT/f"desk-path-motion-{lang}-{width}-a.png"))
                            page.wait_for_timeout(5200)
                            b=page.screenshot(path=str(OUT/f"desk-path-motion-{lang}-{width}-b.png"))
                            changed=page.evaluate("""async ([a,b])=>{
                                const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                            }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                            assert changed>.018,(lang,width,changed)
                            after=layers.evaluate_all("es=>es.map(e=>[getComputedStyle(e).transform,getComputedStyle(e).opacity])")
                            assert all(x!=y for x,y in zip(phase,after)) and sky.bounding_box()==fixed
                            print(f"Career pathway sea actual 5.2s pixel change {lang} {width}: {changed:.1%}",flush=True)
                            page.mouse.click(3,200);assert page.locator(".voyage-spark").count()>=1
                            toggle.press("Enter");assert toggle.get_attribute("aria-pressed")=="true"
                            assert layers.evaluate_all("es=>es.every(e=>getComputedStyle(e).animationPlayState==='paused')")
                            toggle.press("Enter");assert toggle.get_attribute("aria-pressed")=="false"
                            page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                    if not pathway and width in (390,820,1440):
                        fixed=sky.bounding_box()
                        page.locator(".lab-form,.lab-work").first.scroll_into_view_if_needed()
                        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                        assert sky.bounding_box()==fixed
                        page.screenshot(path=str(OUT/f"desk-{name}-workbench-{lang}-{width}.png"),animations="disabled")
                        if (name,width,lang) in (("rollout",1440,"en"),("evidence",390,"zh-CN")):
                            page.emulate_media(reduced_motion="no-preference")
                            toggle=page.locator("#voyage-motion");toggle.wait_for(state="visible")
                            page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.lab-form,.lab-work').getBoundingClientRect().top+scrollY-150),behavior:'instant'})")
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            fixed=sky.bounding_box()
                            layers=page.locator(".voyage-water,.voyage-reflection,.voyage-beam")
                            phase=layers.evaluate_all("es=>es.map(e=>[getComputedStyle(e).transform,getComputedStyle(e).opacity])")
                            a=page.screenshot(path=str(OUT/f"desk-case-motion-{lang}-{width}-a.png"))
                            page.wait_for_timeout(5200)
                            b=page.screenshot(path=str(OUT/f"desk-case-motion-{lang}-{width}-b.png"))
                            changed=page.evaluate("""async ([a,b])=>{
                                const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                            }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                            assert changed>.018,(lang,width,changed)
                            after=layers.evaluate_all("es=>es.map(e=>[getComputedStyle(e).transform,getComputedStyle(e).opacity])")
                            assert all(x!=y for x,y in zip(phase,after)) and sky.bounding_box()==fixed
                            print(f"Career case/evidence sea actual 5.2s pixel change {lang} {width}: {changed:.1%}",flush=True)
                            page.mouse.click(3,200);assert page.locator(".voyage-spark").count()>=1
                            toggle.press("Enter");assert toggle.get_attribute("aria-pressed")=="true"
                            assert layers.evaluate_all("es=>es.every(e=>getComputedStyle(e).animationPlayState==='paused')")
                            toggle.press("Enter");assert toggle.get_attribute("aria-pressed")=="false"
                            page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                    if name=="evidence":
                        storage=page.evaluate("Object.keys(localStorage).sort()")
                        session=page.evaluate("JSON.stringify(sessionStorage)")
                        assert page.locator("input:not([type=checkbox]),textarea,input[type=file]").count()==0
                        assert page.locator("#count").inner_text()=="0 / 4"
                        assert page.locator("#checks input").count()==4
                        for route_name in ("project","management","bi","finance","market-development"):
                            page.locator("#track").select_option(route_name)
                            assert page.locator("#checks input").count()==4
                            page.locator("#checks input").nth(0).check()
                            assert page.locator("#count").inner_text()=="1 / 4"
                            assert page.locator("#progress").evaluate("e=>e.value===1 && e.max===4")
                            assert page.evaluate("Object.keys(localStorage).sort()")==storage
                            assert page.evaluate("JSON.stringify(sessionStorage)")==session
                        if width in (390,820,1440):
                            page.locator(".lab-work").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"desk-evidence-checked-{lang}-{width}.png"),animations="disabled")
                        page.locator("#track").select_option("project")
                        assert page.locator("#count").inner_text()=="1 / 4"
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                        assert page.locator("#count").inner_text()=="1 / 4"
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        page.locator("#clear").click()
                        assert page.locator("#count").inner_text()=="0 / 4"
                        assert page.locator("#checks input:checked").count()==0
                        assert set(page.evaluate("Object.keys(localStorage)"))-set(storage)<= {"light-year.language"}
                        assert page.evaluate("JSON.stringify(sessionStorage)")==session
                        page.locator("#checks input").first.check()
                        page.reload(wait_until="domcontentloaded")
                        assert page.locator("#count").inner_text()=="0 / 4"
                    else:
                        h2=re.findall(r'<h2\s+data-en="([^"]+)">(.*?)</h2>',source,re.S)
                        assert page.locator(".lesson h2").all_text_contents()==[html.unescape(x[0 if lang=="en" else 1]) for x in h2]
                        if width==390:
                            for link in page.locator("a[download]").all():
                                path=link.get_attribute("href")
                                verify_native_download(page,path)
                        if name=="market-development":
                            assert page.locator("#market-gates li").count()==4
                            assert page.locator("#market-metrics li").count()==4
                            assert page.locator(".market-path-check").count()==3
                            assert page.locator(".market-path-check[open]").count()==0
                            before=page.evaluate("JSON.stringify(sessionStorage)")
                            for summary in page.locator(".market-path-check summary").all():
                                summary.press("Enter")
                            assert page.locator(".market-path-check[open]").count()==3
                            open_before=page.locator(".market-path-check[open]").count()
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                            assert page.locator(".market-path-check[open]").count()==open_before
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                            assert page.evaluate("JSON.stringify(sessionStorage)")==before
                            assert page.locator('a[href="/career/cases/sea-market-screen/"]').count()==1
                            assert page.locator('a[href="/career/cases/market-entry-project/"]').count()==1
                            if width in (390,1440):
                                page.goto(HOST+"/paths/")
                                assert page.locator(".directory-rail li").count()==5
                                page.locator('#path-market-development a').click()
                                page.wait_for_url("**/paths/market-development/")
                                assert page.locator("#market-gates li").count()==4
                            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                        if name in ("margin","rollout"):
                            sheet=page.locator(".sheet")
                            expected_rows=4 if name=="margin" else 5
                            assert page.locator(".sheet tbody tr").count()==expected_rows
                            assert page.locator(".sheet tbody td").all_text_contents()==[html.unescape(v) for v in re.findall(r'<td>(.*?)</td>',source,re.S)]
                            assert sheet.evaluate("e=>getComputedStyle(e).overflowX==='auto' && e.getBoundingClientRect().right<=innerWidth+1")
                            if name=="margin" and width<=430:
                                assert sheet.evaluate("e=>e.scrollWidth>e.clientWidth")
                                assert sheet.evaluate("e=>{e.scrollLeft=e.scrollWidth;return e.scrollLeft>0}")
                                sheet.evaluate("e=>e.scrollLeft=0")
                            if width in (390,820,1440):
                                sheet.scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"desk-{name}-table-{lang}-{width}.png"),animations="disabled")
                            if name=="margin":
                                selector="#price";output="#margin-result";expected={"95":["21,000","5,100","24.29%","0"],"98":["21,360","5,460","25.56%","360"],"100":["21,600","5,700","26.39%","600"]};default="95";selected="98"
                            else:
                                selector="#recovery";output="#rollout-result";expected={"hold":["12","48,000","7,000","8,000","56,000"],"vendor":["10","54,000","1,000","0","54,000"],"training":["12","50,000","5,000","8,000","58,000"]};default="hold";selected="vendor"
                            for v,numbers in expected.items():
                                page.locator(selector).select_option(v)
                                result=page.locator(output).inner_text()
                                assert all(n in result for n in numbers),(v,result,numbers)
                                if width==390 and lang=="zh-CN" and v in ("hold","95"):
                                    page.locator(".lab-form").scroll_into_view_if_needed()
                                    page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                                    page.screenshot(path=str(OUT/f"desk-{name}-{v}-{lang}-{width}.png"),animations="disabled")
                            page.locator(selector).select_option(selected)
                            result=page.locator(output).inner_text()
                            if width in (390,820,1440):
                                page.locator(".lab-form").scroll_into_view_if_needed()
                                page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                                page.screenshot(path=str(OUT/f"desk-{name}-decision-{lang}-{width}.png"),animations="disabled")
                            page.locator(".lab-form button[type=reset]").click()
                            assert page.locator(selector).input_value()==default
                            page.wait_for_function("([sel,vals])=>vals.every(v=>document.querySelector(sel).textContent.includes(v))",arg=[output,expected[default]])
                        elif width==390:
                            a=page.locator(".reader .lesson a.step-link").first
                            target=a.get_attribute("href")
                            a.click()
                            assert page.url.endswith(target.replace("/career",""))
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                if width in (320,390,1440):
                    verify_real_case(page,lang,width)
                if width in (390,820,1440):
                    verify_sea_case(page,lang,width)
                if width==390:
                    for unaffected in ("","jobs/","jobs/briefings/"):
                        page.goto(HOST+"/"+unaffected,wait_until="domcontentloaded")
                        assert page.evaluate("!getComputedStyle(document.body).getPropertyValue('--desk-paper').trim()")
                assert not errors,errors
                ctx.close()
        browser.close()
    print("Career inner desk: 96 bilingual page/viewport combinations, seven original downloads, unchanged data and all simulated decisions, local-only checklists; six additional Global-e and six Southeast Asia real-data views; all five pathways, both real case tools and ephemeral checklist unified mast and genuine fixed sea motion.")
if __name__=="__main__":run()
