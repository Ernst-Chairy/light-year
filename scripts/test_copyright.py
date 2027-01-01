"""Real local browser rollover regression; no external requests or user state."""
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import mimetypes, os
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.getenv("COPYRIGHT_SHOTS","/tmp/copyright-views"));OUT.mkdir(parents=True,exist_ok=True)

def route(r):
    url=urlsplit(r.request.url);host=url.hostname.split(".")[0];path=url.path
    if host not in ("www","journal","projects","explore","universe","epoch","learn","career"):return r.abort()
    roots={"journal":"blog","projects":"projects","explore":"explore","universe":"universe","epoch":"epoch","learn":"learn","career":"career"}
    if host in roots:
        if path in ("/","/zh/"):path="/"+roots[host]+path
        elif host in ("universe","epoch","learn","career") and not path.startswith(("/home/","/blog/","/universe/","/epoch/","/learn/","/career/")):
            path="/"+host+path
    if path.endswith("/"):path+="index.html"
    f=(ROOT/path.lstrip("/")).resolve()
    if f.is_relative_to(ROOT) and f.is_file():
        return r.fulfill(path=f,content_type=mimetypes.guess_type(path)[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")

def run():
    pages=(
        ("www","/about/"),("www","/zh/about/"),
        ("projects","/"),("projects","/zh/"),("explore","/"),("explore","/zh/"),
        ("journal","/"),("journal","/zh/"),("journal","/2025/03/12/First-Day/"),
        ("journal","/blog/observations/"),("journal","/blog/fusheng/"),
        ("universe","/"),("universe","/zh/"),("universe","/planets/"),("universe","/light-time/"),
        ("epoch","/"),("epoch","/zh/"),("epoch","/chronicle/"),
        ("explore","/orrery/"),("explore","/postcards/"),("explore","/harbor/"),
        ("explore","/matchday/"),("explore","/matchday/zh/"),
    )
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH","/usr/bin/google-chrome"),args=["--no-sandbox","--disable-dev-shm-usage"])
        ctx=browser.new_context(viewport={"width":390,"height":844},timezone_id="UTC",locale="en-US",reduced_motion="reduce")
        ctx.route("**/*",route)
        for i,(host,path) in enumerate(pages):
            page=ctx.new_page()
            page.clock.install(time=datetime(2034,12,31,23,59,50,tzinfo=timezone.utc))
            assert page.goto(f"https://{host}.light-year.space{path}",wait_until="domcontentloaded").status==200
            footer=page.locator("footer");label=footer.locator("[data-copyright-year]")
            assert label.count()==1,(host,path)
            assert label.inner_text()=="2034",(host,path,label.inner_text())
            assert "© 2034 Isaac Cheney" in footer.inner_text(),(host,path)
            if host=="journal":assert footer.locator('a[href="/atom.xml"]').count()==1
            if "matchday" in path:
                assert "2026–27" in footer.inner_text() and footer.locator('a[href*="#sources"]').count()==1
            if host=="epoch":assert "1789–1939" in footer.inner_text()
            page.clock.fast_forward(20_000)
            assert label.inner_text()=="2035" and "© 2035 Isaac Cheney" in footer.inner_text(),(host,path,label.inner_text())
            if (host,path) in (("www","/about/"),("journal","/"),("universe","/planets/"),("epoch","/chronicle/"),("explore","/matchday/")):
                footer.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT/f"{i}-{host}-390.png"),animations="disabled")
            page.close()
        ctx.close()
        for host,path in (("www","/"),("www","/zh/"),("learn","/"),("learn","/sql/"),("career","/"),("career","/projects/profile/")):
            c=browser.new_context(viewport={"width":390,"height":844},timezone_id="UTC",reduced_motion="reduce")
            c.route("**/*",route);page=c.new_page()
            page.clock.set_fixed_time(datetime(2035,1,1,tzinfo=timezone.utc))
            assert page.goto(f"https://{host}.light-year.space{path}",wait_until="domcontentloaded").status==200
            page.wait_for_function("document.querySelector('footer')?.innerText.includes('© 2035 Isaac Cheney')")
            c.close()
        browser.close()
    print("23 footer routes rollover 2034→2035 while open; six existing Home/Learn/Career future-date controllers; RSS, archive period and licensing retained.")

if __name__=="__main__":run()
