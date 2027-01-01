"""Verify the existing Japanese course family in actual browser viewports."""
from pathlib import Path
from urllib.parse import urlparse
import base64, mimetypes
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/japanese-views"); OUT.mkdir(exist_ok=True)
HOST="https://learn.light-year.space"
PAGES={"overview":"","directory":"lessons/","greetings":"lessons/greetings/","kana":"kana/","particles":"lessons/particles/","schedule":"lessons/daily-schedule/","quiz":"practice/","grammar":"practice/grammar/","introductions":"lessons/introductions/","clarification":"lessons/clarification/","verbs":"lessons/verbs/","roadmap":"roadmap/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("learn.light-year.space","light-year.space","www.light-year.space"):
        return r.abort()
    path=url.path
    if path in ("/","/zh/"):path="/learn"+path
    elif path.startswith(("/japanese/","/career-roadmap/")):path="/learn"+path
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    pages=list((ROOT/"learn/japanese").rglob("index.html"))
    assert len(pages)==12, len(pages)
    assert all('/learn/japanese/course.css' in f.read_text() for f in pages)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                for name,path in PAGES.items():
                    page.goto(HOST+"/japanese/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang)+" && document.body.classList.contains('library-enhanced') && getComputedStyle(document.querySelector('.library-sky')).position==='fixed'")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator("#library-nav a").count()==3
                    assert page.locator(".course-nav a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["/learn/japanese/","/learn/japanese/kana/","/learn/japanese/lessons/","/learn/japanese/practice/","/learn/japanese/roadmap/"]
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
                        page.screenshot(path=str(OUT/f"japanese-{name}-{lang}-{width}.png"),animations="disabled")
                    if name=="overview":assert page.locator(".jp-directory-card").count()==4
                    if name=="directory":assert page.locator(".jp-directory-card").count()==6
                    if name=="greetings":
                        assert page.locator(".phrase-grid > div").count()==4
                        page.locator(".dialogue summary").click()
                        assert page.locator(".dialogue details[open] p").is_visible()
                        assert page.locator('a[href*="irodori.jpf.go.jp"]').count()==1
                        if width in (390,820,1440):
                            fixed=sky.bounding_box()
                            page.locator(".dialogue details").scroll_into_view_if_needed()
                            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            assert sky.bounding_box()==fixed
                            if (name,width,lang) in (("greetings",390,"zh-CN"),("greetings",1440,"en")):
                                page.emulate_media(reduced_motion="no-preference")
                                toggle=page.locator("#library-sky-toggle")
                                toggle.wait_for(state="visible")
                                page.evaluate("window.scrollTo({top:Math.max(0,document.querySelector('.dialogue').getBoundingClientRect().top+scrollY-180),behavior:'instant'})")
                                matrix=page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")
                                a=page.screenshot(path=str(OUT/f"japanese-motion-{lang}-{width}-a.png"))
                                page.wait_for_timeout(5200)
                                b=page.screenshot(path=str(OUT/f"japanese-motion-{lang}-{width}-b.png"))
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).transform")!=matrix
                                changed=page.evaluate("""async ([a,b])=>{
                                    const read=async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,c.width,c.height).data};
                                    const [p,q]=await Promise.all([read(a),read(b)]);let n=0;for(let i=0;i<p.length;i+=4)if(Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2])>18)n++;return n/(p.length/4);
                                }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
                                assert changed>.02,(lang,width,changed)
                                print(f"Japanese sky actual 5.2s pixel change {lang} {width}: {changed:.1%}")
                                assert sky.bounding_box()==fixed
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="true"
                                assert page.locator(".library-nebula").evaluate("e=>getComputedStyle(e).animationPlayState==='paused'")
                                toggle.press("Enter")
                                assert toggle.get_attribute("aria-pressed")=="false"
                                page.emulate_media(reduced_motion="reduce");toggle.wait_for(state="hidden")
                            page.screenshot(path=str(OUT/f"japanese-dialogue-{lang}-{width}.png"),animations="disabled")
                    if name=="kana":
                        assert "あ" in page.locator("#kana-grid").inner_text()
                        page.locator("#kana-kata").click()
                        assert "ア" in page.locator("#kana-grid").inner_text()
                        page.locator("#kana-romaji").click()
                        assert page.locator("#kana-grid.hide-romaji").count()==1
                    if name in ("quiz","grammar"):
                        assert page.locator(".answers button").count()>0
                        page.locator(".answers button").first.click()
                        assert page.locator(".answers button.correct").count()==1
                        assert page.locator("#quiz-next").is_enabled()
                        page.locator("#quiz-next").click()
                        assert page.locator("#quiz-prev").is_enabled()
                        page.locator("#quiz-restart").click()
                        assert not page.locator("#quiz-prev").is_enabled()
                    if name=="schedule":
                        assert page.locator("#sch-play").is_visible()
                        assert page.locator("#sch-speed option").count()>=2
                        page.locator("#sch-speed").select_option(index=1)
                        page.locator("#sch-reveal").click()
                        assert page.locator("#sch-transcript").is_visible()
                        page.locator(".schedule-options button").first.click()
                        assert page.locator("#sch-next").is_enabled()
                        page.locator("#sch-next").click()
                        assert page.locator("#sch-next").is_disabled()
                        page.locator("#sch-reset").click()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.goto(HOST+"/japanese/")
                page.locator("#language").click()
                assert page.locator("html").get_attribute("lang")!=lang
                page.locator("#language").click()
                page.locator(".course-nav a").nth(2).click()
                page.wait_for_url("**/japanese/lessons/")
                page.locator(".jp-directory-card").first.click()
                page.wait_for_url("**/japanese/lessons/greetings/")
                assert page.locator(".phrase-grid").is_visible()
                if width==390:
                    page.goto(HOST+"/japanese/lessons/greetings/?ref=example#main")
                    page.locator("#learn-bookmark-action").wait_for(state="visible")
                    page.locator("#learn-bookmark-action").click()
                    assert page.locator("#learn-bookmark-action").get_attribute("aria-pressed")=="true"
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.bookmarks.v1'))")==["/japanese/lessons/greetings/"]
                    assert page.evaluate("JSON.parse(localStorage.getItem('light-year.learn.recent.v1')).every(p=>!p.includes('?')&&!p.includes('#'))")
                    page.locator("#learn-bookmark-return").click()
                    page.wait_for_url("**/#bookmarks")
                    assert page.locator("#saved-routes a").get_attribute("href")=="/japanese/lessons/greetings/"
                    page.locator("#saved-routes button").click()
                    assert page.locator("#saved-routes li").count()==0
                    page.locator("#open-japanese").click()
                    page.wait_for_url("**/japanese/")
                    page.locator("#library-menu").click()
                    page.locator('#library-nav a[data-library-link="courses"]').click()
                    page.wait_for_url("**/#courses")
                    assert page.locator("#open-japanese").is_visible()
                assert not errors,errors
                ctx.close()
        browser.close()
    print("144 responsive bilingual routes, existing kana controls, original dialogues and quiz/schedule progression, audio controls and native navigation, local bookmarks, unified mast and fixed visible motion verified.")
if __name__=="__main__":run()
