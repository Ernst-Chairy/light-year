"""Optional live smoke test; run after deployment; never run in ordinary offline CI."""
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
import argparse
from html.parser import HTMLParser

HOSTS = {
    "journal": ("/?topic=journal&date=2025", "blog-topic", "/blog/blog.js"),
    "explore": ("/", "data-passport", "/lab/shared.js"),
    "projects": ("/", "Victoria Epoch", "/home/home.css"),
    "learn": ("/", "open-course", "/learn/portal.js"),
    "universe": ("/", "planet-search", "/universe/atlas.js"),
    "epoch": ("/", "era-btn", "/epoch/atlas.js"),
    "career": ("/", "CAREER COMPASS", "/career/career.js"),
}

def fetch(host, path, *, marker=None, expected_type=None):
    req = Request(f"https://{host}.light-year.space{path}", headers={"User-Agent":"Light-Year smoke test"})
    with urlopen(req, timeout=25) as response:
        assert response.status == 200, (host, path, response.status)
        assert urlsplit(response.url).hostname == f"{host}.light-year.space", (host, response.url)
        assert response.headers.get("X-Light-Year-Subdomain") == host, (host, response.headers)
        data = response.read()
        if marker: assert marker in data.decode("utf-8"), (host, marker)
        if expected_type: assert expected_type in response.headers.get("Content-Type",""), (host,path)
        return data.decode("utf-8",errors="replace")

class Assets(HTMLParser):
    def __init__(self): super().__init__();self.assets=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=="script" and attrs.get("src","").startswith("/"): self.assets.append(attrs["src"])
        if tag=="link" and attrs.get("rel")=="stylesheet" and attrs.get("href","").startswith("/"): self.assets.append(attrs["href"])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser",action="store_true",help="Also use installed Playwright to exercise real journal and learn controls.")
    options=parser.parse_args()
    for host,(route,marker,fallback) in HOSTS.items():
        html=fetch(host,route,marker=marker,expected_type="text/html")
        assets=Assets();assets.feed(html)
        # Prefer actual asset paths advertised in the returned HTML (the Worker
        # rewrites relative paths); test at least one script/style for every host.
        chosen=next((p for p in assets.assets if p.split("?")[0].endswith(".js")),None)
        if chosen is None: chosen=next(iter(assets.assets),fallback)
        fetch(host,chosen)
        print(f"{host}: retained hostname, 200, routing header and public asset OK")
    fetch("learn","/non-life/",marker="module-directory",expected_type="text/html")
    groups={"models":["frequency","severity","contract","aggregate","simulation"],"inference":["mle","fit","bayes"],"ratemaking":["utility","rating"],"credibility":["limited","buhlmann"]}
    for group,lessons in groups.items():
        fetch("learn",f"/non-life/{group}/",marker="category-card",expected_type="text/html")
        for lesson in lessons:
            body=fetch("learn",f"/non-life/{group}/{lesson}/",marker="<math",expected_type="text/html")
            assert body.count('class="practice-card card"')==3
            a=Assets();a.feed(body)
            assert any("course.css" in asset for asset in a.assets)
    for index in ("practice","tools","revision"):
        fetch("learn",f"/non-life/{index}/",expected_type="text/html")
    fetch("learn","/non-life/math.woff2")
    fetch("learn","/non-life/course.css")
    fetch("learn","/non-life/course.js")
    fetch("learn","/japanese/",marker="kana-grid",expected_type="text/html")
    fetch("learn","/japanese/course.css")
    fetch("learn","/japanese/course.js")
    fetch("learn","/english/",marker="quiz-progress",expected_type="text/html")
    fetch("learn","/english/course.css")
    fetch("learn","/english/course.js")
    print("learn: three pretty course paths and exact child assets OK")
    fetch("career","/career/career.css")
    fetch("career","/career/career.js")
    print("career: exact public guide files OK")
    if options.browser:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={"width":390,"height":844})
            page.goto("https://journal.light-year.space/?topic=journal&date=2025")
            assert page.locator("#blog-topic").input_value()=="journal"
            assert page.locator("#blog-date").input_value()=="2025"
            assert page.locator(".journal-card:visible").count()>=1
            page.locator("#blog-search").fill("no-such-post-987654")
            assert page.locator(".journal-card:visible").count()==0
            page.locator("#blog-reset").click()
            assert page.locator(".journal-card:visible").count()>1
            assert urlsplit(page.url).hostname=="journal.light-year.space"
            page.goto("https://learn.light-year.space/")
            assert page.locator(".course-card[data-status=available]").count()==3
            assert page.locator(".course-card.planned").count()>=4
            assert page.locator(".course-card.planned a").count()==0
            page.locator("#open-course").click()
            page.wait_for_url("https://learn.light-year.space/non-life/")
            assert page.locator(".course:visible").count()==12
            assert page.locator(".practice-card,.visual-chart").count()==0
            page.locator('.unit-card a[href$="models/"]').click()
            page.wait_for_url("https://learn.light-year.space/non-life/models/")
            page.locator('.category-card a[href$="frequency/"]').click()
            page.wait_for_url("https://learn.light-year.space/non-life/models/frequency/")
            assert page.locator(".practice-card").count()==3
            assert page.locator("math mfrac").count()>0
            before=page.locator("#chart-lambda-out").inner_text()
            page.locator("#chart-lambda").evaluate("(el) => { el.value = el.value === el.max ? el.min : el.max; el.dispatchEvent(new Event('input',{bubbles:true})); }")
            assert page.locator("#chart-lambda-out").inner_text()!=before
            page.goto("https://learn.light-year.space/non-life/models/contract/#calculator")
            page.locator("#claim-calc button").click()
            assert page.locator("#claim-out").inner_text()=="600.00"
            assert urlsplit(page.url).hostname=="learn.light-year.space"
            page.goto("https://learn.light-year.space/non-life/#fit-lab")
            page.wait_for_url("https://learn.light-year.space/non-life/inference/fit/#fit-lab")
            assert page.locator("#ks-d").inner_text()=="0.22"
            page.goto("https://learn.light-year.space/non-life/inference/bayes/")
            page.evaluate("document.fonts.ready")
            assert page.locator("#prediction math mfrac").count()>4
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            page.locator("#language").click()
            assert page.locator("html").get_attribute("lang")=="en"
            assert "Deep walkthrough" in page.locator("#prediction h2").inner_text()
            page.locator("#language").click()
            page.goto("https://learn.light-year.space/")
            page.locator("#open-japanese").click()
            page.wait_for_url("https://learn.light-year.space/japanese/")
            assert page.locator(".kana-cell:not(.empty)").count()==46
            page.locator("#kana-kata").click()
            assert page.locator(".kana-cell b").first.inner_text()=="ア"
            page.locator("#answers button").nth(1).click()
            assert page.locator("#answers .correct").count()==1
            page.goto("https://learn.light-year.space/")
            page.locator("#open-english").click()
            page.wait_for_url("https://learn.light-year.space/english/")
            assert page.locator(".lesson").count()==3
            page.locator("#answers button").nth(1).click()
            assert page.locator("#answers .correct").count()==1
            assert page.locator("#quiz-progress").get_attribute("value")=="1"
            page.locator("#quiz-restart").click()
            browser.close()
            print("Live journal filter, Learn calculator, Japanese and English practice browser checks passed")

if __name__=="__main__": main()
