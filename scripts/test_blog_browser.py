"""Browser smoke test, using Playwright installed by the CI workflow."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import threading

root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}"
try:
 with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    ctx=browser.new_context(viewport={"width":1440,"height":900})
    page=ctx.new_page()
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    routes=["/","/blog/","/archives/","/archives/2025/","/archives/2025/03/","/tags/Kaoyan/","/tags/journal/","/tags/task/","/2025/03/12/hello-world/","/2025/03/12/First-Day/","/2025/03/14/task2/","/2025/03/26/Kaoyan-Plan/","/second-page/","/second-page/daily-routine.html","/orrery/","/harbor/","/postcards/","/universe/"]
    for path in routes:
        response=page.goto(url+path,wait_until="domcontentloaded")
        assert response and response.status==200,path
        assert page.locator("body").is_visible(),path
    page.goto(url+"/blog/")
    assert page.locator(".journal-card").count()>=4
    page.locator("#blog-search").fill("no-such-post-test-987654")
    assert page.locator(".journal-card:visible").count()==0
    page.locator("#blog-search").fill("Sun Yat-sen")
    assert page.locator(".journal-card:visible").count()>=1
    assert "Kaoyan Plan" in page.locator(".journal-card:visible").first.inner_text()
    page.locator("#blog-search").fill("")
    page.locator("#blog-language").click()
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.get_by_role("heading",name="Light-Year Journal").is_visible()
    page.get_by_role("link",name="Kaoyan Plan").click()
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.locator(".article-body").get_attribute("lang")=="en"
    assert page.locator("#Overview").is_visible()
    page.goto(url+"/")
    assert page.locator("html").get_attribute("lang")=="en"
    assert page.locator('a[href="/blog/"]').count()>=2
    for width in [320,360,390,412,480,760,768,1024,1440]:
        page.set_viewport_size({"width":width,"height":900})
        for path in ["/blog/","/archives/","/2025/03/26/Kaoyan-Plan/","/2025/03/12/hello-world/","/2025/03/12/First-Day/","/2025/03/14/task2/"]:
            page.goto(url+path)
            dimensions=page.evaluate("({width:document.documentElement.scrollWidth,viewport:innerWidth})")
            assert dimensions["width"]<=dimensions["viewport"]+1,(width,path,dimensions)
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
    assert not errors, errors
    print("18 routes, search, preserved article anchor, bilingual preference and 9 viewport widths, non-overlapping navigation and mobile menu passed")
    browser.close()
finally:
 server.shutdown()
