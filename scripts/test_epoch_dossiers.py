"""Check all existing historical dossiers, charts, bilingual reading and source navigation."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes, re, html, math
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path("/tmp/dossier-views"); OUT.mkdir(exist_ok=True)
HOST="https://epoch.light-year.space"
PAGES={"index": "","citizenship": "citizenship/","east-asia": "east-asia/","fiscal-power": "fiscal-power/","haiti-sovereignty": "haiti-sovereignty/","infrastructure-and-empire": "infrastructure-and-empire/","institutions-of-peace": "institutions-of-peace/","labor-and-insurance": "labor-and-insurance/","meiji-land-tax": "meiji-land-tax/","parliamentary-power": "parliamentary-power/","postal-union": "postal-union/","zollverein": "zollverein/"}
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
def verify_zollverein_reader(page,lang,width):
    guide=page.locator(".zoll-guide")
    assert guide.is_visible() and page.locator("#epoch-zollverein-reader-style").count()==1
    assert guide.locator("h2").inner_text()==("Read this dossier through its evidence" if lang=="en" else "循着史料读下去")
    assert guide.locator(".zoll-evidence-link strong").all_text_contents()==["420,301 → 510,628","100 − 10 = 90","58"]
    assert page.locator(".zoll-kind").all_text_contents()==(["A / RETROSPECTIVE ESTIMATES","B / ILLUSTRATIVE ONLY","C / STATUTORY ALLOCATION"] if lang=="en" else ["A / 回溯估算","B / 虚构教学算例","C / 条约法定构成"])
    ids=["zoll-area","zoll-settlement","zoll-votes","zoll-border","zoll-controls","zoll-accounts","zoll-legislation","zoll-analysis","zoll-sources"]
    links=guide.locator("a")
    assert links.evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==["#"+i for i in ids]
    assert links.evaluate_all("es=>es.every(e=>e.getBoundingClientRect().height>=44&&e.scrollWidth<=e.clientWidth+1)")
    assert page.evaluate("ids=>ids.every(id=>document.querySelectorAll('#'+id).length===1)",ids)
    assert page.locator(".zoll-chapter").count()==4
    assert page.locator(".zoll-area-bar>strong").all_text_contents()==["420,301","447,507","492,621","510,628"]
    assert page.locator(".zoll-vote-bar>strong").all_text_contents()==["17","6","4","4","3","3","21"]
    assert page.locator(".zoll-area-scale .zoll-scale-track").inner_text().split()==["0","550,000"]
    assert page.locator(".zoll-votes-scale .zoll-scale-track").inner_text().split()==["0","58"]
    assert page.locator(".zoll-threshold").inner_text()==("30 votes: majority threshold only if all 58 votes are valid." if lang=="en" else "30 票：仅当 58 票均有效时的过半门槛。")
    assert page.locator(".epoch-debt-track i").evaluate_all("es=>es.every(e=>Math.abs(e.getBoundingClientRect().width/e.parentElement.getBoundingClientRect().width*100-parseFloat(e.style.width))<.9)")
    assert page.locator(".zoll-vote-bar .epoch-debt-track").evaluate_all("es=>es.every(e=>Math.abs(parseFloat(getComputedStyle(e,'::after').left)/e.getBoundingClientRect().width-30/58)<.012)")
    rows=page.locator(".zoll-table tbody tr")
    assert rows.evaluate_all("es=>es.map(e=>Array.from(e.cells).map(c=>c.textContent.trim()))")==[["A","60%","70","54","-16"],["B","30%","20","27","+7"],["C","10%","0","9","+9"],["Total" if lang=="en" else "总计","100%","90","90","0"]]
    # All table cells are printed on the new warm folio; signs stay readable
    # without relying on colour, and positive/negative values have clear contrast.
    assert page.locator(".zoll-table tbody tr:not(:last-child) td").evaluate_all("es=>es.every(e=>getComputedStyle(e).backgroundColor==='rgb(239, 226, 201)')")
    assert page.locator(".zoll-table [data-settlement='-16'] td:last-child").evaluate("e=>getComputedStyle(e).color==='rgb(130, 62, 50)'")
    assert page.locator(".zoll-table [data-settlement='7'] td:last-child").evaluate("e=>getComputedStyle(e).color==='rgb(54, 94, 69)'")
    assert page.locator(".zoll-table th[scope='row']").count()==4
    assert page.locator(".zoll-table th[scope='col']").count()==5
    assert page.locator(".zoll-table").evaluate("e=>e.scrollWidth<=e.clientWidth+1"),(lang,width,"table overflow")
    assert page.locator(".mast").evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'")
    if width in (390,1440):
        for id in ids:
            guide.locator(f'a[href="#{id}"]').click()
            page.wait_for_url("**/#"+id)
            page.wait_for_function("id=>{const r=document.getElementById(id).getBoundingClientRect();return r.top>=-2&&r.top<innerHeight}",arg=id)
        page.locator("#language").click()
        page.wait_for_function("document.documentElement.lang === "+repr("zh-CN" if lang=="en" else "en"))
        assert page.url.endswith("#zoll-sources")
        page.locator("#language").click()
        page.wait_for_function("document.documentElement.lang === "+repr(lang))
    print(f"Zollverein {lang} {width}: source-typed index, 9 valid anchors, exact scales, votes, settlement table and original content",flush=True)

def run():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for lang in ("en","zh-CN"):
            for width in (320,390,430,820,1440,1920):
                ctx=browser.new_context(viewport={"width":width,"height":900 if width>=820 else 844},locale="zh-CN" if lang=="zh-CN" else "en-US",reduced_motion="reduce")
                ctx.route("**/*",route)
                page=ctx.new_page()
                for name,path in PAGES.items():
                    page.goto(HOST+"/dossiers/"+path,wait_until="domcontentloaded")
                    page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    page.evaluate("document.fonts.ready")
                    assert page.locator("h1").is_visible()
                    if name!="zollverein":assert page.locator("#epoch-zollverein-reader-style,.zoll-guide").count()==0
                    assert page.locator(".mast nav a").count()==5
                    assert page.evaluate("getComputedStyle(document.body,'::before').position==='fixed'")
                    assert page.evaluate("getComputedStyle(document.body).getPropertyValue('--dossier-paper').trim()==='#eee4d2'")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width,page.evaluate("document.documentElement.scrollWidth"))
                    source=(ROOT/"epoch/dossiers"/path/"index.html").read_text(encoding="utf-8")
                    href=[html.unescape(x) for x in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',source)]
                    assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                    if width in (390,820,1440) and name in ("index","meiji-land-tax","haiti-sovereignty","zollverein","postal-union","fiscal-power","labor-and-insurance"):
                        page.screenshot(path=str(OUT/f"dossier-{name}-{lang}-{width}.png"),animations="disabled")
                    assert page.locator("[data-en]").evaluate_all("(es,lang)=>es.every(e=>e.textContent===(lang==='en'?e.dataset.en:e.dataset.zh))",lang)
                    if name=="index":
                        assert page.locator(".dossier-directory a").count()==11
                        assert page.locator(".dossier-directory a").evaluate_all("es=>es.every(e=>e.clientHeight>=44&&e.scrollWidth<=e.clientWidth+1)")
                        if width==390:
                            page.locator('.dossier-directory a[href$="/meiji-land-tax/"]').click()
                            assert page.url.endswith("/dossiers/meiji-land-tax/")
                            assert page.locator("#d10").is_visible()
                    else:
                        article_id=re.search(r'class="dossier dossier-article" id="([^"]+)"',source).group(1)
                        assert page.locator("#"+article_id).is_visible()
                        assert page.locator(".dossier-body").is_visible()
                        assert page.locator(".dossier-body>p").count()>=2
                        assert page.locator(".dossier-refs a").count()>=2
                        if width in (390,820,1440) and name in ("meiji-land-tax","haiti-sovereignty","zollverein","postal-union","labor-and-insurance"):
                            page.locator(".dossier-body").first.scroll_into_view_if_needed()
                            page.screenshot(path=str(OUT/f"dossier-{name}-reading-{lang}-{width}.png"),animations="disabled")
                        if name=="meiji-land-tax":
                            assert page.locator(".meiji-flow li").count()==4
                            assert page.locator(".meiji-rate").all_text_contents()==["3%","2.5%"]
                            assert page.locator(".meiji-burden-row>strong").all_text_contents()==["25.00%","50.00%","20.83%","41.67%"]
                            assert page.locator(".meiji-track i").evaluate_all("es=>es.map(e=>parseFloat(e.style.width))")==[25,50,20.8333,41.6667]
                            # Only this dossier has an original scenic reading room. Verify
                            # the selected orientation, real decoded art and hand-lettered
                            # title, exact existing financial values, and constrained wrapping.
                            portrait=page.evaluate("matchMedia('(orientation: portrait)').matches")
                            art='meiji-field-portrait.webp' if portrait else 'meiji-field-landscape.webp'
                            other='meiji-field-landscape.webp' if portrait else 'meiji-field-portrait.webp'
                            assert page.evaluate("a=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes(a)",art)
                            assert page.evaluate("a=>!performance.getEntriesByType('resource').some(e=>e.name.includes(a))",other)
                            assert page.evaluate("""async (a)=>{const u=[...document.querySelectorAll('link[rel=preload][as=image]')].find(e=>e.href.includes(a));if(!u||!matchMedia(u.media).matches)return false;const i=new Image();i.src=u.href;await i.decode();return i.naturalWidth=== (a.includes('portrait')?1024:1672)&&i.naturalHeight===(a.includes('portrait')?1536:941)}""",art)
                            assert page.locator('.meiji-art-credit').is_visible()
                            title=page.locator('.dossier-title')
                            assert title.text_content()==('One parcel, two ledgers: the political economy of Meiji land taxation' if lang=='en' else '一块土地，两份账簿：明治地租改革的政治经济学')
                            family='Epoch Meiji Brush' if lang=='zh-CN' else 'Light Year Navigation Tangerine'
                            assert title.locator('.meiji-title-main').evaluate("""async (h,f)=>{const s=getComputedStyle(h),faces=await document.fonts.load(s.fontWeight+' '+s.fontSize+' "'+f+'"',h.textContent);const r=document.createRange();r.selectNodeContents(h);const t=r.getBoundingClientRect();return s.fontFamily.includes(f)&&faces.length>0&&faces.every(x=>x.status==='loaded')&&t.left>=-1&&t.right<=innerWidth+1&&t.height>0}""",family)
                            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
                            assert page.locator('.meiji-track i').evaluate_all("es=>es.every(e=>Math.abs(e.getBoundingClientRect().width/e.parentNode.getBoundingClientRect().width*100-parseFloat(e.style.width))<.9)")
                            assert page.locator('.meiji-rate-card').evaluate_all("es=>es.every(e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)')")
                            target=page.locator(".meiji-burden")
                        elif name=="haiti-sovereignty":
                            assert page.locator(".epoch-debt-equation strong").all_text_contents()==["24","6","30"]
                            assert page.locator(".epoch-debt-bar").count()==6
                            assert page.locator(".epoch-debt-track i").evaluate_all("es=>es.map(e=>parseFloat(e.style.width))")==[50,53.3333,56.6667,60,80,100]
                            assert page.locator(".epoch-debt-bar").evaluate_all("es=>es.map(e=>[e.dataset.annual,e.dataset.years])")==[["1.5","5"],["1.6","5"],["1.7","5"],["1.8","5"],["2.4","5"],["3.0","5"]]
                            assert page.locator(".epoch-debt-bar>strong").all_text_contents()==["1.5","1.6","1.7","1.8","2.4","3.0"]
                            assert page.locator(".epoch-debt-bar>span:first-child").all_text_contents()==["1838–1842","1843–1847","1848–1852","1853–1857","1858–1862","1863–1867"]
                            assert page.locator(".epoch-debt-track i").evaluate_all("es=>es.every(e=>Math.abs(e.getBoundingClientRect().width/e.parentNode.getBoundingClientRect().width*100-parseFloat(e.style.width))<.9)")
                            assert page.locator(".epoch-debt-equation>div").evaluate_all("es=>es.every(e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'&&e.scrollWidth<=e.clientWidth+1)")
                            assert page.locator(".epoch-debt-ledger,.epoch-debt-schedule").evaluate_all("es=>es.every(e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'&&e.getBoundingClientRect().right<=innerWidth+1)")
                            assert page.locator(".dossier-refs a").count()==7 and page.locator(".related a").count()==6
                            portrait=page.evaluate("matchMedia('(orientation: portrait)').matches")
                            art='haiti-horizon-portrait.webp' if portrait else 'haiti-horizon-landscape.webp'
                            other='haiti-horizon-landscape.webp' if portrait else 'haiti-horizon-portrait.webp'
                            assert page.evaluate("a=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes(a)",art)
                            assert page.evaluate("a=>!performance.getEntriesByType('resource').some(e=>e.name.includes(a))",other)
                            assert page.evaluate("""async (a)=>{const u=[...document.querySelectorAll('link[rel=preload][as=image]')].find(e=>e.href.includes(a));if(!u||!matchMedia(u.media).matches)return false;const i=new Image();i.src=u.href;await i.decode();return i.naturalWidth=== (a.includes('portrait')?1024:1672)&&i.naturalHeight===(a.includes('portrait')?1536:941)}""",art)
                            assert page.locator('.haiti-art-credit').is_visible()
                            title=page.locator('.dossier-title')
                            assert title.text_content()==('What price freedom? Haiti, debt and sovereignty' if lang=='en' else '自由如何被标价？海地的独立、债务与主权')
                            family='Epoch Haiti Brush' if lang=='zh-CN' else 'Light Year Navigation Tangerine'
                            assert title.locator('.haiti-title-main').evaluate("""async (h,f)=>{const s=getComputedStyle(h),faces=await document.fonts.load(s.fontWeight+' '+s.fontSize+' "'+f+'"',h.textContent);const r=document.createRange();r.selectNodeContents(h);const t=r.getBoundingClientRect();return s.fontFamily.includes(f)&&faces.length>0&&faces.every(x=>x.status==='loaded')&&t.left>=-1&&t.right<=innerWidth+1&&t.height>0}""",family)
                            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
                            assert page.locator('.mast').evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'")
                            target=page.locator(".epoch-debt-schedule")
                        elif name=="zollverein":
                            verify_zollverein_reader(page,lang,width)
                            assert page.locator(".zoll-table tbody tr").count()==4
                            assert page.locator(".zoll-table tbody tr[data-settlement]").evaluate_all("es=>es.map(e=>e.dataset.settlement)")==["-16","7","9"]
                            assert page.locator(".zoll-vote-bar").count()==7
                            assert page.locator(".zoll-area-bar").count()==4
                            target=page.locator(".zoll-table")
                        elif name=="postal-union":
                            assert page.locator(".postal-card[data-charge]").evaluate_all("es=>es.map(e=>e.dataset.charge)")==["25","50","50","75"]
                            assert page.locator(".postal-ledger-row").evaluate_all("es=>es.map(e=>e.dataset.balance)")==["23","2","0"]
                            assert page.locator(".postal-card[data-charge]").evaluate_all("es=>es.map(e=>[e.dataset.weight,e.dataset.units,e.dataset.rate])")==[["15","1","25"],["16","2","25"],["30","2","25"],["31","3","25"]]
                            assert page.locator(".postal-ledger-row").evaluate_all("es=>es.map(e=>[e.dataset.office,e.dataset.transfer])")==[["A","-2"],["B","2"],["C","0"]]
                            assert page.locator(".postal-card[data-charge]>strong").all_text_contents()==["25 c","50 c","50 c","75 c"]
                            assert page.locator(".postal-ledger-row>strong").all_text_contents()==["23 F","2 F","0 F"]
                            portrait=page.evaluate("matchMedia('(orientation: portrait)').matches")
                            art='postal-letters-portrait.webp' if portrait else 'postal-letters-landscape.webp'
                            other='postal-letters-landscape.webp' if portrait else 'postal-letters-portrait.webp'
                            assert page.evaluate("a=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes(a)",art)
                            assert page.evaluate("a=>!performance.getEntriesByType('resource').some(e=>e.name.includes(a))",other)
                            assert page.evaluate("""async (a)=>{const u=[...document.querySelectorAll('link[rel=preload][as=image]')].find(e=>e.href.includes(a));if(!u||!matchMedia(u.media).matches)return false;const i=new Image();i.src=u.href;await i.decode();return i.naturalWidth=== (a.includes('portrait')?1024:1672)&&i.naturalHeight===(a.includes('portrait')?1536:941)}""",art)
                            assert page.locator('.postal-art-credit').is_visible()
                            title=page.locator('.dossier-title')
                            assert title.text_content()==('A letter across frontiers: the Treaty of Bern and postal order' if lang=='en' else '让信件越过国界：伯尔尼条约与邮政制度')
                            family='Epoch Postal Brush' if lang=='zh-CN' else 'Light Year Navigation Tangerine'
                            assert title.locator('.postal-title-main').evaluate("""async (h,f)=>{const s=getComputedStyle(h),faces=await document.fonts.load(s.fontWeight+' '+s.fontSize+' "'+f+'"',h.textContent);const r=document.createRange();r.selectNodeContents(h);const t=r.getBoundingClientRect();return s.fontFamily.includes(f)&&faces.length>0&&faces.every(x=>x.status==='loaded')&&t.left>=-1&&t.right<=innerWidth+1&&t.height>0}""",family)
                            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
                            assert page.locator('.postal-card').evaluate_all("es=>es.every(e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)')")
                            assert page.locator('.postal-card[data-units]').evaluate_all("es=>es.every(e=>parseFloat(getComputedStyle(e.querySelector('p'),'::after').width)===17*Number(e.dataset.units)&&e.getBoundingClientRect().right<=innerWidth+1)")
                            target=page.locator(".postal-ledger")
                        elif name=="labor-and-insurance":
                            # The dates are the existing source-backed milestones; this
                            # is explicitly a chronological register, not a scaled chart.
                            assert page.locator('.labor-chronology li>strong').all_text_contents()==["1833","1880s" if lang=="en" else "1880年代","1935"]
                            assert page.locator('.labor-chronology figcaption small').text_content()==("Chronological order · not to scale" if lang=="en" else "按时间排序 · 非等比例时间轴")
                            assert page.locator('.labor-chronology li').evaluate_all("es=>es.length===3&&es.every(e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth+1)&&es[0].getBoundingClientRect().right<=es[1].getBoundingClientRect().left+1&&es[1].getBoundingClientRect().right<=es[2].getBoundingClientRect().left+1")
                            assert page.locator('.dossier-refs a').count()==3 and page.locator('.related a').count()==3
                            assert page.locator('.labor-art-credit').is_visible()
                            portrait=page.evaluate("matchMedia('(orientation: portrait)').matches")
                            art='labor-dawn-portrait.webp' if portrait else 'labor-dawn-landscape.webp'
                            other='labor-dawn-landscape.webp' if portrait else 'labor-dawn-portrait.webp'
                            assert page.evaluate("a=>getComputedStyle(document.querySelector('.epoch-atmosphere'),'::before').backgroundImage.includes(a)",art)
                            assert page.evaluate("a=>!performance.getEntriesByType('resource').some(e=>e.name.includes(a))",other)
                            assert page.evaluate("""async (a)=>{const u=[...document.querySelectorAll('link[rel=preload][as=image]')].find(e=>e.href.includes(a));if(!u||!matchMedia(u.media).matches)return false;const i=new Image();i.src=u.href;await i.decode();return i.naturalWidth=== (a.includes('portrait')?1024:1672)&&i.naturalHeight===(a.includes('portrait')?1536:941)}""",art)
                            title=page.locator('.dossier-title')
                            assert title.text_content()==('Institutionalizing uncertainty: factories, insurance and the emerging welfare state' if lang=='en' else '把不确定性纳入制度：工厂、保险与福利国家萌芽')
                            family='Epoch Labor Brush' if lang=='zh-CN' else 'Light Year Navigation Tangerine'
                            assert title.locator('.labor-title-main').evaluate("""async (h,f)=>{const s=getComputedStyle(h),faces=await document.fonts.load(s.fontWeight+' '+s.fontSize+' "'+f+'"',h.textContent);const r=document.createRange();r.selectNodeContents(h);const t=r.getBoundingClientRect();return s.fontFamily.includes(f)&&faces.length>0&&faces.every(x=>x.status==='loaded')&&t.left>=-1&&t.right<=innerWidth+1&&t.height>0}""",family)
                            assert page.evaluate("getComputedStyle(document.querySelector('.epoch-atmosphere'),'::after').animationName==='none'")
                            assert page.locator('.dossier-lens').evaluate("e=>{const c=getComputedStyle(e);return c.borderLeftWidth==='3px'&&c.backgroundImage.includes('170, 185, 163')}")
                            assert page.locator('.mast').evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'")
                            target=page.locator(".labor-chronology")
                        else: target=None
                        if target is not None:
                            assert target.evaluate("e=>e.getBoundingClientRect().right<=innerWidth+1")
                            if width in (390,820,1440):
                                target.scroll_into_view_if_needed()
                                page.screenshot(path=str(OUT/f"dossier-{name}-evidence-{lang}-{width}.png"),animations="disabled")
                        if width==390:
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr("en" if lang=="zh-CN" else "zh-CN"))
                            assert page.locator("#"+article_id).is_visible()
                            assert page.locator("a[href]").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==href
                            page.locator("#language").click()
                            page.wait_for_function("document.documentElement.lang === "+repr(lang))
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(name,lang,width)
                if width==390:
                    for excluded in ("","chronicle/","method/","sources/"):
                        page.goto(HOST+"/"+excluded,wait_until="domcontentloaded")
                        assert not page.evaluate("getComputedStyle(document.body).getPropertyValue('--dossier-paper').trim()")
                ctx.close()
        browser.close()
    print("Dossiers: 144 bilingual page/viewport combinations; 11 original readers, translated text, all links, financial evidence and bar proportions, directory and language interactions.")
if __name__=="__main__":run()
