"""Render Chinese editions from the four English landing pages and their data-zh copy."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WWW = 'https://www.light-year.space/'
EDITION = {
    'index.html': (WWW, WWW+'zh/', '光年之境', 'Isaac 的文章、互动作品，以及关于星空、历史、市场与架空世界的图志。'),
    'about/index.html': (WWW+'about/', WWW+'zh/about/', '关于我', '光年之境的缘起，以及我正在构建的世界。'),
    'projects/index.html': ('https://projects.light-year.space/', 'https://projects.light-year.space/zh/', '作品集', '从行星轨道到虚构国度的海岸，翻阅四部图志。'),
    'explore/index.html': ('https://explore.light-year.space/', 'https://explore.light-year.space/zh/', '互动探索', '转动太阳系轨道仪，经营雾港，寄一张星际明信片，循着足球赛季的灯火。'),
}

def translate(source, url, target, title, description):
    page = source.replace('<html lang="en">','<html lang="zh-Hans">')
    page = re.sub(r'(<[^<>]+ data-zh="([^"]*)"[^<>]*>)[^<]*',lambda m:m[1]+m[2],page)
    page = re.sub(r'aria-label="[^"]+"( data-label-en="[^"]+" data-label-zh="([^"]+)")',r'aria-label="\2"\1',page)
    page = re.sub(r'<title>.*?</title>',f'<title>{title} · Light-year Space</title>',page)
    page = re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{description}">',page)
    page = page.replace('content="I hope one day I can travel as far as light."','content="希望有一天，我也能像光一样走得那么远。"')
    page = page.replace('placeholder="Search the site"', 'placeholder="搜索全站"')
    page = page.replace('aria-label="切换为中文">中</button>', 'aria-label="Switch to English">EN</button>')
    page = page.replace('aria-label="Navigation"', 'aria-label="主导航"').replace('aria-label="Lost Land Atlas"', 'aria-label="万国图志"')
    page = page.replace('alt="A boy among books and ancient columns looks toward a golden planet"', 'alt="少年坐在古老石柱与书卷旁，眺望金色天体和远山"')
    page = page.replace(f'data-alt-url="{target}"', f'data-alt-url="{url}"')
    page = page.replace(f'content="{url}"',f'content="{target}"')
    for original, translated, *_ in EDITION.values():
        page = page.replace(f'href="{original}"',f'href="{translated}"')
        for language in ['en','x-default']:
            page = page.replace(f'hreflang="{language}" href="{translated}"', f'hreflang="{language}" href="{original}"')
    page = page.replace('href="/about/"', 'href="/zh/about/"').replace('src="isaac-avatar.webp"', 'src="/about/isaac-avatar.webp"')
    page = page.replace('data-alt-url="/zh/"', 'data-alt-url="/"')
    page = page.replace('data-alt-url="/zh/about/"', 'data-alt-url="/about/"')
    for host in ('journal','learn','career','universe','epoch','finance','atlas'):
        root=f'https://{host}.light-year.space/'
        page=page.replace(f'href="{root}"',f'href="{root}zh/"')
    page = re.sub(r'<a class="post" href="[^"]+" data-zh-href="([^"]+)"',lambda m:f'<a class="post" href="{m[1]}" data-zh-href="{m[1]}"',page)
    page = page.replace('href="https://explore.light-year.space/matchday/"', 'href="https://explore.light-year.space/matchday/zh/"')
    page = page.replace('aria-label="Project categories"', 'aria-label="项目类别"').replace('aria-label="Explore" title="Explore"', 'aria-label="探索" title="探索"').replace('id="explore" class="blog-wrap" aria-label="Explore"', 'id="explore" class="blog-wrap" aria-label="探索"')
    return page

for filename, info in EDITION.items():
    source = ROOT / filename
    dest = ROOT / ('zh/about/index.html' if filename.startswith('about/') else source.relative_to(ROOT).parent/'zh/index.html')
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(translate(source.read_text(encoding='utf8'),*info),encoding='utf8')
