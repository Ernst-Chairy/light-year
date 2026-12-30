"""Real-browser visual proof for the illustrated Journal entrance.
The screenshots are produced from the PR checkout, never an image mockup."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import ROOT, serve

out = Path(os.environ.get("JOURNAL_SHOTS", "/tmp/journal-views"))
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p, serve(ROOT) as origin:
    browser = p.chromium.launch(channel="chrome", args=["--no-sandbox"])
    for locale, route in (("en","/blog/"),("zh","/blog/zh/")):
        for width,height in ((320,844),(390,844),(820,900),(1440,900)):
            page = browser.new_page(viewport={"width":width,"height":height}, locale="en-US", reduced_motion="reduce")
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            assert page.goto(origin+route).ok
            page.evaluate("document.fonts.ready")
            page.evaluate("""async () => {
              const art = new Image(); art.src='/blog/media/journal-night-library.webp'; await art.decode();
              for (const img of document.images) img.loading='eager';
              await Promise.all([...document.images].map(i=>i.decode()));
            }""")
            assert page.locator("html").get_attribute("lang") == ("en" if locale=="en" else "zh-Hans")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(locale,width)
            cards = page.locator(".journal-card:visible")
            total = cards.count()
            assert total >= 2
            lead = cards.first
            assert lead.bounding_box()["y"] < height-120,(width,lead.bounding_box())
            if width<=760:
                assert lead.locator(".journal-picture").bounding_box()["width"] > lead.bounding_box()["width"]*.9
            else:
                assert lead.locator(".journal-picture").bounding_box()["width"]>lead.bounding_box()["width"]*.4
            if width in (390,1440):
                page.screenshot(path=out/f"journal-{locale}-{width}.png", animations="disabled")
                page.screenshot(path=out/f"journal-{locale}-{width}-full.png", full_page=True, animations="disabled")
            page.locator("#blog-search").fill("no-matching-journal-article-59643")
            assert page.locator("#blog-empty").is_visible() and cards.count()==0
            page.locator("#blog-reset").click()
            assert cards.count()==total
            original_date = cards.first.get_attribute("data-date")
            page.locator("#blog-sort").select_option("oldest")
            assert cards.first.get_attribute("data-date") <= original_date
            page.locator("#blog-reset").click()
            assert cards.first.get_attribute("data-date")==original_date
            assert not errors, errors
            page.close()
    browser.close()
print("Journal: actual bilingual views, four widths, illustration decode, search and sort.")
