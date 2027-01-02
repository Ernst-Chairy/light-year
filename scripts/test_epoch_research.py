"""Check existing editorial principles and original historical source register."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html, math
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/epochref-views"); OUT.mkdir(exist_ok=True)
HOST="https://epoch.light-year.space"
PAGES={"method":"method/","sources":"sources/"}
def route(r):
    url=urlparse(r.request.url)
    if url.hostname not in ("epoch.light-year.space","light-year.space","www.light-year.space"):return r.abort()
    path=url.path
    if path.startswith(("/chronicle/","/dossiers/","/method/","/sources/","/zh/")):path="/epoch"+path
    if path=="/":path="/epoch/"
    if path.endswith("/"):path+="index.html"
    f=ROOT/path.lstrip("/")
    if f.is_file():return r.fulfill(status=200,path=str(f),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="Not found")
def run():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    assert page.locator(".mast nav a").count()==5
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--epochref-paper').trim()==='#eee4d2'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"epoch"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440):
                        page.screenshot(path=str(OUT/f"epochref-{name}-{lang}-{width}.png"),animations="disabled")
                    assert page.locator("[data-en]").evaluate_all("(es,lang)=>es.every(e=>e.textContent===(lang==='en'?e.dataset.en:e.dataset.zh))",lang)
                    if name=="method":
                        assert page.locator(".principles article").count()==4
                        assert page.locator(".principles b").all_text_contents()==["01","02","03","04"]
                        assert page.locator(".principles article").evaluate_all("""es=>es.every(e=>{const b=e.querySelector('b'),h=e.querySelector('h3'),r=document.createRange();r.selectNodeContents(b);const rr=r.getBoundingClientRect(),br=b.getBoundingClientRect(),hr=h.getBoundingClientRect();return r.getClientRects().length===1&&rr.width<=br.width+1&&rr.right<=hr.left+1&&getComputedStyle(b).whiteSpace==='nowrap'})"""),(lang,width)
                        assert page.locator(".method .action").get_attribute("href")=="https://github.com/Ernst-Chairy/victoria-epoch"
                        if width in (390,820,1440):
                            page.locator(".principles").scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"epochref-principles-{lang}-{width}.png"),animations="disabled")
                    else:
                        assert page.locator(".source-list li").count()==93
                        assert page.locator(".source-list li a").evaluate_all("es=>es.every(e=>e.target==='_blank'&&e.rel.includes('noopener')&&e.rel.includes('noreferrer')&&e.clientHeight>=44&&e.scrollWidth<=e.clientWidth+1)")
                        assert "2026" in page.locator(".source-list>p").last.inner_text()
                        if width in (390,820,1440):
                            page.locator(".source-list li").nth(92).scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"epochref-last-sources-{lang}-{width}.png"),animations="disabled")
                    if width==390:
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr("en" if lang=="zh-CN" else "zh-CN"))
                        assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                        page.locator("#language").click()
                        page.wait_for_function("document.documentElement.lang === "+repr(lang))
                        if name=="method":
                            page.locator('.mast nav a[href$="/sources/"]').click()
                            assert page.url.endswith("/sources/")
                            assert page.locator(".source-list li").count()==93
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width)
                if width==390:
                    for excluded in ("","chronicle/","dossiers/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--epochref-paper').trim()")
                ctx.close()
        # The historical reading rooms have distinct engraved backgrounds and a
        # working fixed lamplight layer. Test the real display font, motion
        # preference, persistence, and contrasting paper in the browser.
        for lang, root in (("en-US","/"),("zh-CN","/zh/")):
            ctx=browser.new_context(viewport={"width":390,"height":844},locale=lang,reduced_motion="no-preference")
            ctx.route("**/*",route)
            page=ctx.new_page()
            page.goto(HOST+root)
            page.evaluate("document.fonts.ready")
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere')).position==='fixed'")
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes('watchwork.svg')")
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='epoch-lamplight'")
            if lang=="zh-CN":
                assert page.locator('.cover-note h2').evaluate("e=>getComputedStyle(e).fontFamily.includes('Epoch Folio Brush')&&[...document.fonts].some(f=>f.family.includes('Epoch Folio Brush')&&f.status==='loaded')")
            prior=page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform")
            page.wait_for_timeout(800)
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform")!=prior
            control=page.locator('.epoch-light-toggle')
            assert control.get_attribute('aria-pressed')=='false'
            control.click()
            assert control.get_attribute('aria-pressed')=='true'
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
            page.goto(HOST+"/chronicle/revolution/")
            assert page.locator('.epoch-light-toggle').get_attribute('aria-pressed')=='true'
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes('balance.svg')")
            assert page.locator('.epoch-era-reader .entries').evaluate("e=>getComputedStyle(e).backgroundImage.includes('244, 236, 219')")
            page.goto(HOST+"/dossiers/")
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes('folios.svg')")
            page.goto(HOST+"/dossiers/meiji-land-tax/")
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes('meiji-field-portrait.webp')")
            assert page.locator('.dossier-body').evaluate("e=>{let c=getComputedStyle(e);return c.backgroundImage.includes('245, 237, 221') && c.color==='rgb(56, 43, 38)'}")
            # Pause follows the user across pages; the painted field is fixed and
            # its own gentle lamplight moves only when the user resumes.
            control=page.locator('.epoch-light-toggle')
            assert control.get_attribute('aria-pressed')=='true'
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
            control.click();assert control.get_attribute('aria-pressed')=='false'
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='epoch-meiji-lamplight'")
            before=page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform")
            page.wait_for_function("prior=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform!==prior",arg=before,timeout=10000)
            control.click();assert control.get_attribute('aria-pressed')=='true'
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
            for width,height,art in ((390,844,'postal-letters-portrait.webp'),(1440,900,'postal-letters-landscape.webp')):
                page.set_viewport_size({"width":width,"height":height})
                page.goto(HOST+"/dossiers/postal-union/")
                assert page.evaluate("a=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes(a)",art)
                control=page.locator('.epoch-light-toggle')
                assert control.get_attribute('aria-pressed')=='true'
                assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
                control.click();assert control.get_attribute('aria-pressed')=='false'
                assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='epoch-postal-window'")
                before=page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform")
                page.wait_for_function("prior=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform!==prior",arg=before,timeout=10000)
                control.click();assert control.get_attribute('aria-pressed')=='true'
                assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
            for width,height,art in ((390,844,'labor-dawn-portrait.webp'),(1440,900,'labor-dawn-landscape.webp')):
                page.set_viewport_size({"width":width,"height":height})
                page.goto(HOST+"/dossiers/labor-and-insurance/")
                assert page.evaluate("a=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes(a)",art)
                control=page.locator('.epoch-light-toggle')
                assert control.get_attribute('aria-pressed')=='true'
                assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
                control.click();assert control.get_attribute('aria-pressed')=='false'
                assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='epoch-labor-dawn'")
                before=page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform")
                page.wait_for_function("prior=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform!==prior",arg=before,timeout=10000)
                control.click();assert control.get_attribute('aria-pressed')=='true'
                assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
            for width,height,art in ((390,844,'haiti-horizon-portrait.webp'),(1440,900,'haiti-horizon-landscape.webp')):
                page.set_viewport_size({"width":width,"height":height})
                page.goto(HOST+"/dossiers/haiti-sovereignty/")
                assert page.evaluate("a=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes(a)",art)
                control=page.locator('.epoch-light-toggle')
                assert control.get_attribute('aria-pressed')=='true'
                assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
                control.click();assert control.get_attribute('aria-pressed')=='false'
                assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='epoch-haiti-tide'")
                before=page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform")
                page.wait_for_function("prior=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').transform!==prior",arg=before,timeout=10000)
                control.click();assert control.get_attribute('aria-pressed')=='true'
                assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
            page.set_viewport_size({"width":390,"height":844})
            page.goto(HOST+"/method/")
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes('compass.svg')")
            page.goto(HOST+"/sources/")
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes('bindings.svg')")
            control=page.locator('.epoch-light-toggle')
            control.click()
            assert control.get_attribute('aria-pressed')=='false'
            page.emulate_media(reduced_motion="reduce")
            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
            assert not control.is_visible()
            ctx.close()
        browser.close()
    print("Epoch research desk: 24 bilingual page/viewport combinations, all four editorial principles, 93 preserved original reference records and native language/navigation.")
if __name__=="__main__":run()
