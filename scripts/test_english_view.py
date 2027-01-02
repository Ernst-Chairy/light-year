"""Exercise English lessons, local study state and the optional listening desk in real viewports."""
from pathlib import Path
from urllib.parse import urlparse
import base64, mimetypes, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/english-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","directory":"lessons/","introduction":"lessons/introduction/","opinion":"lessons/opinion/","update":"lessons/project-update/","data":"lessons/data-brief/","retell":"lessons/listen-retell/","interview":"lessons/interview/","quiz":"practice/","roadmap":"roadmap/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):
        return r.abort()
    path=url.path
    if path in ("/","/zh/"):path="/learn"+path
    elif path.startswith(("/english/","/career-roadmap/")):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    pages=list((ROOT/"learn/english").rglob("index.html"))
    assert len(pages)==10
    assert all('/learn/english/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("CHROME_PATH","/usr/bin/google-chrome"),args=["--no-sandbox"])
        for lang in (() if os.environ.get("ENGLISH_VIEW_SCOPE")=="voice" else ("en","zh-CN")):
            for width in ((390,1440) if os.environ.get("ENGLISH_VIEW_SCOPE")=="retell" else (320,390,430,820,1440,1920)):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                for name,path in PAGES.items():
                    page.goto(HOST+"/english/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("#library-nav a").count()==3
                    assert page.locator(".course-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/learn/english/","/learn/english/lessons/","/learn/english/practice/","/learn/english/roadmap/"]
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
                        page.screenshot(path=str(OUT/f"english-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":assert page.locator(".en-directory-card").count()==3
                    if name=="directory":assert page.locator(".en-directory-card").count()==6
                    if name in ("introduction","opinion","update","data"):
                        assert page.locator(".phrase-grid > div").count()==3
                        assert page.locator(".phrase-grid p[lang=en]").count()==3
                        page.locator(".task summary").click()
                        assert page.locator(".task details[open] p[lang=en]").is_visible()
                        if name=="introduction" and width in (390,820,1440):
                            fixed=sky.bounding_box()
                            page.locator(".task details").scroll_into_view_if_needed()
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            assert sky.bounding_box()==fixed
                            if (name,width,lang) in (("introduction",390,"zh-CN"),("introduction",1440,"en")):
                                page.emulate_media(reduced_motion="no-preference")
                                toggle=page.locator("#library-sky-toggle")
                                toggle.wait_for(state="visible")
                                page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.task').getBoundingClientRect().top+scrollY-180),behavior:'instant'})")
                                matrix=page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")
                                a=page.screenshot(path=str(OUT/f"english-motion-{lang}-{width}-a.png"))
                                page.wait_for_timeout(5200)
                                b=page.screenshot(path=str(OUT/f"english-motion-{lang}-{width}-b.png"))
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")!=matrix
                                changed=page.evaluate("""async ([a,b])=>{
                                    const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                    const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                                }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                                assert changed>.02,(lang,width,changed)
                                print(f"English sky actual 5.2s pixel change {lang} {width}: {changed:.1%}")
                                assert sky.bounding_box()==fixed
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="true"
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="false"
                                page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                            page.screenshot(path=str(OUT/f"english-sample-{lang}-{width}.png"),animations="disabled")
                    if name=="data":
                        assert page.locator(".en-example tbody tr").count()==3
                        assert "120,000" in page.locator(".en-example table").inner_text()
                        assert page.locator(".en-check details").count()==3
                        page.locator(".en-check summary").nth(1).click()
                        assert "five percentage points" in page.locator(".en-check details[open] p[lang=en]").inner_text()
                        if width in (390,820,1440):
                            page.locator(".en-check details[open]").scroll_into_view_if_needed()
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            page.screenshot(path=str(OUT/f"english-wording-{lang}-{width}.png"),animations="disabled")
                    if name=="retell":
                        assert page.locator(".retell-case:visible").count()==1
                        assert page.locator(".retell-case:visible .retell-prompts li").count()==4
                        active=page.locator(".retell-case:visible")
                        assert not active.locator(".retell-transcript").is_visible()
                        assert not active.locator(".retell-preview").is_visible()
                        state_before=page.evaluate("localStorage.getItem('light-year.english.v1')")
                        if width in (390,1440):
                            assert active.locator(".retell-play").is_enabled()==page.evaluate("""()=>{try{return !!window.SpeechSynthesisUtterance&&speechSynthesis.getVoices().some(v=>v.localService===true&&/^en(?:[-_]|$)/i.test(v.lang))}catch{return false}}""")
                            if active.locator(".retell-play").is_disabled():
                                assert ("未检测到本机英语语音" if lang=="zh-CN" else "No on-device English voice detected") in active.locator(".retell-availability").inner_text()
                            active.locator(".retell-read").press("Enter")
                            assert active.locator(".retell-preview-text").is_visible()
                            assert active.locator(".retell-preview-text").inner_text()==active.locator(".retell-transcript").text_content()
                            assert not active.locator(".retell-review").evaluate("e=>e.open")
                            active.locator(".retell-read").click()
                            assert active.locator(".retell-preview").is_hidden()
                            active.locator(".retell-timer").click()
                            page.wait_for_function("document.querySelector('.retell-case:not([hidden]) .retell-clock').textContent==='00:59'")
                            active.locator(".retell-timer").click()
                            assert not active.locator(".retell-review").evaluate("e=>e.open")
                            active.locator(".retell-review summary").press("Enter")
                            assert active.locator(".retell-transcript").is_visible()
                            assert active.locator(".retell-checks input").count()==4
                            assert active.locator(".retell-sample").is_visible()
                            active.locator(".retell-checks input").first.check()
                            active.locator(".retell-review").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"english-retell-review-{lang}-{width}.png"),animations="disabled")
                            page.locator('.retell-choice[data-case="research"]').click()
                            active=page.locator(".retell-case:visible")
                            assert active.get_attribute("data-case-panel")=="research"
                            assert active.locator(".retell-transcript").is_hidden()
                            page.locator("#language").click()
                            assert active.get_attribute("data-case-panel")=="research"
                            assert active.locator(".retell-transcript").is_hidden()
                            page.locator("#language").click()
                            assert page.locator("html").get_attribute("lang")==lang
                            page.locator('.retell-choice[data-case="launch"]').click()
                            active=page.locator(".retell-case:visible")
                            assert not active.locator(".retell-checks input").first.is_checked()
                            assert active.locator(".retell-review").evaluate("e=>!e.open")
                            active.locator(".retell-reset").click()
                            assert active.locator(".retell-clock").inner_text()=="01:00"
                            assert page.evaluate("localStorage.getItem('light-year.english.v1')")==state_before
                            # The new chapter is an exact normal local bookmark. Remove test bookmark afterwards.
                            page.locator("#learn-bookmark-action").click()
                            assert "/english/lessons/listen-retell/" in page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")
                            page.locator("#learn-bookmark-action").click()
                    if name=="interview":
                        cases=page.locator(".interview-case")
                        assert cases.count()==3
                        assert page.locator(".interview-review[open]").count()==0
                        assert page.locator(".interview-followup[open]").count()==0
                        state=page.evaluate("localStorage.getItem('light-year.english.v1')")
                        for i in range(3):
                            case=cases.nth(i)
                            assert case.locator(".interview-question").is_visible()
                            assert case.locator(".interview-sample").is_hidden()
                            case.locator(".interview-followup summary").press("Enter")
                            assert case.locator(".interview-followup p[lang=en]").is_visible()
                            assert case.locator(".interview-sample").is_hidden()
                            case.locator(".interview-review summary").press("Enter")
                            assert case.locator(".interview-sample").is_visible()
                            assert case.locator(".interview-checks input").count()==2
                            case.locator(".interview-checks input").first.check()
                        page.locator("#language").click()
                        assert page.locator(".interview-review[open]").count()==3
                        assert cases.first.locator(".interview-checks input").first.is_checked()
                        page.locator("#language").click()
                        assert page.locator("html").get_attribute("lang")==lang
                        assert page.evaluate("localStorage.getItem('light-year.english.v1')")==state
                        page.locator("#learn-bookmark-action").click()
                        assert "/english/lessons/interview/" in page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")
                        page.locator("#learn-bookmark-action").click()
                    if name=="quiz":
                        assert page.locator(".answers button").count()==4
                        page.locator(".answers button").first.click()
                        assert page.locator(".answers button.correct").count()==1
                        assert page.locator("#quiz-next").is_enabled()
                        page.locator("#quiz-next").click()
                        assert page.locator("#quiz-prev").is_enabled()
                        page.reload()
                        assert page.locator("#quiz-prev").is_enabled()
                        page.locator("#quiz-restart").click()
                        assert not page.locator("#quiz-prev").is_enabled()
                    if name=="roadmap":
                        assert page.locator('a[href*="learnenglish.britishcouncil.org"]').count()==1
                        assert page.locator('a[href*="ets.org"]').count()>=3
                        assert page.locator('a[href*="ielts.org"]').count()==1
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/english/")
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator(".course-nav a").nth(1).click()
                page.wait_for_url("**/english/lessons/")
                if width in (390,1440):
                    page.locator('a[href="/learn/english/lessons/listen-retell/"]').click()
                    page.wait_for_url("**/english/lessons/listen-retell/")
                    assert page.locator(".retell-case:visible").count()==1
                    page.locator(".course-nav a").nth(1).click()
                    page.wait_for_url("**/english/lessons/")
                page.locator(".en-directory-card").first.click()
                page.wait_for_url("**/english/lessons/introduction/")
                assert page.locator(".phrase-grid").is_visible()
                if width==390:
                    page.goto(HOST+"/english/lessons/introduction/?ref=example#main")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.locator("#learn-bookmark-action").click()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/english/lessons/introduction/"]
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/english/lessons/introduction/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-english").click()
                    page.wait_for_url("**/english/")
                    page.locator("#library-menu").click()
                    page.locator('#library-nav a[data-library-link="courses"]').click()
                    page.wait_for_url("**/#courses")
                    assert page.locator("#open-english").is_visible()
                assert not errors,errors
                ctx.close()
        # Deterministic API double: no fake audio claim, only state/voice selection.
        ctx=browser.new_context(locale="en-US",viewport={"width":390,"height":844},reduced_motion="reduce")
        ctx.route("**/*",route)
        ctx.add_init_script("""(()=>{
          const remote={lang:'en-US',localService:false,default:true,voiceURI:'remote'};
          const other={lang:'zh-CN',localService:true,voiceURI:'zh-local'};
          const local={lang:'en-GB',localService:true,voiceURI:'en-local'};
          const state={voices:[remote,other],calls:[],current:null,local};
          const engine=new EventTarget();
          engine.paused=false;
          engine.getVoices=()=>state.voices;
          engine.speak=u=>{state.current=u;state.calls.push(['speak',u.voice.voiceURI,u.lang,u.rate]);u.onstart?.()};
          engine.cancel=()=>{state.calls.push(['cancel']);state.current=null};
          engine.pause=()=>{engine.paused=true;state.calls.push(['pause'])};
          engine.resume=()=>{engine.paused=false;state.calls.push(['resume'])};
          state.addLocal=()=>{state.voices.push(local);engine.dispatchEvent(new Event('voiceschanged'))};
          state.removeLocal=()=>{state.voices=state.voices.filter(v=>v!==local);engine.dispatchEvent(new Event('voiceschanged'))};
          Object.defineProperty(window,'speechSynthesis',{value:engine,configurable:true});
          Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(text){this.text=text;}},configurable:true});
          window.__retellTest=state;
        })();""")
        page=ctx.new_page();page.goto(HOST+"/english/lessons/listen-retell/")
        active=page.locator(".retell-case:visible")
        assert active.locator(".retell-play").is_disabled()
        assert page.evaluate("__retellTest.calls.length")==0
        page.evaluate("__retellTest.addLocal()")
        assert active.locator(".retell-play").is_enabled()
        active.locator(".retell-play").click()
        assert page.evaluate("__retellTest.calls[0]")==["speak","en-local","en-GB",.94]
        active.locator(".retell-pause").click()
        assert active.locator(".retell-pause").inner_text()=="Resume"
        active.locator(".retell-pause").click()
        assert page.evaluate("__retellTest.calls.slice(-2)")==[["pause"],["resume"]]
        # Switching cases cancels queued speech; a stale event cannot affect the new case.
        page.evaluate("window.__oldUtterance=__retellTest.current")
        page.locator('.retell-choice[data-case="delivery"]').click()
        assert page.evaluate("__retellTest.calls.at(-1)")==["cancel"]
        page.evaluate("__oldUtterance.onend()")
        active=page.locator(".retell-case:visible")
        assert active.locator(".retell-play").is_enabled()
        assert not active.locator(".retell-review").evaluate("e=>e.open")
        active.locator(".retell-play").click();active.locator(".retell-review summary").click()
        page.wait_for_function("__retellTest.calls.at(-1)[0]==='cancel'")
        assert active.locator(".retell-transcript").is_visible()
        active.locator(".retell-reset").click();active.locator(".retell-play").click()
        page.evaluate("__retellTest.removeLocal()")
        assert active.locator(".retell-play").is_disabled()
        assert page.evaluate("__retellTest.calls.at(-1)")==["cancel"]
        page.evaluate("__retellTest.addLocal()")
        active.locator(".retell-play").click()
        page.evaluate("Object.defineProperty(document,'hidden',{configurable:true,value:true});document.dispatchEvent(new Event('visibilitychange'))")
        assert page.evaluate("__retellTest.calls.at(-1)")==["cancel"]
        assert page.evaluate("__retellTest.calls.filter(c=>c[0]==='speak').every(c=>c[1]==='en-local')")
        ctx.close()
        browser.close()
    print("English view checks: original lessons, samples, data exercise, quiz persistence, local bookmarks, navigation and listen–retell fallback; local-voice API double verifies cancellation and no remote voice selection.")
if __name__=="__main__":run()
