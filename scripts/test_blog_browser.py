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
    for width in [360,390,768,1024,1440]:
        page.set_viewport_size({"width":width,"height":900})
        for path in ["/blog/","/archives/","/2025/03/26/Kaoyan-Plan/","/2025/03/12/hello-world/"]:
            page.goto(url+path)
            dimensions=page.evaluate("({width:document.documentElement.scrollWidth,viewport:innerWidth})")
            assert dimensions["width"]<=dimensions["viewport"]+1,(width,path,dimensions)
    assert not errors, errors
    print("18 routes, search, preserved article anchor, bilingual preference and 5 viewport widths passed")
    browser.close()
finally:
 server.shutdown()
