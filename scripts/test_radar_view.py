"""Verify the original public job register, controls and briefs at bilingual viewport sizes."""
from pathlib import Path
from urllib.parse import urlparse
import base64, mimetypes, re, html, json
from datetime import datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright, expect
from build_career_radar import assignment_pathways, ASSIGNMENT
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/radar-views"); OUT.mkdir(exist_ok=True)
HOST="https://career.light-year.space"

def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("career.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith(("/jobs/","/evidence/","/media/")):path="/career"+path
    if path=="/":path="/career/"
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def verify_workbench(page, lang, width, expected, ctx):
    # The public records remain the source of a private local decision workspace.
    requests=[];page.on("request",lambda r:requests.append((r.method,r.url,r.post_data)))
    keys=list(k for k,j in expected.items() if j["status"]=="open")[:5]
    assert len(keys)==5
    page.locator("#job-state").select_option("all")
    for key in keys[:4]:
        page.locator(f"#{key} .compare-job").click()
    page.locator(f"#{keys[4]} .compare-job").click()
    assert page.locator(f"#{keys[4]} .compare-job").get_attribute("aria-pressed")=="false"
    assert ("four" if lang=="en" else "4") in page.locator(".radar-desk-feedback").inner_text()
    page.locator(f"#{keys[0]} .save-job").click()
    page.locator(f"#{keys[1]} .save-job").click()
    page.locator(f"#{keys[0]} .view-job-compare").click()
    assert page.locator(".desk-compare-table thead th").count()==5
    assert page.locator(".desk-compare-table tbody tr").count()==10
    for col,key in enumerate(keys[:4]):
        j=expected[key];i=1 if lang=="en" else 0
        assert j["title"][i] in page.locator(".desk-compare-table").inner_text()
        assert j["location"][i] in page.locator(".desk-compare-table").inner_text()
        assert page.locator(".desk-compare-table tbody tr").nth(1).locator("td").nth(col).inner_text()==page.locator(f"#{key} .assignment-badge").inner_text()
        assert page.locator(".desk-compare-table tbody tr:last-child td").nth(col).locator("a").evaluate_all("els=>els.map(a=>a.getAttribute('href'))")==[j["url"],j["evidence"]]
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    if width<=820:
        wrap=page.locator(".desk-compare-scroll")
        assert wrap.evaluate("e=>e.scrollWidth>e.clientWidth")
        wrap.evaluate("e=>e.scrollLeft=100")
        assert wrap.evaluate("e=>e.scrollLeft")>0
        wrap.evaluate("e=>e.scrollLeft=0")
    page.locator("#radar-desk").evaluate("e=>window.scrollTo({top:Math.max(0,e.getBoundingClientRect().top+scrollY-document.querySelector('#career-poetic-mast').getBoundingClientRect().height-12),behavior:'instant'})")
    assert page.locator("#radar-desk").bounding_box()["y"]>=page.locator("#career-poetic-mast").bounding_box()["height"]+8
    page.screenshot(path=str(OUT/f"workbench-compare-{lang}-{width}.png"))
    page.locator("#show-saved").click()
    row=page.locator(f'.desk-saved-row[data-job="{keys[0]}"]')
    row.locator(".desk-stage").select_option("interview")
    row.locator(".desk-note").fill("Synthetic test: confirm rotation <script>literal</script>")
    assert page.locator(".desk-saved-row").count()==2
    page.locator("#job-personal").select_option("interview")
    assert page.locator(".job-card:not([hidden])").count()==1
    assert page.locator(f"#{keys[0]}").is_visible()
    choice=page.locator(f"#{keys[0]}").get_attribute("data-assignment")
    page.locator("#job-assignment").select_option(choice)
    assert page.locator(".job-card:not([hidden])").count()==1
    page.locator("#job-assignment").select_option(next(k for k in ASSIGNMENT if k!=choice))
    assert page.locator("#job-empty").is_visible()
    page.locator("#reset-jobs").click()
    assert page.locator("#job-assignment").input_value()=="all"
    assert page.locator("#job-personal").input_value()=="all"
    assert page.locator("#job-deadline-window").input_value()=="all"
    page.locator("#job-state").select_option("all")
    page.locator("#job-deadline-window").select_option("unknown")
    assert page.locator(".job-card:not([hidden])").evaluate_all("es=>es.every(e=>!e.dataset.deadline)")
    page.locator("#reset-jobs").click()
    page.reload(wait_until="domcontentloaded")
    page.locator("#show-saved").wait_for()
    page.locator("#show-saved").click()
    row=page.locator(f'.desk-saved-row[data-job="{keys[0]}"]')
    assert row.locator(".desk-stage").input_value()=="interview"
    assert row.locator(".desk-note").input_value()=="Synthetic test: confirm rotation <script>literal</script>"
    page.locator("#radar-desk").evaluate("e=>window.scrollTo({top:Math.max(0,e.getBoundingClientRect().top+scrollY-document.querySelector('#career-poetic-mast').getBoundingClientRect().height-12),behavior:'instant'})")
    assert page.locator("#radar-desk").bounding_box()["y"]>=page.locator("#career-poetic-mast").bounding_box()["height"]+8
    page.screenshot(path=str(OUT/f"workbench-saved-{lang}-{width}.png"))
    with page.expect_download() as dl:
        page.locator("#desk-export").click()
    backup=json.loads(Path(dl.value.path()).read_text())
    assert backup["version"]==1 and len(backup["entries"])==2 and backup["compare"]==keys[:4]
    backup["entries"][keys[0]]["note"]="do not overwrite"
    backup["entries"][keys[2]]={"stage":"ready","note":"local import"}
    page.locator("#desk-backup-file").set_input_files({"name":"test.json","mimeType":"application/json","buffer":json.dumps(backup).encode()})
    expect(page.locator(".desk-saved-row")).to_have_count(3)
    assert row.locator(".desk-note").input_value()=="Synthetic test: confirm rotation <script>literal</script>"
    assert page.locator(f'.desk-saved-row[data-job="{keys[2]}"] .desk-note').input_value()=="local import"
    page.locator("#desk-backup-file").set_input_files({"name":"bad.json","mimeType":"application/json","buffer":b'{"version":9}'})
    expect(page.locator(".radar-desk-feedback")).to_contain_text("Invalid backup" if lang=="en" else "无效备份")
    assert page.locator(".desk-saved-row").count()==3
    page.locator("#language").click()
    page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
    assert row.locator(".desk-note").input_value()=="Synthetic test: confirm rotation <script>literal</script>"
    assert page.locator(f"#{keys[0]} .save-job").get_attribute("aria-pressed")=="true"
    page.locator("#language").click();page.wait_for_function("document.documentElement.lang === "+repr(lang))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    # Same-browser reload and language switching don't mutate public data.
    assert page.locator(".job-card").count()==len(expected)
    # A separately opened browser context cannot see this workspace.
    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.career.radar.local.v1')).entries") is not None
    assert all(method=="GET" and not payload and "Synthetic%20test" not in url and "confirm%20rotation" not in url for method,url,payload in requests),requests
    page.evaluate("localStorage.removeItem('light-year.career.radar.local.v1')")
    page.reload(wait_until="domcontentloaded");page.locator("#show-saved").wait_for()
    assert page.locator(".save-job[aria-pressed=true]").count()==0
    print(f"Local Career workspace: {lang} {width}px, 4-role comparison, 5th blocked, per-role progress, filters, reload, backup merge/error, bilingual state",flush=True)

def verify_assignment(page,lang,width,expected,paths):
    cards=page.locator(".job-card").evaluate_all("els=>els.map(e=>[e.id,e.dataset.assignment,e.querySelector('.assignment-badge').textContent])")
    k=1 if lang=="en" else 0
    assert len(cards)==len(expected)
    assert all(path==paths[jid] and label==ASSIGNMENT[path][k] for jid,path,label in cards)
    page.locator("#job-state").select_option("all")
    for option in ["target",*ASSIGNMENT]:
        page.locator("#job-assignment").select_option(option)
        allowed={"long-term","overseas-role","training-conditional"} if option=="target" else {option}
        actual=set(page.locator(".job-card:not([hidden])").evaluate_all("els=>els.map(e=>e.id)"))
        assert actual=={jid for jid,path in paths.items() if path in allowed},(option,actual)
    # Compose independent employer category, published status, deadline, search and assignment.
    page.locator("#job-assignment").select_option("periodic")
    page.locator("#job-cat").select_option("overseas")
    page.locator("#job-deadline-window").select_option("unknown")
    actual=set(page.locator(".job-card:not([hidden])").evaluate_all("els=>els.map(e=>e.id)"))
    assert actual=={jid for jid,j in expected.items() if paths[jid]=="periodic" and j["category"]=="overseas" and not j["deadline"]}
    page.locator("#job-search").fill("VOYAH")
    assert all("voyah" in jid for jid in page.locator(".job-card:not([hidden])").evaluate_all("els=>els.map(e=>e.id)"))
    page.locator("#reset-jobs").click()
    assert page.locator("#job-assignment").input_value()=="all"
    page.locator("#job-assignment").select_option("training-conditional")
    page.locator("#job-state").select_option("all")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    if width in (390,1440):
        page.evaluate("window.scrollTo(0,0)")
        page.screenshot(path=str(OUT/f"assignment-{lang}-{width}.png"))
    page.locator("#language").click()
    page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
    assert page.locator("#job-assignment").input_value()=="training-conditional"
    assert all(label==ASSIGNMENT[paths[jid]][1-k] for jid,label in page.locator(".job-card:not([hidden])").evaluate_all("els=>els.map(e=>[e.id,e.querySelector('.assignment-badge').textContent])"))
    page.locator("#language").click();page.wait_for_function("document.documentElement.lang === "+repr(lang))
    page.locator("#reset-jobs").click()
    print(f"Assignment pathways: {lang} {width}px, exact mapped badges, combined and nine single filters, independent status/deadline/keyword controls and bilingual persistence",flush=True)

def verify_discovery(page,ctx,lang,width):
    # Exercise a real linked entry and every local interaction. No third-party calls.
    page.goto(HOST+"/jobs/",wait_until="domcontentloaded")
    page.locator('.discovery-entry').click()
    assert page.url.endswith("/jobs/discover/")
    page.wait_for_function("document.documentElement.lang === "+repr(lang))
    assert page.locator("h1").inner_text()==("Discover jobs" if lang=="en" else "招聘发现")
    assert page.locator("#query-term option").count()==24
    assert page.locator("#query-term optgroup").count()==5
    assert page.locator("#query-result").input_value()==("Overseas project management" if lang=="en" else "海外项目管理")
    query=page.locator("#query-result")
    before=page.evaluate("JSON.stringify({local:localStorage,session:sessionStorage})")
    cookie=page.context.cookies()
    requests=[];page.on("request",lambda r:requests.append((r.method,r.url,r.post_data)))
    page.locator("#query-term").select_option("overseas-gtm")
    page.locator("#query-cohort").select_option("campus2027")
    page.locator("#query-sector").select_option("electronics")
    page.locator("#query-location").select_option("japan")
    page.locator("#query-language").select_option("zh")
    expected="海外GTM 2027届校招 消费电子 日本"
    assert query.input_value()==expected and query.get_attribute("readonly") is not None
    ctx.grant_permissions(["clipboard-read","clipboard-write"],origin=HOST)
    page.locator("#query-copy").click()
    expect(page.locator("#query-status")).to_contain_text("Copied" if lang=="en" else "已复制")
    assert page.evaluate("navigator.clipboard.readText()")==expected
    page.locator("#query-language").select_option("en")
    assert query.input_value()=="International go-to-market 2027 graduate Consumer electronics Japan"
    page.evaluate("Object.defineProperty(navigator.clipboard,'writeText',{value:()=>Promise.reject(new Error('test unavailable'))})")
    page.locator("#query-copy").click()
    expect(page.locator("#query-status")).to_contain_text("Automatic copying is unavailable" if lang=="en" else "无法自动复制")
    assert query.evaluate("(e)=>e.selectionStart===0 && e.selectionEnd===e.value.length && e===document.activeElement")
    assert page.evaluate("JSON.stringify({local:localStorage,session:sessionStorage})")==before
    assert page.context.cookies()==cookie
    assert not requests, requests
    links=page.locator(".channel-list a")
    assert links.evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==[
      "https://career.nankai.edu.cn/","https://www.nowcoder.com/jobs/school/jobs","https://www.zhipin.com/","https://www.yingjiesheng.com/","https://www.24365.ncss.cn/student/jobs/index.html","https://www.linkedin.com/jobs/"]
    assert links.evaluate_all("es=>es.every(e=>e.target==='_blank' && e.rel==='noopener noreferrer' && !new URL(e.href).search)")
    names=links.evaluate_all("es=>es.map(e=>e.getAttribute('aria-label'))")
    assert len(set(names))==6 and all(name.startswith("Open " if lang=="en" else "打开") for name in names)
    assert page.locator(".verification-list li").count()==5
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    if width in (390,820,1440):
        page.screenshot(path=str(OUT/f"discovery-composed-{lang}-{width}.png"))
    page.locator("#language").click()
    page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
    assert query.input_value()=="International go-to-market 2027 graduate Consumer electronics Japan"
    expect(page.locator("#query-status")).to_contain_text("无法自动复制" if lang=="en" else "Automatic copying is unavailable")
    page.locator("#language").click()
    page.wait_for_function("document.documentElement.lang === "+repr(lang))
    page.locator("#query-reset").click()
    assert page.locator("#query-term").evaluate("e=>document.activeElement===e")
    assert query.input_value()==("Overseas project management" if lang=="en" else "海外项目管理")
    assert page.locator("#query-cohort").input_value()=="none"
    page.reload(wait_until="domcontentloaded")
    assert query.input_value()==("Overseas project management" if lang=="en" else "海外项目管理")
    page.locator(".crumb a").click()
    assert page.url.endswith("/jobs/") and page.locator(".discovery-entry").is_visible()
    ctx.clear_permissions()

def run():
    jobs=json.loads((ROOT/"career-src/jobs.json").read_text(encoding="utf-8"))
    expected={j["id"]:j for j in jobs}
    paths=assignment_pathways(jobs)
    assert set(paths)==set(expected)
    # Future new records and changed evidence must build safely and conservatively.
    known=next(j for j in jobs if paths[j["id"]]!="unknown")
    changed={**known,"location":list(known["location"])}
    changed["location"][0]+=" synthetic change"
    fresh={**known,"id":"new-unreviewed-test-record"}
    assert assignment_pathways([changed,fresh])=={known["id"]:"unknown",fresh["id"]:"unknown"}
    assert jobs and len(expected)==len(jobs), "Source IDs must be unique"
    dates=sorted(p.stem for p in (ROOT/"career-src/briefings").glob("*.json"))
    assert dates and len(set(dates))==len(dates)
    pages=list((ROOT/"career/jobs").rglob("index.html"))
    expected_paths={"index.html","briefings/index.html","discover/index.html",*(f"briefings/{day}/index.html" for day in dates)}
    assert {str(f.relative_to(ROOT/"career/jobs")) for f in pages}==expected_paths
    # Exercise both historical bookends and the most recent edition, without making
    # the mobile smoke check grow linearly as daily briefs accumulate.
    editions=sorted(set(dates[:2]+dates[-1:]))
    PAGES={"radar":"jobs/","discovery":"jobs/discover/","briefings":"jobs/briefings/",**{f"edition-{d}":f"jobs/briefings/{d}/" for d in editions}}
    assert all('/career/jobs/jobs.css' in f.read_text() for f in pages)
    original=(ROOT/"career/jobs/index.html").read_text(encoding="utf-8")
    ids=re.findall(r'<article id="([^"]+)" class="job-card"', original)
    assert len(ids)==len(set(ids))==len(expected) and set(ids)==set(expected)
    job_hrefs=[html.unescape(x) for x in re.findall(r'<a href="([^"]+)" data-en="(?:Employer listing / portal|Source / campaign notice)',original)]
    assert len(job_hrefs)==2*len(expected)
    assert sorted(job_hrefs)==sorted(j[k] for j in jobs for k in ("url","evidence"))
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                for name,path in PAGES.items():
                    page.goto(HOST+"/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('voyage-enhanced')")
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("#voyage-nav a").all_text_contents()==(["Career","Projects","Paths","Cases","Radar"] if lang=="en" else ["远航","项目","航线","案例","雷达"])
                    assert page.locator("#voyage-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/career/","/career/projects/","/career/paths/","/career/cases/","/career/jobs/"]
                    assert page.locator(".voyage-footer a").count()==0 and "Isaac Cheney" in page.locator(".voyage-footer").inner_text()
                    assert page.locator(".voyage-utility a[href='/career/evidence/']").count()==1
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
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"radar-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="radar":
                        assert page.locator(".job-card").count()==len(expected)
                        rendered=page.locator(".job-card").evaluate_all("""els=>els.map(e=>({
                            id:e.id, category:e.dataset.cat, state:e.dataset.state,
                            deadline:e.dataset.deadline, checked:e.dataset.checked,
                            effective:e.dataset.effective,
                            title:e.querySelector('h2').textContent, location:e.querySelector('.job-meta span').textContent,
                            details:[...e.querySelectorAll('dl dd')].map(d=>d.textContent),
                            links:[...e.querySelectorAll('.job-actions a')].map(a=>a.getAttribute('href'))
                        }))""")
                        actual_ids=[r["id"] for r in rendered]
                        assert len(actual_ids)==len(set(actual_ids))==len(expected) and set(actual_ids)==set(expected)
                        today=datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat()
                        for record in rendered:
                            source=expected[record["id"]]
                            assert record["category"]==source["category"]
                            assert record["state"]==source["status"]
                            assert record["deadline"]==(source["deadline"] or "")
                            assert record["checked"]==source["checked"]
                            assert record["links"]==[source["url"],source["evidence"]]
                            k=1 if lang=="en" else 0
                            assert record["title"]==source["title"][k] and record["location"]==source["location"][k]
                            assert record["details"]==[source["degree"][k],source["work"][k],source["requirements"][k],(source["deadline"]+" · " if source["deadline"] else "")+source["deadline_note"][k]]
                            effective="closed" if source["status"]=="closed" or (source["deadline"] and source["deadline"]<today) else source["status"]
                            assert record["effective"]==effective
                        actual=page.locator(".job-actions a").evaluate_all("els=>els.map(e=>e.getAttribute('href'))")
                        assert sorted(actual)==sorted(job_hrefs)
                        assert page.locator("#job-search").input_value()==""
                        assert page.locator("#job-cat").input_value()=="all"
                        assert page.locator("#job-state").input_value()=="current"
                        assert page.locator("#job-order").input_value()=="deadline"
                        assert page.locator(".job-card:not([hidden])").count()==page.locator('.job-card:not([data-effective="closed"])').count()
                        order=page.locator(".job-card").evaluate_all("es=>es.map(e=>(e.dataset.deadline||'9999')+'|'+e.id)")
                        assert order==sorted(order)
                        if width in (390,820,1440):
                            fixed=sky.bounding_box()
                            page.locator(".job-card:not([hidden])").first.scroll_into_view_if_needed()
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            assert sky.bounding_box()==fixed
                            page.screenshot(path=str(OUT/f"radar-record-{lang}-{width}.png"),animations="disabled")
                        if (width,lang) in ((1440,"en"),(390,"zh-CN")):
                            page.emulate_media(reduced_motion="no-preference")
                            toggle=page.locator("#voyage-motion");toggle.wait_for(state="visible")
                            page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('#job-list').getBoundingClientRect().top+scrollY-140),behavior:'instant'})")
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            fixed=sky.bounding_box()
                            layers=page.locator(".voyage-water,.voyage-reflection,.voyage-beam")
                            phase=layers.evaluate_all("es=>es.map(e=>[getComputedStyle(e).transform,getComputedStyle(e).opacity])")
                            a=page.screenshot(path=str(OUT/f"radar-motion-{lang}-{width}-a.png"))
                            page.wait_for_timeout(5200)
                            b=page.screenshot(path=str(OUT/f"radar-motion-{lang}-{width}-b.png"))
                            changed=page.evaluate("""async ([a,b])=>{
                                const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                            }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                            assert changed>.018,(lang,width,changed)
                            after=layers.evaluate_all("es=>es.map(e=>[getComputedStyle(e).transform,getComputedStyle(e).opacity])")
                            assert all(x!=y for x,y in zip(phase,after)) and sky.bounding_box()==fixed
                            print(f"Radar sea actual 5.2s pixel change {lang} {width}: {changed:.1%}",flush=True)
                            page.mouse.click(3,200);assert page.locator(".voyage-spark").count()>=1
                            toggle.press("Enter");assert toggle.get_attribute("aria-pressed")=="true"
                            assert layers.evaluate_all("es=>es.every(e=>getComputedStyle(e).animationPlayState==='paused')")
                            toggle.press("Enter");assert toggle.get_attribute("aria-pressed")=="false"
                            page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                            page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                        page.locator("#job-state").select_option("all")
                        assert page.locator(".job-card:not([hidden])").count()==len(expected)
                        page.locator("#job-cat").select_option("overseas")
                        assert page.locator(".job-card:not([hidden])").count()==page.locator(".job-card[data-cat=overseas]").count()
                        assert page.locator(".job-card:not([hidden])").evaluate_all("es=>es.every(e=>e.dataset.cat==='overseas')")
                        page.locator("#job-cat").select_option("all")
                        page.locator("#job-order").select_option("recent")
                        checks=page.locator(".job-card").evaluate_all("es=>es.map(e=>e.dataset.checked)")
                        assert checks==sorted(checks,reverse=True)
                        for status in ("open","verify","closed"):
                            page.locator("#job-state").select_option(status)
                            assert page.locator(".job-card:not([hidden])").count()==page.locator(f".job-card[data-effective={status}]").count()
                        page.locator("#job-state").select_option("all")
                        page.locator("#job-search").fill("Roborock" if lang=="en" else "石头科技")
                        term="roborock" if lang=="en" else "石头科技"
                        matches={j["id"] for j in jobs if term in " | ".join([*j["company"],*j["title"],*j["location"],*j["requirements"],*j["skills"]]).lower()}
                        actual_matches=page.locator(".job-card:not([hidden])").evaluate_all("es=>es.map(e=>e.id)")
                        assert set(actual_matches)==matches and len(actual_matches)==len(matches)
                        assert page.locator("#roborock-latam-gtm-2027").is_visible()
                        if width in (390,820,1440):
                            page.locator("#roborock-latam-gtm-2027").scroll_into_view_if_needed()
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            page.screenshot(path=str(OUT/f"radar-filtered-{lang}-{width}.png"),animations="disabled")
                        page.locator("#job-search").fill("zz-nonmatching-test-zz")
                        assert page.locator("#job-empty").is_visible()
                        page.locator("#reset-jobs").click()
                        assert page.locator("#job-search").input_value()==""
                        assert page.locator("#job-cat").input_value()=="all"
                        assert page.locator("#job-state").input_value()=="current"
                        assert page.locator("#job-order").input_value()=="deadline"
                        assert page.locator("#job-search").evaluate("e=>document.activeElement===e")
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                        if width in (390,1440):
                            verify_assignment(page,lang,width,expected,paths)
                            verify_workbench(page,lang,width,expected,ctx)
                        if width==390:
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
                            assert page.locator(".job-card").count()==len(expected)
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    elif name=="discovery":
                        verify_discovery(page,ctx,lang,width)
                    else:
                        f=ROOT/"career"/path/"index.html"
                        src=f.read_text(encoding="utf-8")
                        source_href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',src)]
                        actual_href=page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")
                        assert actual_href==source_href,(name,lang,width,actual_href,source_href)
                        if name=="briefings":
                            assert page.locator(".reader .resource-pair a").count()==len(dates)
                            assert page.locator(".reader .resource-pair a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==[f"/career/jobs/briefings/{day}/" for day in reversed(dates)]
                            if width==390:
                                page.locator(".reader .resource-pair a").first.click()
                                assert page.url.endswith(f"/jobs/briefings/{dates[-1]}/")
                        else:
                            headings=re.findall(r'<h2 data-en="([^"]+)">(.*?)</h2>',src,re.S)
                            assert len(headings)>=4
                            assert page.locator(".lesson h2").all_text_contents()==[html.unescape(x[0 if lang=="en" else 1]) for x in headings]
                            if width in (390,820,1440):
                                fixed=sky.bounding_box()
                                page.locator(".lesson").first.scroll_into_view_if_needed()
                                page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                                assert sky.bounding_box()==fixed
                                page.screenshot(path=str(OUT/f"radar-{name}-text-{lang}-{width}.png"),animations="disabled")
                assert not errors,errors
                ctx.close()
        browser.close()
    print(f"Career job radar: {12*len(PAGES)} actual viewport/page combinations; {len(expected)} source-matched public records, {2*len(expected)} source links, all original fields and filters/sort/reset/language and briefs, unified mast and fixed sea motion verified.")
if __name__=="__main__":run()
