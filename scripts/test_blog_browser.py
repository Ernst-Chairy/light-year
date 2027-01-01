"""Browser smoke test, using Playwright installed by the CI workflow."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import threading
import os
import json

root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}"
try:
 with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path=os.environ.get("CHROMIUM_EXECUTABLE") or None, args=["--no-sandbox"])
    ctx=browser.new_context(locale='zh-CN',viewport={"width":1440,"height":900})
    page=ctx.new_page()
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    routes=["/","/blog/","/archives/","/archives/2025/","/archives/2025/03/","/tags/Kaoyan/","/tags/journal/","/tags/task/","/2025/03/12/hello-world/","/2025/03/12/First-Day/","/2025/03/14/task2/","/2025/03/26/Kaoyan-Plan/","/second-page/","/second-page/daily-routine.html","/orrery/","/harbor/","/postcards/","/universe/","/epoch/"]
    all_catalog=json.loads((root/"blog/posts.json").read_text())["posts"]
    catalog=[p for p in all_catalog if not p.get("revision_pending")]
    revisions=[p for p in all_catalog if p.get("revision_pending")]
    # Validate the current historical sequence rather than hard-coding neighbours or
    # chapter numbers, since new chapters are intentionally inserted between old ones.
    chronicle=sorted((q for q in catalog if q.get("series")=="fusheng" and not q.get("volume_index")),key=lambda q:(q["volume"],q["chapter"]))
    def edition_path(q,locale):
        return q["url"]+("en/" if locale=="en" and q.get("translations",{}).get("en") else "")
    def assert_chronicle_neighbors(entry,locale):
        i=chronicle.index(entry)
        expected=[edition_path(chronicle[j],locale) for j in (i-1,i+1) if 0<=j<len(chronicle)]
        actual=page.locator(".article-adjacent a[data-zh-href]:not(.article-volume-index)").evaluate_all("(links)=>links.map(a=>a.getAttribute('href'))")
        assert actual==expected,(entry["url"],locale,expected,actual)
        assert page.locator(".article-adjacent a.article-volume-index").count()==1
    def chapter(slug):
        return next(q for q in chronicle if q["url"].endswith("/"+slug+"/"))
    def assert_prefix(slug):
        actual=page.locator(".literary-prefix").inner_text().strip().removesuffix("｜").strip()
        expected=chapter(slug)["title"].split("｜",1)[0].strip()
        assert actual==expected,(slug,actual,expected)
    blog_posts=[p for p in catalog if not p.get("series")]
    routes=list(dict.fromkeys(routes+["/learn/","/learn/non-life/","/learn/japanese/","/learn/english/","/career/","/explore/","/projects/","/about/","/blog/observations/","/blog/fusheng/"]+[x["url"] for x in all_catalog]+[x["url"]+"en/" for x in all_catalog if x.get("translations",{}).get("en")]))
    for path in routes:
        response=page.goto(url+path,wait_until="domcontentloaded")
        assert response and response.status==200,path
        if path.startswith(("/archives/","/tags/")):
            page.wait_for_url("**/blog/**")
        page.locator("body").wait_for(state="visible")
        matches=[q for q in chronicle if path in (q["url"],edition_path(q,"en"))]
        if matches:
            assert_chronicle_neighbors(matches[0],"en" if path.endswith("/en/") else "zh-CN")
    page.goto(url+"/blog/")
    if page.locator("html").get_attribute("lang")=="en": page.locator("#blog-language").click()
    assert page.locator(".journal-card").count()==len(blog_posts)
    assert len(set(page.locator(".journal-picture img").evaluate_all("(images)=>images.map(i=>i.getAttribute('src'))")))==len(blog_posts)
    for series in ("observations","fusheng"):
        path=f"/blog/{series}/"
        # Start the Chinese leg from its explicit native edition.
        page.goto(url+"/blog/zh/")
        page.locator(f'.blog-header nav a[href="{path}"]').click()
        page.wait_for_url("**"+path)
        posts=[p for p in catalog if p.get("series")==series]
        assert page.locator(".journal-card:visible").count()==len(posts)
        assert page.locator(f'.blog-header nav a[href="{path}"]').get_attribute("aria-current")=="page"
        if not posts:
            assert page.locator(".series-pending").is_visible()
            continue
        assert page.locator("#blog-sort").input_value()==("oldest" if series=="fusheng" else "latest")
        # Observation room deliberately folds its existing search controls on plain URLs.
        # Open the actual disclosure before exercising the same filtering assertions.
        if page.locator(".observation-filters").count() and not page.locator(".observation-filters").evaluate("e=>e.open"):
            page.locator(".observation-filters summary").click()
        page.locator("#blog-search").fill("no-match-series-test")
        assert page.locator("#blog-empty").is_visible()
        assert page.url.startswith(url+path+"?")
        page.locator("#blog-reset").click()
        assert page.url==url+path
        assert page.locator(".journal-card:visible").count()==len(posts)
        page.locator("#blog-language").click()
        assert page.locator("html").get_attribute("lang")=="en"
        page.locator(".journal-details h2 a").first.click()
        assert page.locator(".series-back").is_visible()
        assert page.locator(".original-note").inner_text().startswith(("AI-assisted historical fiction","AI-assisted editorial analysis","A volume directory"))
        page.locator(".series-back").click()
        page.wait_for_url("**"+path)
        assert page.locator("html").get_attribute("lang")=="en"
        page.locator("#blog-language").click()
    page.goto(url+"/blog/fusheng/")
    volumes=sorted((p for p in catalog if p.get("volume_index")),key=lambda p:p["volume"])
    chapters=sorted((p for p in catalog if p.get("series")=="fusheng" and not p.get("volume_index")),key=lambda p:(p["volume"],p["chapter"]))
    assert page.locator(".chronicle-cover img").evaluate("(img)=>img.complete && img.naturalWidth===700 && img.naturalHeight===933 && getComputedStyle(img).objectFit==='contain'")
    assert page.locator(".chronicle-cover figcaption").inner_text()=="全书封面 · 原创 AI 插画"
    page.locator("#blog-language").click()
    assert page.locator(".chronicle-cover figcaption").inner_text()=="Series cover · Original AI artwork"
    page.locator("#blog-language").click()
    assert page.locator(".volume-shelf-card").count()==len(volumes)
    narrative=sorted([p for p in catalog if p.get("series")=="fusheng"],key=lambda p:(p["volume"],-1 if p.get("volume_index") else p["chapter"]))
    expected_order=[p["url"] for p in narrative]
    assert page.locator(".journal-details h2 a").evaluate_all("(links)=>links.map(a=>a.getAttribute('href'))")==expected_order
    page.locator("#blog-sort").select_option("latest")
    assert page.locator(".journal-details h2 a").evaluate_all("(links)=>links.map(a=>a.getAttribute('href'))")==list(reversed(expected_order))
    page.locator("#blog-reset").click()
    assert all(p["url"] not in expected_order for p in revisions)
    for index in volumes:
        page.goto(url+"/blog/fusheng/")
        shelf=page.locator(f'.volume-shelf-card[href="{index["url"]}"]')
        assert shelf.is_visible()
        shelf.click()
        page.wait_for_url("**"+index["url"])
        expected=[p for p in chapters if p["volume"]==index["volume"]]
        assert page.locator(".volume-chapter-link").evaluate_all("(links) => links.map(a=>a.getAttribute('href'))")==[p["url"] for p in expected]
        if any(p.get("prologue") for p in expected):
            assert page.locator(".volume-chapter-n").first.inner_text()=="楔子"
        assert "目录更新" in page.locator(".article-hero .micro").inner_text()
        page.locator("#blog-language").click()
        page.wait_for_url("**"+index["url"]+"en/")
        assert page.locator(".article-body").get_attribute("lang")=="en"
        assert page.locator(".volume-chapter-link").evaluate_all("(links) => links.map(a=>a.getAttribute('href'))")==[p["url"]+"en/" for p in expected]
        assert "Contents updated" in page.locator(".article-hero .micro").inner_text()
        assert "not a narrative chapter" in page.locator(".original-note").inner_text()
        page.locator("#blog-language").click()
        page.wait_for_url("**"+index["url"])
        if expected:
            page.locator(".volume-chapter-link").first.click()
            page.wait_for_url("**"+expected[0]["url"])
            assert page.locator(".volume-back").get_attribute("href")==index["url"]
            page.locator(".volume-back").click()
            page.wait_for_url("**"+index["url"])
    page.goto(url+"/blog/zh/")
    for width in (1024,1440):
        page.set_viewport_size({"width":width,"height":900})
        first_top=page.locator(".journal-card:visible").first.bounding_box()["y"]
        assert first_top < 420,(width,first_top)
        assert page.locator(".journal-search summary").bounding_box()["height"] < 55
        assert not page.locator("#blog-search").is_visible()
        if width >= 1120:
            assert page.locator(".journal-list").evaluate("(e) => getComputedStyle(e).gridTemplateColumns.split(' ').length")==12
    nav=page.locator(".blog-header nav a")
    assert nav.count()==4
    assert nav.nth(1).inner_text()=="博客"
    assert set(page.locator(".journal-details h2 a").evaluate_all("(links)=>links.map(a=>a.getAttribute('href'))"))=={p["url"] for p in blog_posts}
    assert nav.evaluate_all("(links) => links.map(a=>a.getAttribute('href'))")==["https://www.light-year.space/zh/","/blog/","/blog/observations/","/blog/fusheng/"]
    assert page.locator("#blog-date").count()==0
    assert page.locator(".search-combined #blog-topic").count()==1
    initial=page.locator(".journal-card .journal-details h2 a").all_text_contents()
    chronological=page.locator(".journal-card").evaluate_all("(cards)=>cards.sort((a,b)=>Number(a.dataset.rank)-Number(b.dataset.rank)).map(c=>c.querySelector('h2 a').textContent)")
    assert page.locator("#blog-sort").input_value()=="latest"
    page.locator(".journal-search summary").click()
    page.locator("#blog-sort").select_option("oldest")
    assert page.locator(".journal-card .journal-details h2 a").all_text_contents()==list(reversed(chronological))
    assert "sort=oldest" in page.url
    page.reload()
    assert page.locator("#blog-sort").input_value()=="oldest"
    assert page.locator(".journal-card .journal-details h2 a").all_text_contents()==list(reversed(chronological))
    page.locator("#blog-topic").select_option("journal")
    assert page.locator(".journal-card:visible").count()==sum("journal" in p["tags"] for p in blog_posts)
    page.locator("#blog-reset").click()
    assert page.locator(".journal-card:visible").count()==len(blog_posts)
    assert page.locator(".journal-card .journal-details h2 a").all_text_contents()==initial
    page.goto(url+"/blog/?topic=Technology&date=2024")
    assert page.locator("#blog-topic").input_value()=="Technology"
    assert "2024" in page.locator("#search-status").inner_text()
    assert page.locator(".journal-card:visible").count()==sum("Technology" in p["tags"] and (p["date"] if p.get("series") else p.get("source_date",p["date"])).startswith("2024") for p in blog_posts)
    page.locator("#blog-reset").click()
    page.goto(url+"/archives/2025/")
    page.wait_for_url("**/blog/?date=2025")
    assert "2025" in page.locator("#search-status").inner_text()
    assert page.locator(".journal-card:visible").count()==sum((p["date"] if p.get("series") else p.get("source_date",p["date"])).startswith("2025") for p in blog_posts)
    page.goto(url+"/blog/zh/")
    page.locator(".journal-search summary").click()
    page.locator("#blog-search").fill("no-such-post-test-987654")
    assert page.locator(".journal-card:visible").count()==0
    page.locator("#blog-search").fill("Sun Yat-sen")
    assert page.locator(".journal-card:visible").count()>=1
    assert "Kaoyan Plan" in page.locator(".journal-card:visible").first.inner_text()
    page.locator("#blog-search").fill("")
    page.locator("#blog-language").click()
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.get_by_role("heading",name="The Light-Year Journal").is_visible()
    page.get_by_role("link",name="Kaoyan Plan").click()
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.locator(".article-body").get_attribute("lang")=="en"
    assert page.locator("#Overview").is_visible()
    page.goto(url+"/2026/12/29/the-city-and-fifteen-minutes/")
    assert page.locator(".article-cover img").evaluate("(img)=>img.complete && img.naturalWidth>0")
    assert page.locator(".reading-sidebar").is_visible()
    assert page.locator("#article-outline a").count()>=4
    page.locator('button[data-reading-size="large"]').click()
    assert page.locator(".article-body").get_attribute("data-reading-size")=="large"
    page.reload()
    assert page.locator(".article-body").get_attribute("data-reading-size")=="large"
    page.locator('button[data-reading-size="medium"]').click()
    page.locator("#article-outline a").first.click()
    page.wait_for_function("location.hash.length>1")
    assert page.locator("#ride-demand").count()==1
    page.locator("#ride-demand").fill("125")
    page.locator("#ride-supply").fill("100")
    assert page.locator("[data-backlog-one]").inner_text()=="25"
    assert page.locator("[data-backlog-two]").inner_text()=="50"
    page.locator("#ride-demand").fill("90")
    assert page.locator("[data-backlog-one]").inner_text()=="0"
    assert page.locator("[data-spare-capacity]").inner_text()=="10"
    page.locator(".article-body").evaluate("(el)=>window.scrollTo(0,window.scrollY+el.getBoundingClientRect().bottom)")
    page.wait_for_function("Number(document.querySelector('#article-progress').value)>90")
    page.goto(url+"/2026/12/29/fusheng-1900-the-old-world/")
    assert "Earlier working draft" not in page.locator(".original-note").inner_text()
    assert page.locator(".literary-prefix").inner_text().startswith("浮生录 · 第")
    assert page.locator(".article-cover img").evaluate("(img)=>img.complete && img.naturalWidth>0")
    assert page.locator(".article-cover img").evaluate("(img)=>getComputedStyle(img).objectFit")=="contain"
    page.goto(url+"/2026/12/29/fusheng-1900-two-edicts/")
    assert page.locator(".article-body").evaluate("(e)=>getComputedStyle(e).color")=="rgb(232, 232, 231)"
    assert page.locator(".article-cover img").evaluate("(img)=>img.complete && img.naturalWidth>0 && getComputedStyle(img).objectFit === 'contain'")
    assert page.locator(".reading-note summary").count()==1
    page.locator(".reading-note summary").click()
    assert page.locator(".reading-note").get_attribute("open") is not None
    page.locator("#blog-language").click()
    page.wait_for_url("**/fusheng-1900-two-edicts/en/")
    assert page.locator(".article-body").get_attribute("lang")=="en"
    assert "The north wind came slantwise" in page.locator(".article-body").inner_text()
    page.goto(url+"/2026/12/30/fusheng-1900-the-measure-of-water/")
    assert_prefix("fusheng-1900-the-measure-of-water")
    assert "画完了" in page.locator(".article-body").inner_text()
    assert page.locator(".article-cover img").evaluate("(img)=>img.complete && img.naturalWidth===1400 && img.naturalHeight===933 && getComputedStyle(img).objectFit==='contain'")
    for width in (320,390,1440):
        page.set_viewport_size({"width":width,"height":900})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,"The Measure of Water")
    page.locator("#blog-language").click()
    page.wait_for_url("**/fusheng-1900-the-measure-of-water/en/")
    assert page.locator(".article-body").get_attribute("lang")=="en"
    assert "Lu smiled and set down his pen." in page.locator(".article-body").inner_text()
    assert_chronicle_neighbors(chapter("fusheng-1900-the-measure-of-water"),"en")
    # Visit a known article independently of future historical insertions.
    page.goto(url+edition_path(chapter("fusheng-1900-a-boat-of-paper"),"en"))
    assert page.locator(".article-body").get_attribute("lang")=="en"
    assert "The Two Cities" in page.locator(".article-body").inner_text()
    assert "let those spaces remain white" in page.locator(".article-body").inner_text()
    assert_chronicle_neighbors(chapter("fusheng-1900-a-boat-of-paper"),"en")
    for language in ("en","zh-CN"):
        assert page.locator(".article-body").get_attribute("lang")==language
        assert page.locator(".article-cover img").evaluate("(img)=>img.complete && img.naturalWidth===1400 && img.naturalHeight===933 && getComputedStyle(img).objectFit==='contain'")
        assert page.locator(".article-body").evaluate("(e)=>getComputedStyle(e).color")=="rgb(232, 232, 231)"
        for width in (320,390,1440):
            page.set_viewport_size({"width":width,"height":900})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,language,"A Boat of Paper")
            if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
                out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                page.evaluate("window.scrollTo(0,0)")
                page.screenshot(path=str(out/f"fusheng-paper-{language}-{width}.png"),animations="disabled")
        page.locator("#blog-language").click()
        if language=="en":
            page.wait_for_url("**/fusheng-1900-a-boat-of-paper/")
            assert "江边" in page.locator(".article-body").inner_text()
            assert_prefix("fusheng-1900-a-boat-of-paper")
        else:
            page.wait_for_url("**/fusheng-1900-a-boat-of-paper/en/")
    page.goto(url+edition_path(chapter("fusheng-1900-lessons-by-lamplight"),"en"))
    assert "A sentence, it seemed, needed two people to finish it." in page.locator(".article-body").inner_text()
    assert_chronicle_neighbors(chapter("fusheng-1900-lessons-by-lamplight"),"en")
    for language in ("en","zh-CN"):
        assert page.locator(".article-body").get_attribute("lang")==language
        assert page.locator(".article-cover img").evaluate("(img)=>img.complete && img.naturalWidth===1400 && img.naturalHeight===933 && getComputedStyle(img).objectFit==='contain'")
        assert page.locator(".article-body").evaluate("(e)=>getComputedStyle(e).color")=="rgb(232, 232, 231)"
        for width in (320,390,1440):
            page.set_viewport_size({"width":width,"height":900})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,language,"Lessons by Lamplight")
            if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
                out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                page.evaluate("window.scrollTo(0,0)")
                page.screenshot(path=str(out/f"fusheng-lamplight-{language}-{width}.png"),animations="disabled")
        page.locator("#blog-language").click()
        if language=="en":
            page.wait_for_url("**/fusheng-1900-lessons-by-lamplight/")
            assert "他蘸了墨" in page.locator(".article-body").inner_text()
            assert_prefix("fusheng-1900-lessons-by-lamplight")
        else:
            page.wait_for_url("**/fusheng-1900-lessons-by-lamplight/en/")
    entry=chapter("fusheng-1900-beyond-the-map")
    page.goto(url+edition_path(entry,"en"))
    assert "A sea of paper" in page.locator(".article-body").inner_text()
    assert "Being somewhere far away shouldn't make me his property." in page.locator(".article-body").inner_text()
    for language in ("en","zh-CN"):
        assert page.locator(".article-body").get_attribute("lang")==language
        assert_chronicle_neighbors(entry,language)
        assert page.locator(".article-cover img").evaluate("(img)=>img.complete && img.naturalWidth===1440 && img.naturalHeight===960 && getComputedStyle(img).objectFit==='contain'")
        assert page.locator(".article-body").evaluate("(e)=>getComputedStyle(e).color")=="rgb(232, 232, 231)"
        for width in (320,390,1440):
            page.set_viewport_size({"width":width,"height":900})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,language,"Beyond the Map")
            if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
                out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                page.evaluate("window.scrollTo(0,0)")
                page.screenshot(path=str(out/f"fusheng-map-{language}-{width}.png"),animations="disabled")
        page.locator("#blog-language").click()
        target=edition_path(entry,"zh-CN" if language=="en" else "en")
        page.wait_for_url("**"+target)
        if language=="en":
            assert_prefix("fusheng-1900-beyond-the-map")
            assert "就成了他的东西" in page.locator(".article-body").inner_text()
    # Actually navigate the next chapter in the current reading sequence.
    next_chapter=chronicle[chronicle.index(entry)+1]
    page.locator(f'.article-adjacent a[href="{edition_path(next_chapter,"en")}"]').click()
    page.wait_for_url("**"+edition_path(next_chapter,"en"))
    assert_chronicle_neighbors(next_chapter,"en")
    page.goto(url+"/2026/12/29/the-city-and-fifteen-minutes/en/")
    assert page.locator(".article-body").get_attribute("lang")=="en"
    page.locator("#ride-demand").fill("125")
    page.locator("#ride-supply").fill("100")
    assert page.locator("[data-backlog-one]").inner_text()=="25"
    for edition,lang in (("", "zh-CN"),("en/","en")):
        page.goto(url+"/2026/12/30/the-empty-desk/"+edition)
        assert page.locator(".article-body").get_attribute("lang")==lang
        assert page.locator(".article-cover img").evaluate("(img)=>img.complete && img.naturalWidth===1440")
        assert page.locator(".data-figure .graph-row strong").all_inner_texts()==["47%","44%","9%"]
        assert page.locator(".article-body #source-1 a").count()==1
        page.locator(".article-body details summary").click()
        assert page.locator(".article-body details").get_attribute("open") is not None
    page.goto(url+"/")
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.locator('a[href="https://journal.light-year.space/"]').count()>=2
    for width in [320,360,390,412,480,760,768,1024,1440]:
        page.set_viewport_size({"width":width,"height":900})
        for path in ["/blog/","/blog/fusheng/","/blog/observations/","/2026/12/29/the-city-and-fifteen-minutes/","/2026/12/29/fusheng-1900-the-old-world/","/2026/12/29/fusheng-volume-01/","/2026/12/29/fusheng-prologue/","/2026/12/29/fusheng-1900-two-edicts/","/2026/12/29/fusheng-1900-two-edicts/en/","/2026/12/29/fusheng-1900-the-unwritten-year/","/2026/12/29/fusheng-1900-the-unwritten-year/en/","/2026/12/29/the-city-and-fifteen-minutes/en/","/2026/12/30/the-empty-desk/","/2026/12/30/the-empty-desk/en/","/2025/03/26/Kaoyan-Plan/","/2025/03/12/hello-world/","/2025/03/12/First-Day/","/2025/03/14/task2/"]:
            page.goto(url+path)
            dimensions=page.evaluate("""() => ({width:document.documentElement.scrollWidth,viewport:innerWidth,overflow:[...document.querySelectorAll("body *")].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>[e.tagName,e.className?.baseVal??e.className,Math.round(e.getBoundingClientRect().right)])})""")
            assert dimensions["width"]<=dimensions["viewport"]+1,(width,path,dimensions)
            if path == "/blog/":
                assert page.locator(".journal-search summary").bounding_box()["y"] < page.locator(".journal-list").bounding_box()["y"]
            navigation=page.evaluate("""() => {
                const header=document.querySelector('.blog-header');
                const nav=header.querySelector('nav');
                const h=header.getBoundingClientRect(), n=nav.getBoundingClientRect();
                const body=document.querySelector('.article-body');
                const next=document.querySelector('.article-adjacent');
                return {position:getComputedStyle(nav).position,
                    headerContainsNav:n.top>=h.top-1 && n.bottom<=h.bottom+1,
                    adjacentPosition:next ? getComputedStyle(next).position : null,
                    adjacentAfterBody:body && next ? next.getBoundingClientRect().top>=body.getBoundingClientRect().bottom-1 : true};
            }""")
            if width<=900:
                # The established unified mobile mast uses a controlled absolute menu.
                assert navigation["position"]=="absolute",(width,path,navigation)
                assert page.locator("#journal-menu").is_visible()
                assert page.locator("#journal-menu").get_attribute("aria-controls")=="journal-navigation"
                assert not page.locator("#journal-navigation").is_visible()
            else:
                assert navigation["position"]=="static",(width,path,navigation)
                assert navigation["headerContainsNav"],(width,path,navigation)
            assert navigation["adjacentPosition"] in (None,"static"),(width,path,navigation)
            assert navigation["adjacentAfterBody"],(width,path,navigation)
            if "/First-Day/" in path:
                page.locator(".article-body li").last.scroll_into_view_if_needed()
                assert page.evaluate("""() => {
                    const r=document.querySelector('.article-body li:last-child').getBoundingClientRect();
                    const x=Math.min(innerWidth-12,r.left+16);
                    const y=Math.max(1,Math.min(innerHeight-1,r.top+r.height/2));
                    return !!document.elementFromPoint(x,y)?.closest('.article-body');
                }"""),(width,path,"body text covered while scrolling")
    page.set_viewport_size({"width":390,"height":844})
    page.goto(url+"/")
    assert not page.locator("#navigation").is_visible()
    page.locator("#menu-toggle").click()
    assert page.locator("#navigation").is_visible()
    page.locator("#menu-toggle").click()
    assert not page.locator("#navigation").is_visible()
    # Project pages need actual interaction tests, not merely an HTTP 200.
    for width in [320,390,768,1024,1440]:
        page.set_viewport_size({"width":width,"height":900})
        for path in ["/universe/","/epoch/","/learn/","/learn/non-life/","/learn/japanese/","/learn/english/","/career/","/explore/","/projects/","/about/"]:
            page.goto(url+path)
            dims=page.evaluate("({width:document.documentElement.scrollWidth,viewport:innerWidth})")
            assert dims["width"]<=dims["viewport"]+1,(width,path,dims)
            if path=="/about/":
                image=page.locator(".about-portrait img")
                assert image.is_visible() and image.evaluate("(img)=>img.complete && img.naturalWidth===960 && img.naturalHeight===960")
    page.set_viewport_size({"width":390,"height":844})
    page.goto(url+"/universe/zh/")
    assert page.locator("html").get_attribute("lang")=="zh-CN"
    assert page.locator(".atlas-tile").count()==6
    assert page.locator(".world-card").count()==0
    page.locator('a.atlas-tile[href="/universe/planets/"]').click()
    page.wait_for_url("**/universe/planets/")
    worlds=page.locator(".world-card").count()
    assert worlds>=8 and page.locator(".world-card:visible").count()==worlds
    page.locator('.planet-filter[data-filter="gas"]').click()
    gas=page.locator('.world-card[data-group="gas"]').count()
    assert gas>=2 and page.locator(".world-card:visible").count()==gas
    page.locator("#planet-search").fill("Saturn")
    assert page.locator(".world-card:visible").count()==1
    page.locator("#planet-search").fill("does-not-exist-987654")
    assert page.locator(".world-card:visible").count()==0
    assert page.locator("#planet-empty").is_visible()
    page.goto(url+"/universe/#earth")
    page.wait_for_url("**/universe/planets/earth/#earth")
    assert page.locator(".atlas-planet-detail").is_visible()
    assert page.locator(".deep-profile[open]").is_visible()
    page.goto(url+"/universe/spaceflight/launchers/")
    page.locator('.rocket-filter[data-filter="test"]').click()
    test_rockets=page.locator('.rocket[data-status="test"]').count()
    assert test_rockets>=1 and page.locator(".rocket:visible").count()==test_rockets
    page.locator("#language").click()
    assert page.locator("html").get_attribute("lang")=="en"
    page.reload()
    assert page.locator("html").get_attribute("lang")=="en"
    historical_manifest=json.loads((root/"epoch-src/manifest.json").read_text())
    for width in (390,1440):
        page.set_viewport_size({"width":width,"height":844 if width==390 else 900})
        for row in historical_manifest["pages"]:
            path="/epoch/"+(row["slug"]+"/" if row["slug"] else "")
            assert page.goto(url+path).ok,path
            assert page.locator("h1").count()==1,path
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,path)
            if not row["slug"]:
                era_y=page.locator(".epoch-era-tile").first.bounding_box()["y"]
                assert era_y<844,(width,path,era_y)
            if row["slug"].startswith("dossiers/"):
                assert page.locator(".dossier-num").evaluate("(el)=>{const range=document.createRange();range.selectNodeContents(el);return range.getClientRects().length===1;}"),(width,path,"chapter number must not wrap")
            if os.environ.get("NONLIFE_SCREENSHOTS") and row["slug"] in ("","chronicle","chronicle/restoration","dossiers","dossiers/parliamentary-power","dossiers/haiti-sovereignty","dossiers/zollverein","dossiers/meiji-land-tax","dossiers/postal-union"):
                out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                label=row["slug"].replace("/","-") or "home"
                page.screenshot(path=str(out/f"epoch-{label}-{width}.png"),animations="disabled")
    page.goto(url+"/epoch/")
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.locator(".epoch-era-tile").count()==6
    assert page.locator(".entry").count()==0
    cover=page.locator(".epoch-cover-image img")
    assert cover.evaluate("(img)=>img.complete && img.naturalWidth===1774 && img.naturalHeight===887")
    page.locator('a.epoch-era-tile[href="/epoch/chronicle/restoration/"]').click()
    assert page.url.endswith("/epoch/chronicle/restoration/")
    assert page.locator(".entry").count()==13
    page.goto(url+"/epoch/chronicle/")
    total_entries=page.locator(".entry").count()
    assert total_entries>=35 and page.locator(".entry:not([hidden])").count()==total_entries
    page.locator('.era-btn[data-era="0"]').click()
    era0=page.locator('.entry[data-era="0"]').count()
    assert 0<era0<total_entries and page.locator(".entry:not([hidden])").count()==era0
    page.locator("#region").select_option("britain")
    expected=page.locator('.entry[data-era="0"][data-regions~="britain"]').count()
    assert expected>0 and page.locator(".entry:not([hidden])").count()==expected
    page.locator("#theme").select_option("economy")
    expected=page.locator('.entry[data-era="0"][data-regions~="britain"][data-theme="economy"]').count()
    assert page.locator(".entry:not([hidden])").count()==expected
    page.locator("#search").fill("no-such-event-987654")
    assert page.locator(".entry:not([hidden])").count()==0
    assert page.locator("#empty").is_visible()
    page.locator("#reset").click()
    assert page.locator(".entry:not([hidden])").count()==total_entries
    page.locator("#search").fill("Meiji")
    count=page.locator(".entry:not([hidden])").count()
    assert 0<count<total_entries
    page.locator("#reset").click()
    page.goto(url+"/epoch/dossiers/")
    assert page.locator(".epoch-era-tile").count()==11
    page.locator('a.epoch-era-tile[href="/epoch/dossiers/postal-union/"]').click()
    assert "A letter across frontiers" in page.locator("h1").inner_text()
    assert page.locator(".postal-card[data-weight] > strong").all_inner_texts()==["25 c","50 c","50 c","75 c"]
    assert page.locator(".postal-ledger-row > strong").all_inner_texts()==["23 F","2 F","0 F"]
    for width in (320,390,1440):
        page.set_viewport_size({"width":width,"height":900})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,"Postal Union dossier")
        assert all(page.locator(".postal-example").nth(i).evaluate("e=>e.scrollWidth<=e.clientWidth+1") for i in range(2))
        if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
            page.locator(".postal-example").first.screenshot(path=str(out/f"epoch-postal-rates-{width}.png"),animations="disabled")
    page.locator("#language").click()
    assert "让信件越过国界" in page.locator("h1").inner_text()
    page.locator("#language").click()
    page.locator('#d11 a[href$="#e66"]').click()
    assert page.locator("#e66").is_visible()
    page.goto(url+"/epoch/#d11")
    page.wait_for_url("**/epoch/dossiers/postal-union/#d11")
    assert page.locator("#d11").is_visible()
    page.goto(url+"/epoch/chronicle/")
    page.locator("#search").fill("Treaty of Bern")
    assert page.locator(".entry:not([hidden])").count()==1 and page.locator("#e66").is_visible()
    page.goto(url+"/epoch/dossiers/")
    page.locator('a.epoch-era-tile[href="/epoch/dossiers/meiji-land-tax/"]').click()
    assert "One parcel, two ledgers" in page.locator("h1").inner_text()
    assert page.locator(".meiji-burden-row strong").all_inner_texts()==["25.00%","50.00%","20.83%","41.67%"]
    assert page.locator(".meiji-rate").all_inner_texts()==["3%","2.5%"]
    assert page.locator(".meiji-flow li").count()==4
    for width in (320,390,1440):
        page.set_viewport_size({"width":width,"height":900})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,"Meiji land-tax dossier")
        assert page.locator(".meiji-burden").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
            page.locator(".meiji-burden").screenshot(path=str(out/f"epoch-meiji-burden-{width}.png"),animations="disabled")
    page.locator("#language").click()
    assert "一块土地，两份账簿" in page.locator("h1").inner_text()
    page.locator("#language").click()
    page.locator('#d10 a[href$="#e64"]').click()
    assert page.locator("#e64").is_visible()
    page.goto(url+"/epoch/#e65")
    page.wait_for_url("**/epoch/chronicle/global-capital/#e65")
    assert page.locator("#e65 .lens").is_visible()
    page.goto(url+"/epoch/#d10")
    page.wait_for_url("**/epoch/dossiers/meiji-land-tax/#d10")
    assert page.locator("#d10").is_visible()
    page.goto(url+"/epoch/dossiers/")
    page.locator('a.epoch-era-tile[href="/epoch/dossiers/zollverein/"]').click()
    assert "A market before a nation?" in page.locator("h1").inner_text()
    assert page.locator('.zoll-area-bar strong').all_inner_texts()==['420,301','447,507','492,621','510,628']
    assert page.locator('.zoll-vote-bar strong').all_inner_texts()==['17','6','4','4','3','3','21']
    for width in (320,390,1440):
        page.set_viewport_size({"width":width,"height":900})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,"Zollverein dossier")
        assert page.locator(".zoll-table").evaluate("e=>e.scrollWidth<=e.clientWidth+1"),(width,"Settlement table should fit without horizontal scrolling")
        if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
            page.locator(".zoll-votes").screenshot(path=str(out/f"epoch-zollverein-votes-{width}.png"),animations="disabled")
            page.locator(".zoll-settlement").screenshot(path=str(out/f"epoch-zollverein-settlement-{width}.png"),animations="disabled")
    page.locator('#language').click()
    assert "先有市场" in page.locator("h1").inner_text()
    page.locator('#language').click()
    page.locator('#d09 a[href$="#e62"]').click()
    assert page.locator('#e62').is_visible()
    page.goto(url+"/epoch/#e63")
    page.wait_for_url("**/epoch/chronicle/nations/#e63")
    assert page.locator('#e63 .lens').is_visible()
    page.goto(url+"/epoch/#d09")
    page.wait_for_url("**/epoch/dossiers/zollverein/#d09")
    assert page.locator('#d09').is_visible()
    page.goto(url+"/epoch/dossiers/")
    page.locator('a.epoch-era-tile[href="/epoch/dossiers/haiti-sovereignty/"]').click()
    assert "What price freedom?" in page.locator("h1").inner_text()
    assert page.locator('.epoch-debt-bar strong').all_inner_texts()==['1.5','1.6','1.7','1.8','2.4','3.0']
    assert page.locator('.epoch-debt-equation strong').all_inner_texts()==['24','6','30']
    for width in (320,390,1440):
        page.set_viewport_size({"width":width,"height":900})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,"Haiti dossier")
        if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440):
            page.locator(".epoch-debt-schedule").screenshot(path=str(out/f"epoch-haiti-schedule-{width}.png"),animations="disabled")
    page.locator('#language').click()
    assert '自由如何被标价' in page.locator('h1').inner_text()
    page.locator('#language').click()
    page.locator('#d08 a[href$="#e60"]').click()
    assert page.locator('#e60').is_visible()
    page.goto(url+"/epoch/#e61")
    page.wait_for_url("**/epoch/chronicle/restoration/#e61")
    assert page.locator('#e61 .lens').is_visible()
    page.goto(url+"/epoch/#d08")
    page.wait_for_url("**/epoch/dossiers/haiti-sovereignty/#d08")
    assert page.locator('#d08').is_visible()
    page.goto(url+"/epoch/#d03")
    page.wait_for_url("**/epoch/dossiers/labor-and-insurance/#d03")
    assert page.locator("#d03.dossier-article").is_visible()
    page.goto(url+"/epoch/#d07")
    page.wait_for_url("**/epoch/dossiers/parliamentary-power/#d07")
    assert "Who has the last word" in page.locator("#d07 h1").inner_text()
    page.locator('#d07 a[href$="#e59"]').click()
    page.wait_for_url("**/#e59")
    assert page.locator("#e59 .lens").is_visible()
    page.goto(url+"/epoch/chronicle/")
    page.locator("#search").fill("People’s Budget")
    assert page.locator(".entry:visible").count()==1
    assert page.locator("#e58").is_visible()
    page.locator("#reset").click()
    page.locator("#language").click()
    assert page.locator("html").get_attribute("lang")=="zh-CN"
    page.reload()
    assert page.locator("html").get_attribute("lang")=="zh-CN"
    page.goto(url+"/")
    assert page.locator('.project[href="https://universe.light-year.space/"]').count()==1
    assert page.locator('.project[href="https://epoch.light-year.space/"]').count()==1
    if page.locator('html').get_attribute('lang')=='en':page.locator('#language').click()
    finance_selector = '.project[href^="https://finance.light-year.space/"]'
    assert page.locator(finance_selector).count()==1
    assert page.locator(finance_selector+' img').evaluate("(img)=>{img.loading='eager';return img.decode().then(()=>img.naturalWidth===1774 && img.naturalHeight===887)}")
    page.locator('#open-search').click()
    page.locator('#query').fill('债券')
    assert page.locator('#matches a[href="https://finance.light-year.space/zh/"]').count()==1
    page.locator('#dismiss').click()
    page.locator('#language').click()
    page.locator('#open-search').click()
    page.locator('#query').fill('derivatives')
    assert "Market Atlas" in page.locator('#matches a[href="https://finance.light-year.space/"]').inner_text()
    page.locator('#dismiss').click()
    for project_path in ('/','/projects/'):
        page.goto(url+project_path)
        assert page.locator(finance_selector).count()==1
        assert page.locator('.project').count()==4
        assert page.locator('.project[href="https://atlas.light-year.space/"]').count()==1
        if page.locator('html').get_attribute('lang')!='en':
            page.locator('#language' if project_path=='/' else '#blog-language').click()
        assert 'Market Atlas' in page.locator(finance_selector).inner_text()
        for width in (390,820,1440):
            page.set_viewport_size({"width":width,"height":900})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,project_path)
            count=page.locator(".projects").evaluate("(e)=>getComputedStyle(e).gridTemplateColumns.split(' ').length")
            finance=page.locator(finance_selector)
            if project_path=='/':
                assert count==1, (width,project_path,count)
                assert page.locator('#projects .project').count()==3
                featured=page.locator('#featured .project')
                assert featured.count()==1
                assert 'atlas.light-year.space' in featured.get_attribute('href')
                assert featured.bounding_box()['y']<finance.bounding_box()['y']
                for img in page.locator('.project .plate-image img').all():
                    assert img.evaluate("i=>getComputedStyle(i).objectFit==='contain' && Math.abs(i.clientWidth/i.clientHeight-2)<.03")
            else:
                # The catalogue retains its existing principal exhibit and three compact entries.
                assert count==(1 if width==390 else 2),(width,project_path,count)
                featured=page.locator('.projects .project').first
                assert 'atlas.light-year.space' in featured.get_attribute('href')
                assert featured.evaluate("e=>getComputedStyle(e).display")=='flex'
                assert finance.evaluate("e=>getComputedStyle(e).display")=='grid'
                first_box,finance_box=featured.bounding_box(),finance.bounding_box()
                if width==390:
                    assert first_box['y']<finance_box['y'],(width,project_path)
                else:
                    assert first_box['x']<finance_box['x'] and first_box['height']>finance_box['height'],(width,project_path)
            card=page.locator(finance_selector)
            card.scroll_into_view_if_needed()
            assert card.locator('img').evaluate("(img)=>img.decode().then(()=>img.naturalWidth===1774 && img.naturalHeight===887)")
            if os.environ.get("NONLIFE_SCREENSHOTS"):
                out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                page.locator(".projects").screenshot(path=str(out/f"finance-project-{'home' if project_path=='/' else 'catalogue'}-{width}.png"),animations="disabled")
    page.goto(url+"/")
    if page.locator('html').get_attribute('lang')=='en':page.locator('#language').click()
    assert page.locator('nav a[href="https://learn.light-year.space/zh/"]').count()==1
    assert page.locator('nav a[href="https://career.light-year.space/zh/"]').count()==1
    assert page.locator('a[href="/archives/"]').count()==0
    assert page.locator('nav a[href="/zh/about/"]').count()==1
    assert page.locator("#about-heading").count()==0
    page.goto(url+"/zh/about/")
    assert page.locator("#about-title").is_visible()
    entry=page.locator('.about-atlas[href="https://atlas.light-year.space/zh/"]')
    assert entry.count()==1 and entry.is_visible()
    assert entry.locator("img").evaluate("(img)=>{img.loading='eager';return img.decode().then(()=>img.naturalWidth===1774 && img.naturalHeight===887)}")
    assert page.locator("#world-title").inner_text() in ("万国图志","Lost Land Atlas")
    for width in (390,820,1440):
        page.set_viewport_size({"width":width,"height":900})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),width
        if os.environ.get("NONLIFE_SCREENSHOTS"):
            entry.screenshot(path=str(Path(os.environ["NONLIFE_SCREENSHOTS"])/f"about-atlas-{width}.png"))

    page.locator("#blog-language").click()
    assert page.locator("html").get_attribute("lang")=="en"
    page.locator("#blog-language").click()
    page.goto(url+"/learn/zh/")
    assert page.locator(".course-card[data-status=available]").count()==8
    cover=page.locator(".study-cover img")
    assert cover.is_visible() and cover.evaluate("(img)=>img.complete && img.naturalWidth===718 && img.naturalHeight===356")
    assert page.locator(".hero-art").count()==0
    for w in (320,390,820,1440):
        page.set_viewport_size({"width":w,"height":844 if w<800 else 900})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),w
        assert page.locator(".available-courses .course-card").first.bounding_box()["y"]<844,w
    page.set_viewport_size({"width":390,"height":844})
    assert page.locator(".course-card.planned").count()>=3
    assert page.locator(".course-card.planned a").count()==0
    assert page.locator("#roadmap").is_visible()
    assert page.locator("#open-course").get_attribute("href")=="/learn/non-life/"
    page.locator("#language").click()
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.locator(".hero h1").inner_text()=="The learning library"
    assert page.locator(".study-cover figcaption").inner_text()=="A room for curious minds"
    for w in (320,390,820,1440):
        page.set_viewport_size({"width":w,"height":844 if w<800 else 900})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),w
        assert page.locator(".available-courses .course-card").first.bounding_box()["y"]<844,w
    page.reload()
    assert page.locator("html").get_attribute("lang")=="en"
    page.locator("#language").click()
    assert page.locator(".hero h1").inner_text()=="学习空间"
    page.locator("#open-course").click()
    page.wait_for_url("**/learn/non-life/")
    assert page.locator(".course:visible").count()==0
    assert page.locator(".unit-card").count()==4
    assert page.locator(".practice-card,.visual-chart,#modules").count()==0
    page.set_viewport_size({"width":1440,"height":900})
    assert page.locator(".unit-card").first.bounding_box()["y"]<450
    shots=Path(os.environ["NONLIFE_SCREENSHOTS"]) if os.environ.get("NONLIFE_SCREENSHOTS") else None
    if shots:
        shots.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(shots/"overview-desktop.png"))
    page.set_viewport_size({"width":390,"height":844})
    if shots:page.screenshot(path=str(shots/"overview-mobile.png"))
    last=page.locator(".unit-card").last.bounding_box()
    assert last["y"]+last["height"]<=844,last
    page.set_viewport_size({"width":1440,"height":900})
    page.goto(url+"/learn/#modules")
    page.wait_for_url("**/learn/non-life/chapters/#modules")
    assert page.locator("#modules").is_visible()
    assert page.locator(".course:visible").count()==12
    page.locator("#search").fill("107")
    assert page.locator(".course:visible").count()==1
    assert page.locator(".course:visible").get_attribute("id")=="bayes"
    page.locator("#search").fill("")
    page.locator("#frequency .done-check").check()
    assert page.locator("#count").inner_text()=="1 / 12"
    page.goto(url+"/learn/non-life/")
    page.locator('a.unit-card[href$="models/"]').click()
    page.wait_for_url("**/learn/non-life/models/")
    assert page.locator(".category-card").count()==5
    page.locator('.category-card a[href$="frequency/"]').click()
    page.wait_for_url("**/learn/non-life/models/frequency/")
    assert page.locator(".done-check").is_checked()
    assert page.locator(".practice-card,.visual-chart,#formulas").count()==0
    page.locator('.lesson-path a[href$="/lab/"]').click()
    page.wait_for_url("**/learn/non-life/models/frequency/lab/")
    before=page.locator("#chart-lambda-out").inner_text()
    page.locator("#chart-lambda").evaluate("(el) => { el.value = el.value === el.max ? el.min : el.max; el.dispatchEvent(new Event('input',{bubbles:true})); }")
    assert page.locator("#chart-lambda-out").inner_text()!=before
    page.goto(url+"/learn/non-life/inference/bayes/")
    page.locator(".done-check").check()
    page.locator('.lesson-path a[href$="/prediction/"]').click()
    page.wait_for_url("**/learn/non-life/inference/bayes/prediction/")
    assert page.locator("#prediction math mfrac").count()>4
    assert page.locator("#prediction .teaching-steps>li").count()==7
    assert page.locator(".knowledge-link").count()>=1
    page.evaluate("document.fonts.ready")
    if shots:page.screenshot(path=str(shots/"bayes-derivation-desktop.png"))
    page.locator('.lesson-path a[href$="/practice/"]').click()
    page.wait_for_url("**/learn/non-life/inference/bayes/practice/")
    assert page.locator("#work-bayes-1 .teaching-steps>li").count()>=4
    page.locator("#work-bayes-1 summary").click()
    assert page.locator("#work-bayes-1 .katex-html .mfrac:visible").count()>1
    if shots:
        page.locator("#work-bayes-1 .teaching-steps").scroll_into_view_if_needed()
        page.screenshot(path=str(shots/"bayes-worked-desktop.png"))
    page.locator('.lesson-path a[href$="/lab/"]').click()
    page.locator("#beta-calc button").click()
    assert "Beta(7, 13)" in page.locator("#beta-out").inner_text()
    assert page.locator("#predict-out").inner_text()=="0.433333"
    page.goto(url+"/learn/non-life/chapters/")
    assert page.locator("#count").inner_text()=="2 / 12"
    page.reload()
    assert page.locator("#count").inner_text()=="2 / 12"
    page.locator("#reset").click()
    assert page.locator("#count").inner_text()=="0 / 12"
    page.goto(url+"/learn/non-life/models/frequency/")
    assert not page.locator(".done-check").is_checked()
    page.goto(url+"/learn/non-life/models/contract/#calculator")
    page.wait_for_url("**/learn/non-life/models/contract/lab/#calculator")
    page.locator("#claim-calc button").click()
    assert page.locator("#claim-out").inner_text()=="600.00"
    page.goto(url+"/learn/non-life/credibility/limited/lab/")
    page.locator("#cred-calc button").click()
    assert "384.16 (385)" in page.locator("#cred-out").inner_text()
    groups={"models":["frequency","severity","contract","aggregate","simulation"],"inference":["mle","fit","bayes"],"ratemaking":["utility","rating"],"credibility":["limited","buhlmann"]}
    modules=[f"/learn/non-life/{group}/{lesson}/" for group,lessons in groups.items() for lesson in lessons]
    labs={"frequency","severity","contract","fit","bayes","limited"}
    page.set_viewport_size({"width":390,"height":844})
    num_exercises=num_diagrams=num_calcs=0
    for target in modules:
        page.goto(url+target)
        assert page.locator("body").get_attribute("data-page")=="chapter"
        assert page.locator(".lesson-path").is_visible()
        assert page.locator("#concept p").count()>=3
        assert page.locator("#formulas,.practice-card").count()==0
        assert page.locator(".done-check").count()==1
        page.locator('.lesson-path a[href$="/formulas/"]').click()
        assert page.locator("#formulas math").count()>=3
        assert page.locator(".practice-card").count()==0
        page.locator('.lesson-path a[href$="/practice/"]').click()
        assert page.locator(".practice-card").count()==3
        assert page.locator("#formulas").count()==0
        for solution in page.locator(".practice-card summary").all(): solution.click()
        assert page.locator(".practice-card details[open]").count()==3
        for card in page.locator(".practice-card").all():
            assert card.locator(".teaching-steps>li").count()>=4
            assert card.locator(".teaching-steps math").count()>=3
        page.evaluate("document.fonts.ready")
        dims=page.evaluate("({width:document.documentElement.scrollWidth,viewport:innerWidth})")
        assert dims["width"]<=dims["viewport"]+1,(target,dims)
        num_exercises+=page.locator(".practice-card").count()
        if target.rstrip("/").split("/")[-1] in labs:
            page.locator('.lesson-path a[href$="/lab/"]').click()
            num_diagrams+=page.locator(".visual-chart").count();num_calcs+=page.locator(".calc").count()
    assert (num_exercises,num_diagrams,num_calcs)==(36,6,3),(num_exercises,num_diagrams,num_calcs)
    for width in (320,390,820,1440):
        page.set_viewport_size({"width":width,"height":900})
        for target in ("/learn/non-life/inference/bayes/prediction/","/learn/non-life/models/severity/normal/","/learn/non-life/inference/fit/lab/"):
            page.goto(url+target)
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,target)
            assert page.evaluate("[...document.fonts].some(f=>f.family.includes('KaTeX_Main')&&f.status==='loaded')"),(width,target)
            # Visual fraction glyphs must occupy distinct vertical positions;
            # the companion MathML is preserved for assistive technologies.
            assert page.locator(".katex-html .mfrac").first.evaluate("""e=>{const spans=e.querySelectorAll(':scope > .vlist-t > .vlist-r:first-child > .vlist > span[style]');const a=spans[0].lastElementChild.getBoundingClientRect(),b=spans[spans.length-1].lastElementChild.getBoundingClientRect();return a.top>b.top && a.height>0 && b.height>0}"""),(width,target)
            assert page.locator(".katex-mathml math mfrac").count()>0
            if width==390 and "bayes" in target and shots:
                page.locator("#prediction .teaching-steps>li").nth(2).scroll_into_view_if_needed()
                page.screenshot(path=str(shots/"bayes-derivation-mobile.png"))
    page.set_viewport_size({"width":390,"height":844})
    page.goto(url+"/learn/non-life/practice/")
    assert page.locator(".link-list a").count()==36
    page.goto(url+"/learn/non-life/tools/")
    assert page.locator(".resource-grid .card").count()==9
    for legacy,expected in [("normal","models/severity/normal/#normal"),("p-bayes","inference/bayes/practice/#p-bayes"),("work-mle-1","inference/mle/practice/#work-mle-1"),("lab","tools/"),("sprint","revision/#sprint")]:
        page.goto(url+"/learn/non-life/#"+legacy)
        page.wait_for_url("**/learn/non-life/"+expected)
    page.locator("#language").click()
    assert page.locator("html").get_attribute("lang")=="en"
    page.goto(url+"/learn/non-life/inference/bayes/#prediction")
    page.wait_for_url("**/learn/non-life/inference/bayes/prediction/#prediction")
    assert page.locator("html").get_attribute("lang")=="en"
    assert "Deep walkthrough" in page.locator("#prediction h2").inner_text()
    page.reload()
    assert page.locator("html").get_attribute("lang")=="en"
    # New K–S lab: three fixed null samples, directional maxima and p decisions.
    page.goto(url+"/learn/non-life/#fit-lab")
    page.wait_for_url("**/learn/non-life/inference/fit/lab/#fit-lab")
    page.locator("#language").click()
    assert page.locator("html").get_attribute("lang")=="zh-CN"
    assert page.locator("#ks-rows tr").count()==5
    assert page.locator("#ks-plus").inner_text()=="0.14"
    assert page.locator("#ks-minus").inner_text()=="0.22"
    assert page.locator("#ks-d").inner_text()=="0.22"
    assert page.locator("#ks-p").inner_text()=="0.924321"
    assert page.locator("#ks-rows .max-minus").inner_text()=="0.22"
    assert page.locator("#ks-decision-zh").is_visible()
    assert "不能拒绝" in page.locator("#ks-decision-zh").inner_text()
    page.locator("#ks-point").evaluate("(el) => { el.value = 2; el.dispatchEvent(new Event('input',{bubbles:true})); }")
    assert page.locator("#ks-rows tr.selected th").inner_text()=="2"
    assert "i = 2" in page.locator("#ks-observation").inner_text()
    page.locator("#ks-sample").select_option("b")
    assert page.locator("#ks-d").inner_text()=="0.65"
    assert page.locator("#ks-p").inner_text()=="0.013795"
    assert "不能拒绝" not in page.locator("#ks-decision-zh").inner_text()
    page.locator("#ks-sample").select_option("c")
    assert page.locator("#ks-d").inner_text()=="0.51"
    assert page.locator("#ks-p").inner_text()=="0.099333"
    assert "不能拒绝" in page.locator("#ks-decision-zh").inner_text()
    page.locator("#ks-alpha").select_option(".10")
    assert "不能拒绝" not in page.locator("#ks-decision-zh").inner_text()
    page.locator("#language").click()
    assert "reject H₀" in page.locator("#ks-decision-en").inner_text()
    assert page.locator("#ks-decision-en").is_visible()
    assert page.locator("html").get_attribute("lang")=="en"
    page.goto(url+"/learn/")
    assert page.locator("#open-japanese").get_attribute("href")=="/learn/japanese/"
    page.locator("#open-japanese").click()
    page.wait_for_url("**/learn/japanese/")
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.locator(".jp-directory-card").count()==4
    assert page.locator(".lesson").count()==0
    for width in [320,390,820,1440]:
        page.set_viewport_size({"width":width,"height":844 if width<=390 else 900})
        for path in ["","kana/","lessons/","lessons/greetings/","lessons/introductions/","lessons/clarification/","lessons/particles/","lessons/verbs/","lessons/daily-schedule/","practice/","practice/grammar/","roadmap/"]:
            assert page.goto(url+"/learn/japanese/"+path).ok,path
            assert page.locator("h1").count()==1,path
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,path)
            assert page.locator("html").get_attribute("lang")=="en"
            if not path:assert page.locator(".jp-directory-card").first.bounding_box()["y"]<700
            if path.startswith("lessons/") and path!="lessons/":
                assert page.locator(".lesson-head .step-no").evaluate("(el)=>{const range=document.createRange();range.selectNodeContents(el);return range.getClientRects().length===1;}"),(width,path,"lesson number must not wrap")
            if path in ("practice/","practice/grammar/"):
                answer_box=page.locator("#answers button").first.bounding_box()
                assert answer_box["y"]+answer_box["height"]<=844,(width,path,"first answer should be fully visible",answer_box)
            if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440) and path in ("","kana/","lessons/particles/","lessons/verbs/","lessons/daily-schedule/","practice/grammar/"):
                out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                label=path.strip("/").replace("/","-") or "home"
                page.screenshot(path=str(out/f"japanese-{label}-{width}.png"),animations="disabled")
    page.goto(url+"/learn/japanese/#kana")
    page.wait_for_url("**/learn/japanese/kana/#kana")
    assert page.locator(".kana-cell:not(.empty)").count()==46
    assert page.locator(".sound-cards>div").count()==4
    assert page.locator(".kana-cell b").first.inner_text()=="あ"
    page.locator("#kana-kata").click()
    assert page.locator(".kana-cell b").first.inner_text()=="ア"
    page.locator("#kana-romaji").click()
    assert page.locator("#kana-grid").evaluate("el=>getComputedStyle(el.querySelector('small')).visibility")=="hidden"
    page.goto(url+"/learn/japanese/#practice")
    page.wait_for_url("**/learn/japanese/practice/#practice")
    answers=page.locator("#answers button")
    answers.nth(0).click() # intentionally wrong
    assert "Not quite" in page.locator("#feedback").inner_text()
    assert answers.nth(1).get_attribute("class")=="correct"
    page.locator("#quiz-next").click()
    page.reload()
    assert "Question 2 / 12" in page.locator("#quiz-count").inner_text()
    assert page.locator("#quiz-progress").get_attribute("value")=="1"
    for right in [2,0,3,0,1,2,3,0,1,2,3]:
        answers.nth(right).click()
        assert "Correct." in page.locator("#feedback").inner_text()
        if page.locator("#quiz-next").is_enabled():page.locator("#quiz-next").click()
    assert page.locator("#quiz-score").inner_text()=="Correct: 11"
    assert page.locator("#quiz-progress").get_attribute("value")=="12"
    assert page.locator("#quiz-next").is_disabled()
    page.locator("#language").click()
    assert page.locator("html").get_attribute("lang")=="zh-CN"
    assert page.locator("#quiz-score").inner_text()=="答对 11 题"
    # Grammar answers use the separate local state; existing 12-question progress stays intact.
    page.goto(url+"/learn/japanese/lessons/particles/")
    assert page.locator(".sentence-map>div").count()==4
    page.locator(".reveal summary").first.click()
    assert page.locator(".reveal[open]").count()==1
    page.locator('a[href="/learn/japanese/lessons/verbs/"]').first.click()
    assert page.locator(".verb-matrix>section").count()==4
    page.locator('a[href="/learn/japanese/practice/grammar/"]').click()
    assert page.locator("#quiz-progress").get_attribute("max")=="8"
    grammar_buttons=page.locator("#answers button")
    for right in [2,0,1,3,1,2,3,0]:
        grammar_buttons.nth(right).click()
        assert "回答正确" in page.locator("#feedback").inner_text()
        if page.locator("#quiz-next").is_enabled():page.locator("#quiz-next").click()
    assert page.locator("#quiz-progress").get_attribute("value")=="8"
    page.reload()
    assert page.locator("#quiz-score").inner_text()=="答对 8 题"
    page.goto(url+"/learn/japanese/practice/")
    assert page.locator("#quiz-score").inner_text()=="答对 11 题"
    page.locator("#quiz-restart").click()
    assert page.locator("#quiz-progress").get_attribute("value")=="0"
    assert page.locator("#quiz-next").is_disabled()
    page.goto(url+"/learn/japanese/practice/grammar/")
    assert page.locator("#quiz-progress").get_attribute("value")=="8"
    # Original time drills must work even without a speech voice.
    page.goto(url+"/learn/japanese/lessons/daily-schedule/")
    assert page.locator("#sch-count").inner_text()=="第 1 / 6 题"
    assert page.locator("#sch-transcript").is_hidden()
    assert page.locator("#sch-options button").first.is_disabled()
    assert page.locator('a[href="https://www.irodori.jpf.go.jp/en/starter/audio/lesson09.html"]').count()==1
    page.locator("#sch-reveal").click()
    assert page.locator("#sch-transcript").is_visible()
    for q,right in enumerate([1,2,0,3,1,2]):
        if q:page.locator("#sch-reveal").click()
        page.locator("#sch-options button").nth(right).click()
        assert "回答正确" in page.locator("#sch-feedback").inner_text()
        assert page.locator("#sch-options button.correct").count()==1
        if q!=5:page.locator("#sch-next").click()
    assert page.locator("#sch-next").is_disabled()
    page.locator("#language").click()
    assert "Correct." in page.locator("#sch-feedback").inner_text()
    page.locator("#sch-reset").click()
    assert page.locator("#sch-count").inner_text()=="Question 1 / 6"
    assert page.locator("#sch-transcript").is_hidden()
    page.locator("#language").click()
    assert page.locator("#sch-count").inner_text()=="第 1 / 6 题"
    # Test speaking API wiring with an isolated mock, not an assertion of real sound.
    mock=page.context.new_page()
    mock.add_init_script("""Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{lang:'en-US'},{lang:'ja-JP'}],cancel:()=>{},addEventListener:()=>{},speak:(u)=>{window._lastJapaneseSpeech={text:u.text,lang:u.lang,voice:u.voice.lang,rate:u.rate};u.onstart?.();}}});window.SpeechSynthesisUtterance=class{constructor(text){this.text=text}};""")
    mock.goto(url+"/learn/japanese/lessons/daily-schedule/")
    mock.locator("#sch-speed").select_option("0.8")
    mock.locator("#sch-play").click()
    assert mock.evaluate("window._lastJapaneseSpeech")=={'text':'午後四時半に日本語の授業が始まります。','lang':'ja-JP','voice':'ja-JP','rate':0.8}
    assert mock.locator("#sch-options button").first.is_enabled()
    assert mock.locator("#sch-transcript").is_hidden()
    mock.locator("#sch-options button").nth(1).click()
    assert "回答正确" in mock.locator("#sch-feedback").inner_text()
    mock.close()
    fallback=page.context.new_page()
    fallback.add_init_script("""Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[],cancel:()=>{},addEventListener:()=>{}}});""")
    fallback.goto(url+"/learn/japanese/lessons/daily-schedule/")
    fallback.locator("#sch-play").click()
    assert "尚未检测到日语语音" in fallback.locator("#sch-voice").inner_text()
    assert fallback.locator("#sch-options button").first.is_disabled()
    fallback.locator("#sch-reveal").click()
    assert fallback.locator("#sch-options button").first.is_enabled()
    fallback.close()
    if os.environ.get("NONLIFE_SCREENSHOTS"):
        out=Path(os.environ["NONLIFE_SCREENSHOTS"])
        for width in (390,1440):
            page.set_viewport_size({"width":width,"height":900})
            page.locator("#sch-task").scroll_into_view_if_needed()
            page.screenshot(path=str(out/f"japanese-schedule-drill-{width}.png"),animations="disabled")
    page.goto(url+"/learn/zh/")
    assert page.locator("#open-english").get_attribute("href")=="/learn/english/"
    page.locator("#open-english").click()
    page.wait_for_url("**/learn/english/")
    assert page.locator("html").get_attribute("lang")=="zh-CN"
    assert page.locator(".en-directory-card").count()==3
    assert page.locator(".lesson").count()==0
    for width in [320,390,820,1440]:
        page.set_viewport_size({"width":width,"height":844 if width<=390 else 900})
        for path in ["","lessons/","lessons/introduction/","lessons/opinion/","lessons/project-update/","lessons/data-brief/","practice/","roadmap/"]:
            assert page.goto(url+"/learn/english/"+path).ok,path
            assert page.locator("h1").count()==1,path
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,path)
            if not path:
                assert page.locator(".en-directory-card").first.bounding_box()["y"]<700
                assert page.locator(".en-main .primary").first.evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(250, 228, 189)"
            if path=="lessons/":
                cards=page.locator(".en-directory-card")
                assert abs(cards.nth(0).bounding_box()["y"]-cards.nth(1).bounding_box()["y"])<1
                assert abs(cards.nth(2).bounding_box()["y"]-cards.nth(3).bounding_box()["y"])<1
            if path.startswith("lessons/") and path!="lessons/":
                assert page.locator(".lesson-head .step-no").evaluate("(el)=>{const range=document.createRange();range.selectNodeContents(el);return range.getClientRects().length===1;}"),(width,path)
            if path=="practice/":
                box=page.locator("#answers button").first.bounding_box()
                assert box["y"]+box["height"]<=844,(width,path,box)
            if os.environ.get("NONLIFE_SCREENSHOTS") and width in (390,1440) and path in ("","lessons/","lessons/data-brief/","practice/"):
                out=Path(os.environ["NONLIFE_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                label=path.strip("/").replace("/","-") or "home"
                page.screenshot(path=str(out/f"english-{label}-{width}.png"),animations="disabled")
    page.goto(url+"/learn/english/#lessons")
    page.wait_for_url("**/learn/english/lessons/")
    assert page.locator(".en-directory-card").count()==5
    page.locator('a[href="/learn/english/lessons/data-brief/"]').click()
    assert page.locator(".en-example tbody tr").count()==3
    page.locator(".en-check summary").nth(1).click()
    assert "five percentage points" in page.locator(".en-check details[open]").inner_text()
    page.locator(".task summary").click()
    assert page.locator(".task details[open]").count()==1
    page.locator("#language").click()
    assert page.locator("h1").inner_text()=="Tell the story behind the numbers"
    page.locator("#language").click()
    page.goto(url+"/learn/english/#path")
    page.wait_for_url("**/learn/english/roadmap/#path")
    assert page.locator(".route").count()==4
    page.goto(url+"/learn/english/#practice")
    page.wait_for_url("**/learn/english/practice/#practice")
    eanswers=page.locator("#answers button")
    eanswers.nth(0).click()
    assert "还差一点" in page.locator("#feedback").inner_text()
    assert eanswers.nth(1).get_attribute("class")=="correct"
    page.locator("#quiz-next").click()
    page.reload()
    assert page.locator("#quiz-progress").get_attribute("value")=="1"
    page.locator("#language").click()
    for right in [0,2,3,0,1,2,3,1,3,0,2]:
        eanswers.nth(right).click()
        assert "Correct." in page.locator("#feedback").inner_text()
        if page.locator("#quiz-next").is_enabled():page.locator("#quiz-next").click()
    assert page.locator("#quiz-score").inner_text()=="Correct: 11"
    assert page.locator("#quiz-progress").get_attribute("value")=="12"
    page.locator("#quiz-restart").click()
    assert page.locator("#quiz-progress").get_attribute("value")=="0"
    assert page.locator("#quiz-next").is_disabled()
    page.goto(url+"/")
    assert page.locator("html").get_attribute("lang")=="en"
    page.set_viewport_size({"width":1440,"height":900})
    assert page.locator('footer a[href="https://career.light-year.space/"]').is_visible()
    page.goto(url+"/career/")
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.locator(".path").count()==4
    assert page.locator(".path .source").count()==4
    page.locator("#evidence .step-link").click()
    page.locator("#track").select_option("bi")
    assert "Business intelligence" in page.locator("#track-title").inner_text()
    assert page.locator("#progress").get_attribute("value")=="0"
    page.locator(".check input").first.check()
    assert page.locator("#count").inner_text()=="1 / 4"
    assert "join" in page.locator("#next").inner_text().lower()
    page.locator("#track").select_option("finance")
    assert page.locator("#count").inner_text()=="0 / 4"
    page.locator("#track").select_option("bi")
    assert page.locator(".check input").first.is_checked()
    page.locator("#language").click()
    assert page.locator("html").get_attribute("lang")=="zh-CN"
    assert page.locator("#count").inner_text()=="1 / 4"
    for checkbox in page.locator(".check input").all():checkbox.check()
    assert page.locator("#progress").get_attribute("value")=="4"
    page.locator("#clear").click()
    assert page.locator("#count").inner_text()=="0 / 4"
    page.locator(".check input").first.check()
    page.reload()
    assert page.locator("#count").inner_text()=="0 / 4"
    assert not errors, errors
    print(f"{len(routes)} routes, {len(catalog)} blog entries, filters, calculator results, progress persistence, bilingual preference and viewport/layout checks passed")
    # Exercise Career from its public landing page, not isolated widget calls.
    from test_career import check as check_career, figures as check_career_figures
    import os
    from pathlib import Path
    career_out=Path(os.environ["NONLIFE_SCREENSHOTS"])/"career" if os.environ.get("NONLIFE_SCREENSHOTS") else None
    if career_out: career_out.mkdir(parents=True,exist_ok=True)
    check_career_figures();check_career(browser,url+"/career/",out=career_out)
    browser.close()
finally:
 server.shutdown()
