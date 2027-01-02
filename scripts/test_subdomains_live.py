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
    "universe": ("/", "atlas-directory", "/universe/atlas.js"),
    "epoch": ("/", "epoch-era-tile", "/epoch/atlas.js"),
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
    for route,marker in (("/planets/","planet-search"),("/planets/earth/","atlas-planet-detail"),("/planets/compare/","compare-lab"),("/worlds/moons/","satellite-card"),("/spaceflight/launchers/","rocket-search"),("/settlement/environments/","habitat-data"),("/light-time/","light-rows")):
        fetch("universe",route,marker=marker,expected_type="text/html")
    for route,marker in (("/chronicle/","era-btn"),("/chronicle/revolution/","e01"),("/dossiers/","dossier-directory"),("/dossiers/parliamentary-power/","d07"),("/sources/","source-list")):
        fetch("epoch",route,marker=marker,expected_type="text/html")
    fetch("learn","/non-life/",marker="unit-card",expected_type="text/html")
    fetch("learn","/excel/resources/",marker="Excel 学习资料与练习顺序",expected_type="text/html")
    groups={"models":["frequency","severity","contract","aggregate","simulation"],"inference":["mle","fit","bayes"],"ratemaking":["utility","rating"],"credibility":["limited","buhlmann"]}
    labs={"frequency","severity","contract","fit","bayes","limited"}
    checks=[]
    for group,lessons in groups.items():
        checks.append((f"/non-life/{group}/","category-card"))
        for lesson in lessons:
            base=f"/non-life/{group}/{lesson}/"
            checks += [(base,'id="concept"'),(base+"formulas/","katex-html"),(base+"practice/","practice-card")]
            if lesson in labs:checks.append((base+"lab/","visual-chart"))
    checks += [("/non-life/models/severity/normal/","normal-section"),("/non-life/inference/bayes/prediction/","teaching-steps"),("/non-life/ratemaking/rating/rate-level/","teaching-steps")]
    checks += [(f"/non-life/{index}/",marker) for index,marker in (("chapters","module-directory"),("practice","link-list"),("tools","resource-grid"),("revision",'id="sprint"'))]
    from concurrent.futures import ThreadPoolExecutor
    def check(pair):
        route,marker=pair
        body=fetch("learn",route,marker=marker,expected_type="text/html")
        if route.endswith("/practice/") and route.count("/")>3: assert body.count('class="practice-card card"')==3,route
        a=Assets();a.feed(body);assert any("course.css" in asset for asset in a.assets),route
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(check,checks))
    fetch("learn","/non-life/katex/katex.min.css")
    fetch("learn","/non-life/katex/fonts/KaTeX_Main-Regular.woff2")
    fetch("learn","/non-life/katex/fonts/KaTeX_Math-Italic.woff2")
    fetch("learn","/non-life/course.css")
    fetch("learn","/non-life/course.js")
    print("learn: all 54 reading/course routes and representative local KaTeX assets OK")
    fetch("learn","/japanese/",marker="jp-home-directory",expected_type="text/html")
    for sub,marker in (("kana","kana-grid"),("lessons","jp-directory"),("lessons/greetings","MEETING SOMEONE"),("lessons/introductions","INTRODUCING YOURSELF"),("lessons/clarification","WHEN WORDS MOVE TOO FAST"),("lessons/particles","sentence-map"),("lessons/verbs","verb-matrix"),("practice","quiz-progress"),("practice/grammar",'data-quiz="grammar"'),("roadmap","A LONGER JOURNEY")):
        fetch("learn","/japanese/"+sub+"/",marker=marker,expected_type="text/html")
    fetch("learn","/japanese/course.css")
    fetch("learn","/japanese/course.js")
    fetch("learn","/english/",marker="en-home-directory",expected_type="text/html")
    for sub,marker in (("lessons","en-directory"),("lessons/introduction","GETTING TO KNOW SOMEONE"),("lessons/opinion","A REASONED OPINION"),("lessons/project-update","WORKING TOGETHER"),("lessons/data-brief","en-example"),("practice","quiz-progress"),("roadmap","route-grid")):
        fetch("learn","/english/"+sub+"/",marker=marker,expected_type="text/html")
    fetch("learn","/english/course.css")
    fetch("learn","/english/course.js")
    for route,marker in (("/excel/","BUSINESS EXCEL / FIELD GUIDE"),("/excel/cleaning/","COUNTIF"),("/excel/analysis/","SUMIFS")):
        fetch("learn",route,marker=marker,expected_type="text/html")
    fetch("learn","/excel/course.css")
    fetch("learn","/excel/course.js")
    fetch("learn","/excel/files/orders.csv",marker="O-011")
    fetch("learn","/excel/files/products.csv",marker="unit_cost_usd")
    for route in ("/career-roadmap/","/career-roadmap/week-1/","/career-roadmap/week-2/","/career-roadmap/week-3/","/career-roadmap/week-4/"):
        fetch("learn",route,marker="road-progress",expected_type="text/html")
    fetch("learn","/career-roadmap/roadmap.css")
    fetch("learn","/career-roadmap/roadmap.js")
    print("learn: four course paths, four-week roadmap, exact assets and Excel CSV downloads OK")
    fetch("career","/career/career.css")
    fetch("career","/career/career.js")
    for route in ("paths/project","paths/management","paths/bi","paths/finance","paths/market-development","cases/rollout","cases/margin","evidence"):
        fetch("career","/"+route+"/",marker='id="language"',expected_type="text/html")
    for file,marker in (("channel-ledger.csv","unit_procurement_cny"),("rollout-tasks.csv","baseline_workdays"),("reconcile.sql","WITH lines AS"),("decision-note.md","Decision requested"),("analysis-brief.md","Contribution bridge"),("evidence-brief.md","portfolio brief"),("market-discovery-brief.md","Overseas market discovery brief")):
        fetch("career","/files/"+file,marker=marker)
    from urllib.error import HTTPError
    for route in ("/cases/unknown/","/files/resume.md","/career/private.json","/home/type/private.woff","/files/"):
        try: fetch("career",route)
        except HTTPError as error: assert error.code==404,(route,error.code)
        else: raise AssertionError(("expected 404",route))
    print("career: four paths, two interactive cases, checklist, six exact downloads and five denied paths OK")
    if options.browser:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(locale='zh-CN',viewport={"width":390,"height":844})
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
            assert page.locator(".course-card[data-status=available]").count()==8
            assert page.locator(".course-card.planned").count()>=4
            assert page.locator(".course-card.planned a").count()==0
            page.locator("#open-course").click()
            page.wait_for_url("https://learn.light-year.space/non-life/")
            assert page.locator(".course:visible").count()==0 and page.locator(".unit-card").count()==4
            assert page.locator(".practice-card,.visual-chart").count()==0
            page.locator('a.unit-card[href$="models/"]').click()
            page.wait_for_url("https://learn.light-year.space/non-life/models/")
            page.locator('.category-card a[href$="frequency/"]').click()
            page.wait_for_url("https://learn.light-year.space/non-life/models/frequency/")
            assert page.locator(".practice-card").count()==0
            page.locator('.lesson-path a[href$="/lab/"]').click()
            before=page.locator("#chart-lambda-out").inner_text()
            page.locator("#chart-lambda").evaluate("(el) => { el.value = el.value === el.max ? el.min : el.max; el.dispatchEvent(new Event('input',{bubbles:true})); }")
            assert page.locator("#chart-lambda-out").inner_text()!=before
            page.goto("https://learn.light-year.space/non-life/models/contract/#calculator")
            page.wait_for_url("https://learn.light-year.space/non-life/models/contract/lab/#calculator")
            page.locator("#claim-calc button").click()
            assert page.locator("#claim-out").inner_text()=="600.00"
            assert urlsplit(page.url).hostname=="learn.light-year.space"
            page.goto("https://learn.light-year.space/non-life/#fit-lab")
            page.wait_for_url("https://learn.light-year.space/non-life/inference/fit/lab/#fit-lab")
            assert page.locator("#ks-d").inner_text()=="0.22"
            page.goto("https://learn.light-year.space/non-life/inference/bayes/prediction/")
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
            assert page.locator(".jp-directory-card").count()==4
            page.goto("https://learn.light-year.space/japanese/#kana")
            page.wait_for_url("https://learn.light-year.space/japanese/kana/#kana")
            assert page.locator(".kana-cell:not(.empty)").count()==46
            page.locator("#kana-kata").click()
            assert page.locator(".kana-cell b").first.inner_text()=="ア"
            page.goto("https://learn.light-year.space/japanese/#practice")
            page.wait_for_url("https://learn.light-year.space/japanese/practice/#practice")
            page.locator("#answers button").nth(1).click()
            assert page.locator("#answers .correct").count()==1
            page.goto("https://learn.light-year.space/")
            page.locator("#open-english").click()
            page.wait_for_url("https://learn.light-year.space/english/")
            assert page.locator(".en-directory-card").count()==3
            page.goto("https://learn.light-year.space/english/#practice")
            page.wait_for_url("https://learn.light-year.space/english/practice/#practice")
            page.locator("#answers button").nth(1).click()
            assert page.locator("#answers .correct").count()==1
            assert page.locator("#quiz-progress").get_attribute("value")=="1"
            page.locator("#quiz-restart").click()
            browser.close()
            print("Live journal filter, Learn calculator, Japanese and English practice browser checks passed")

if __name__=="__main__": main()
