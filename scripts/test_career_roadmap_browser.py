"""Test the public 24-session career learning route and local-only completion state."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_design import serve, ROOT

def check(browser,origin,out):
    for width in (320,390,820,1440):
        page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':900},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        def audit(name):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,name)
            assert page.locator('h1').count()==1
            header=page.locator('.library-navwrap').bounding_box()
            logo=page.locator('.library-brand img').bounding_box()
            assert header['height']==(82 if width>1080 else 74 if width>760 else 66),(width,name,header)
            assert abs(logo['width']-(39 if width>850 else 34 if width>375 else 31))<.1
            left=max(.078*width,(width-1250)/2) if width>1080 else (.06 if width>850 else .05 if width>760 else .056)*width
            assert abs(header['x']-left)<2,(width,name,header)
            assert page.locator('#language').bounding_box()['height']==42
            assert page.locator('.library-brand').inner_text()=='Light-year'
            assert page.locator('#library-nav a').count()==5
            assert page.locator('#library-nav a').evaluate_all("es=>es.map(e=>e.getAttribute('href'))")==['/learn/career-roadmap/']+[f'/learn/career-roadmap/week-{i}/' for i in range(1,5)]
            assert page.locator('.library-footer a').count()==0
            assert page.locator('.library-footer').inner_text()==page.evaluate("'© '+new Date().getFullYear()+' Isaac Cheney'")
            assert page.locator('.library-sky').evaluate("e=>getComputedStyle(e).position==='fixed' && e.getBoundingClientRect().width===innerWidth")
            assert page.locator('.library-nebula').evaluate("e=>getComputedStyle(e).backgroundImage.includes(matchMedia('(orientation:landscape)').matches?'/home/art/library-nebula-landscape.webp':'/home/art/library-nebula.webp') && getComputedStyle(e).animationName==='none'")
            assert page.locator('.roadmap-main .primary').first.evaluate("e=>getComputedStyle(e).textShadow==='none'")
            if width<=900:
                assert page.locator('#library-menu').is_visible() and page.locator('#library-nav').is_hidden()
                page.locator('#library-menu').press('Enter')
                assert page.locator('#library-nav').is_visible()
                page.keyboard.press('Escape')
                assert page.locator('#library-nav').is_hidden()
            else:
                assert page.locator('#library-nav').is_visible() and page.locator('#library-menu').is_hidden()
            page.evaluate('document.activeElement.blur()')
            if out and width in (390,1440):page.screenshot(path=str(out/f'roadmap-{name}-{width}.png'),animations='disabled')
        page.goto(origin+'/learn/zh/')
        if page.locator('#library-menu').is_visible():page.locator('#library-menu').click()
        page.locator('header a[href$="/career-roadmap/"]').click()
        assert page.url.endswith('/career-roadmap/')
        assert page.locator('.week-card').count()==4
        assert page.locator('#road-count').inner_text()=='0 / 24'
        audit('home')
        page.locator('.week-card a').first.click()
        assert page.url.endswith('/week-1/')
        assert page.locator('.road-day').count()==6
        assert page.locator('input[data-day]').evaluate_all('els=>els.map(e=>Number(e.dataset.day))')==[1,2,4,5,6,7]
        audit('week1')
        assert page.locator('a[href="https://learn.light-year.space/excel/resources/"]').count()==1
        page.locator('input[data-day="1"]').check()
        assert page.locator('#road-count').inner_text()=='1 / 24'
        page.reload()
        assert page.locator('input[data-day="1"]').is_checked()
        page.locator('#language').click()
        assert page.locator('h1').inner_text()=='Excel and project delivery'
        assert page.locator('html').get_attribute('lang')=='en'
        assert page.locator('input[data-day="1"]').is_checked()
        page.locator('.road-pager a[href$="week-2/"]').click()
        assert page.url.endswith('/week-2/')
        assert page.locator('h1').inner_text()=='SQL and project 1 delivery'
        assert page.locator('#road-count').inner_text()=='1 / 24'
        page.locator('input[data-day="8"]').check()
        assert page.locator('#road-count').inner_text()=='2 / 24'
        audit('week2-en')
        page.locator('.road-pager a[href$="week-3/"]').click()
        assert page.locator('h1').inner_text()=='Python and Southeast Asian market entry'
        assert page.locator('.road-day').count()==6
        assert page.locator('a[href="https://data.worldbank.org/"]').count()==1
        page.locator('.road-pager a[href$="week-4/"]').click()
        assert page.locator('h1').inner_text()=='Power BI, financial modelling and portfolio'
        assert page.locator('.road-day').count()==6
        assert page.locator('input[data-day="28"]').count()==1
        audit('week4-en')
        page.locator('.road-pager a[href="/learn/career-roadmap/"]').click()
        assert page.locator('#road-count').inner_text()=='2 / 24'
        assert page.locator('.week-count').all_text_contents()==['1 / 6','1 / 6','0 / 6','0 / 6']
        page.locator('.week-card a').first.click()
        page.locator('input[data-day="1"]').uncheck()
        assert page.locator('#road-count').inner_text()=='1 / 24'
        page.locator('#language').click()
        assert page.locator('h1').inner_text()=='Excel 与项目管理'
        assert not errors,errors
        page.close()
if __name__=='__main__':
    out=Path(os.environ['NONLIFE_SCREENSHOTS']) if os.environ.get('NONLIFE_SCREENSHOTS') else None
    if out:out.mkdir(parents=True,exist_ok=True)
    with serve(ROOT) as origin,sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
        check(browser,origin,out);browser.close()
    print('Career roadmap: 5 pages, 24 sessions, navigation, local progress, bilingual and four viewports passed.')
