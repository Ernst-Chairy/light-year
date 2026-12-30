import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import ROOT,serve
pages=('blog','learn','career','universe','epoch')
with sync_playwright() as p,serve(ROOT) as url:
    browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
    for width in (320,390,820,1440):
        page=browser.new_page(viewport={'width':width,'height':900},locale='zh-CN')
        errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
        for section in pages:
            route='/'+section+'/'
            assert page.goto(url+route).ok
            assert page.locator('html').get_attribute('lang')=='en'
            assert page.locator('h1').first.is_visible()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(section,width)
            if section=='blog':page.locator('#blog-search').fill('plan')
            page.locator('#language,#blog-language').click()
            assert page.url.startswith(url+route+'zh/'),page.url
            assert page.locator('html').get_attribute('lang').startswith('zh')
            if section=='blog':assert page.locator('#blog-search').input_value()=='plan'
            page.reload()
            assert page.locator('html').get_attribute('lang').startswith('zh')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(section,width)
            page.locator('#language,#blog-language').click()
            assert page.url.startswith(url+route)
            assert page.locator('html').get_attribute('lang')=='en'
            if section=='blog':page.locator('#blog-reset').click()
            if os.environ.get('DESIGN_SHOTS') and width in (390,1440):
                out=Path(os.environ['DESIGN_SHOTS']);out.mkdir(parents=True,exist_ok=True)
                page.evaluate('Promise.all([...document.images].map(i=>{i.loading="eager";return i.decode().catch(()=>{})}))')
                page.screenshot(path=out/f'gateway-{section}-{width}.png',full_page=True)
        assert not errors,errors
        page.close()
    browser.close()
print('Native secondary entry editions: 5 gateways, 4 widths, locale override, reload and query-state preservation.')
