"""Run with: python universe/test_atlas_browser.py (Playwright Chromium installed)."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(f"http://127.0.0.1:{server.server_port}/universe/")
        assert page.locator(".world-card").count() == 8
        assert page.locator(".deep-profile").count() >= 8
        assert page.locator(".satellite-card").count() >= 13
        assert page.locator(".rocket").count() >= 14
        assert page.locator(".mission").count() >= 15
        assert page.locator(".history-entry").count() >= 11
        assert page.locator(".update-card").count() >= 1
        for w in [320, 390, 768, 1024, 1440]:
            page.set_viewport_size({"width": w, "height": 850})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), w
            a = page.locator("#compare-disk-a").bounding_box()["width"]
            b = page.locator("#compare-disk-b").bounding_box()["width"]
            assert abs(b/a - 6779/12742) < 0.025, (w,a,b)
        page.locator("#compare-b").select_option("jupiter")
        assert page.locator("#compare-diameter-b").inner_text() == "139,820"
        assert page.locator("#compare-flux-a").inner_text() == "1"
        page.locator("#language").click()
        assert page.locator("#compare-name-b").inner_text() == "Jupiter"
        page.locator('.rocket-filter[data-filter="test"]').click()
        expected = page.locator('.rocket[data-status="test"]').count()
        assert expected > 0 and page.locator(".rocket:visible").count() == expected
        page.locator('.rocket-filter[data-filter="all"]').click()
        page.locator("#rocket-search").fill("Neutron")
        assert page.locator(".rocket:visible").count() == 1
        page.locator("#rocket-search").fill("unmatchable-phrase")
        assert page.locator("#rocket-empty").is_visible()
        page.locator('.moon-filter[data-moon="neptune"]').click()
        expected = page.locator('.satellite-card[data-primary="neptune"]').count()
        assert expected >= 1 and page.locator(".satellite-card:visible").count() == expected
        assert page.locator("#moon-triton").is_visible()
        page.locator('.mission-filter[data-mission="plan"]').click()
        expected = page.locator('.mission[data-mission-status="plan"]').count()
        assert expected >= 1 and page.locator(".mission:visible").count() == expected
        page.locator('.history-filter[data-history="small"]').click()
        expected = page.locator('.history-entry[data-destination="small"]').count()
        assert expected >= 1 and page.locator(".history-entry:visible").count() == expected
        # Environment lesson: use the public reference table, not invented values.
        assert page.locator("#habitat-data tbody tr").count()==5
        assert page.locator("#habitat-graph .habitat-row").count()==5
        assert page.locator("#habitat-graph .habitat-point").count()==4
        assert page.locator('.habitat-row[data-world="moon"] .no-data').count()==1
        assert page.locator('.habitat-row[data-world="mars"] .habitat-measure').inner_text()=="0.636"
        moon=page.locator('.habitat-row[data-world="moon"] .habitat-world')
        moon.click()
        assert page.locator('.habitat-detail[data-world="moon"]').is_visible()
        assert page.locator('.habitat-detail:visible').count()==1
        assert moon.get_attribute("aria-pressed")=="true"
        page.locator('.habitat-metric[data-metric="gravity"]').click()
        assert page.locator("#habitat-graph .habitat-point").count()==5
        assert page.locator('.habitat-row[data-world="earth"] .habitat-measure').inner_text()=="1.00"
        assert page.locator('.habitat-row[data-world="titan"] .habitat-measure').inner_text()=="0.14"
        page.locator('.habitat-metric[data-metric="temperature"]').click()
        assert page.locator('.habitat-row[data-world="moon"] .habitat-range').count()==1
        assert page.locator('.habitat-row[data-world="moon"] .habitat-measure').inner_text()=="−173 / 127"
        assert "Temperature" in page.locator("#habitat-metric-title").inner_text().title()
        page.locator('.habitat-row[data-world="titan"] .habitat-world').click()
        assert "Titan" in page.locator('.habitat-detail:visible h3').inner_text()
        page.locator("#language").click()
        assert "土卫六" in page.locator('.habitat-detail:visible h3').inner_text()
        assert "温度" in page.locator("#habitat-metric-title").inner_text()
        for w in [320,390,768,1024,1440]:
            page.set_viewport_size({"width":w,"height":850})
            for metric in ("temperature","gravity","pressure"):
                page.locator(f'.habitat-metric[data-metric="{metric}"]').click()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(w,metric)
                assert page.locator("#habitat-graph .habitat-row").count()==5
        assert not errors, errors
        browser.close()
        print("Solar Atlas v2: responsive sizes, comparisons, language and filters passed")
finally:
    server.shutdown()
