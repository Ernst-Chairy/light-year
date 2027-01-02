"""Generate the Solar Atlas hierarchy from independent, editorial HTML fragments.

Only the editable universe-src fragments/manifest are source of truth. The
published files under universe/ remain plain static HTML for GitHub Pages.
No network access or third-party dependencies. --check fails on stale output.
"""
from pathlib import Path
from footer_copyright import copyright_notice, copyright_script
from html import escape
import json
from hashlib import sha256
import argparse
import re
from atlas_navigation import navigation_assets

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"universe-src"
PUBLIC=ROOT/"universe"
HOST="https://universe.light-year.space/"
DATA=json.loads((SRC/"manifest.json").read_text(encoding="utf-8"))
PAGES={p["slug"]:p for p in DATA["pages"]}
OBSERVED=json.loads((SRC/"observed-plates.json").read_text(encoding="utf-8"))["planets"]
NAV=[("","总览","Overview"),("planets","行星","Planets"),("worlds","其他天体","Other worlds"),("spaceflight","航天探索","Exploration"),("settlement","未来居住","Settlement"),("sources","资料","Sources")]

def bi(zh,en):
    return f'<span lang="zh-CN">{escape(zh)}</span><span lang="en">{escape(en)}</span>'

def route(slug):
    return "/universe/"+(slug+"/" if slug else "")

def crumbs(p):
    if not p["slug"]:return ""
    chain=[]
    while p["parent"] is not None:
        chain.append(p)
        p=PAGES[p["parent"]]
    nodes=[f'<a href="{route("")}">{bi("太阳系百科","Solar Atlas")}</a>']
    for page in reversed(chain[1:]):
        nodes.append(f'<a href="{route(page["slug"])}">{bi(page["zh"],page["en"])}</a>')
    nodes.append('<span aria-current="page">'+bi(chain[0]["zh"],chain[0]["en"])+'</span>')
    return '<nav class="atlas-crumb" aria-label="Breadcrumb">'+'<span class="crumb-divider" aria-hidden="true">/</span>'.join(nodes)+'</nav>'

def sky_assets():
    folder=PUBLIC/"sky"
    hashes={ext:sha256((folder/f"observatory.{ext}").read_bytes()).hexdigest()[:12] for ext in ("css","js")}
    return f'<link rel="stylesheet" href="/universe/sky/observatory.css?v={hashes["css"]}"><script defer src="/universe/sky/observatory.js?v={hashes["js"]}"></script>'

def ocean_exhibit_assets(p):
    if p["slug"]!="worlds/ocean-worlds":
        return ""
    folder=PUBLIC/"worlds"/"ocean-worlds"
    origin="/universe/worlds/ocean-worlds"
    css=sha256((folder/"exhibit.css").read_bytes()).hexdigest()[:12]
    sources=[]
    for mode in ("landscape","portrait"):
        asset=f"hidden-sea-{mode}.webp"
        version=sha256((folder/"art"/asset).read_bytes()).hexdigest()[:12]
        href=f"{origin}/art/{asset}?v={version}"
        sources.append(f'<link rel="preload" as="image" href="{href}" media="(orientation: {mode})">')
    return "".join(sources)+f'<link rel="stylesheet" href="{origin}/exhibit.css?v={css}">'

def ocean_exhibit_layer(p):
    return '<div class="ocean-exhibit-paint" aria-hidden="true"></div>' if p["slug"]=="worlds/ocean-worlds" else ""

def life_exhibit_assets(p):
    if p["slug"]!="settlement/water-loop":
        return ""
    folder=PUBLIC/"settlement"/"water-loop"
    origin="/universe/settlement/water-loop"
    css=sha256((folder/"exhibit.css").read_bytes()).hexdigest()[:12]
    assets=[]
    for mode in ("landscape","portrait"):
        name=f"second-life-{mode}.webp"
        version=sha256((folder/"art"/name).read_bytes()).hexdigest()[:12]
        assets.append(f'<link rel="preload" as="image" href="{origin}/art/{name}?v={version}" media="(orientation: {mode})">')
    return "".join(assets)+f'<link rel="stylesheet" href="{origin}/exhibit.css?v={css}">'

def life_exhibit_layer(p):
    return '<div class="life-exhibit-paint" aria-hidden="true"></div>' if p["slug"]=="settlement/water-loop" else ""

def energy_exhibit_assets(p):
    if p["slug"]!="planets/energy-balance":
        return ""
    folder=PUBLIC/"planets"/"energy-balance"
    origin="/universe/planets/energy-balance"
    css=sha256((folder/"exhibit.css").read_bytes()).hexdigest()[:12]
    assets=[]
    for mode in ("landscape","portrait"):
        name=f"sunlight-ledger-{mode}.webp"
        version=sha256((folder/"art"/name).read_bytes()).hexdigest()[:12]
        assets.append(f'<link rel="preload" as="image" href="{origin}/art/{name}?v={version}" media="(orientation: {mode})">')
    return "".join(assets)+f'<link rel="stylesheet" href="{origin}/exhibit.css?v={css}">'

def energy_exhibit_layer(p):
    return '<div class="energy-exhibit-paint" aria-hidden="true"></div>' if p["slug"]=="planets/energy-balance" else ""

def mission_exhibit_assets(p):
    if p["slug"]!="spaceflight/missions":
        return ""
    folder=PUBLIC/"spaceflight"/"missions"
    origin="/universe/spaceflight/missions"
    css=sha256((folder/"exhibit.css").read_bytes()).hexdigest()[:12]
    assets=[]
    for mode in ("landscape","portrait"):
        name=f"letters-to-stars-{mode}.webp"
        version=sha256((folder/"art"/name).read_bytes()).hexdigest()[:12]
        assets.append(f'<link rel="preload" as="image" href="{origin}/art/{name}?v={version}" media="(orientation: {mode})">')
    return "".join(assets)+f'<link rel="stylesheet" href="{origin}/exhibit.css?v={css}">'

def mission_exhibit_layer(p):
    return '<div class="mission-exhibit-paint" aria-hidden="true"></div>' if p["slug"]=="spaceflight/missions" else ""

def mission_filter_counts(text):
    # The registries are updated separately; count records at build time instead
    # of copying numbers into a label that could later become stale.
    from collections import Counter
    counts=Counter(re.findall(r'<li class="mission" data-mission-status="([^"]+)">',text))
    counts["all"]=sum(counts.values())
    def add(m):
        return m.group(1)+f'<span class="mission-filter-count">{counts[m.group(2)]}</span></button>'
    return re.sub(r'(<button class="mission-filter[^"]*"[^>]*data-mission="(all|flight|done|plan)"[^>]*>.*?)</button>',add,text)

def sky_room(slug):
    return {"":"observatory","scale":"distance","planets":"planetary","worlds":"other-worlds",
            "spaceflight":"exploration","settlement":"settlement","sources":"archives",
            "light-time":"distance"}[slug.split("/")[0]]

def sky_control():
    return '<button type="button" class="solar-motion" aria-label="Pause ambient sky" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.4"/><path class="pause" d="M9 8V16M15 8V16"/><path class="play" d="M10 8l6 4-6 4z"/></svg></button>'


def header(p):
    active=p["slug"].split("/")[0]
    links=[]
    for slug,zh,en in NAV:
        current=' aria-current="page"' if slug==active else ''
        links.append(f'<a href="{route(slug)}"{current}>{bi(zh,en)}</a>')
    return '<header data-poetic-navigation="atlas"><div class="shell site-header"><a class="brand" href="https://light-year.space/" aria-label="Light-Year home"><img class="mark atlas-star" src="/home/star.svg" width="35" height="35" alt=""> Light-Year<span class="divider">/</span><span class="brand-sub">SOLAR ATLAS</span></a><div class="solar-controls">'+sky_control()+'<button id="language" type="button" aria-label="English / 中文">English</button></div></div>\n<nav class="shell site-nav" aria-label="Atlas chapters">'+''.join(links)+'</nav></header>'

def observed_assets(p):
    slug=p["slug"]
    if slug!="planets" and not (slug.startswith("planets/") and slug.split("/")[-1] in OBSERVED):
        return ""
    version=sha256((PUBLIC/"plates"/"observations.css").read_bytes()).hexdigest()[:12]
    return f'<link rel="stylesheet" href="/universe/plates/observations.css?v={version}">'

def observed_img(key, thumbnail=False):
    rec=OBSERVED[key]
    entry=rec["small" if thumbnail else "large"]
    filename=key+("-thumb" if thumbnail else "")+".webp"
    actual=sha256((PUBLIC/"plates"/filename).read_bytes()).hexdigest()
    assert actual==entry["sha256"], filename
    alt="" if thumbnail else escape(rec["alt_zh"]+" / "+rec["alt_en"],quote=True)
    return f'<img src="/universe/plates/{filename}?v={actual[:12]}" width="{entry["width"]}" height="{entry["height"]}" alt="{alt}" decoding="async"'+(' loading="lazy"' if thumbnail else ' fetchpriority="high"')+'>'

def observed_body(p,text):
    slug=p["slug"]
    marker=lambda key: rf'<span class="orb orb-{key}"[^>]*></span>'
    if slug=="planets":
        for key in OBSERVED:
            text,n=re.subn(marker(key),f'<span class="observed-thumb" aria-hidden="true">{observed_img(key,True)}</span>',text,count=1)
            assert n==1,key
        note='<p class="observed-intro">'+bi("行星图像来自真实航天观测档案；部分为增强色、拼接或投影图。展览图不按直径比例绘制，各行星档案附任务、年代及来源，物理尺度仍以对比实验室为准。","The portraits come from actual space-mission archives, including enhanced-color images, mosaics and projections. They are not shown to scale; each planetary reading has mission, date and source. Use the comparison lab for physical dimensions.")+'</p>'
        text=text.replace('<div class="filter">',note+'<div class="filter">',1)
    elif slug.startswith("planets/") and slug.split("/")[-1] in OBSERVED:
        key=slug.split("/")[-1];r=OBSERVED[key]
        plate=f'<figure class="observed-plate" data-world="{key}"><div class="plate-window">{observed_img(key)}</div><figcaption><span class="plate-label">{bi("观测档案","OBSERVATION ARCHIVE")}<span>{escape(r["image_id"])}</span></span>{bi(r["date_zh"],r["date_en"])} · {bi(r["kind_zh"],r["kind_en"])}<span class="plate-credit">{escape(r["credit"])}</span><a class="plate-source" href="{escape(r["source"],quote=True)}" target="_blank" rel="noopener noreferrer">{bi("原始图像与说明","Original image and caption")}</a></figcaption></figure>'
        text,n=re.subn(marker(key),lambda _:plate,text,count=1)
        assert n==1,key
        text=text.replace('class="planet-heading"','class="planet-heading observed-heading"',1).replace('</figure><div>','</figure><div class="observed-heading-text">',1)
        n='<p class="observational-note">'+bi("历史观测图，不代表行星当前状态或相对大小。","Archival observation, not a live view or relative-size comparison.")+'</p>'
        text=text.replace('</h2></div></div>','</h2>'+n+'</div></div>',1)
        text=text.replace("原始资料 ↗","原始资料",1).replace("Primary source ↗","Primary source",1)
    return text


def body(p):
    text=observed_body(p,(SRC/p["source"]).read_text(encoding="utf-8").strip())
    if p["slug"]=="spaceflight/missions":text=mission_filter_counts(text)
    if not p["slug"]:return text
    # Promote the first existing section title to h1. Hubs and the comparison
    # page have their own page heading above the preserved section content.
    if p["slug"].startswith("planets/") and p["slug"]!="planets/compare":
        text,n=re.subn(r'<h2>(.*?)</h2>',r'<h1>\1</h1>',text,count=1,flags=re.S)
        assert n==1,p["slug"]
        return text
    if p["slug"]!="spaceflight" and p["slug"]!="planets/compare":
        text,n=re.subn(r'<h2>(.*?)</h2>',r'<h1>\1</h1>',text,count=1,flags=re.S)
        if n:return text
    lead=p.get("intro")
    lead_html=f'<p>{bi(lead["zh"],lead["en"])}</p>' if lead else ""
    return f'<section class="atlas-page-heading"><p class="eyebrow">SOLAR ATLAS / CHAPTER</p><h1>{bi(p["zh"],p["en"])}</h1>{lead_html}</section>\n'+text

def render(p):
    rel=p["slug"]+"/" if p["slug"] else ""
    route_script='<script src="/universe/atlas-legacy.js" defer></script>' if not rel else ""
    extras='<link rel="stylesheet" href="/universe/sun-weather.css"><script src="/universe/sun-weather.js" defer></script>' if p["slug"]=="worlds/sun-weather" else ""
    if p["slug"]=="planets/seasons":
        assets={ext:sha256((PUBLIC/"planets/seasons"/f"seasons.{ext}").read_bytes()).hexdigest()[:12] for ext in ("css","js")}
        extras=f'<link rel="stylesheet" href="/universe/planets/seasons/seasons.css?v={assets["css"]}"><script src="/universe/planets/seasons/seasons.js?v={assets["js"]}" defer></script>'
    if p["slug"]=="worlds/moons/resonance":
        directory=PUBLIC/"worlds/moons/resonance"
        assets={ext:sha256((directory/f"resonance.{ext}").read_bytes()).hexdigest()[:12] for ext in ("css","js")}
        extras=f'<link rel="stylesheet" href="/universe/worlds/moons/resonance/resonance.css?v={assets["css"]}"><script src="/universe/worlds/moons/resonance/resonance.js?v={assets["js"]}" defer></script>'
    description=escape(p["zh"]+" · "+p["en"]+" — Light-Year Solar Atlas")
    footer='<footer class="shell">'+copyright_notice()+'<a href="https://light-year.space/">'+bi("返回个人门户","Return to Light-Year")+'</a><a href="/universe/">'+bi("百科目录","Atlas directory")+'</a><a href="https://light-year.space/orrery/">'+bi("太阳系轨道实验室","Orrery")+'</a><a href="#main">'+bi("回到顶部 ↑","Back to top ↑")+'</a>'+copyright_script()+'</footer>'
    return f'''<!doctype html>
<!-- Generated by scripts/build_universe.py; edit universe-src/{p["source"]}. -->
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#080e1d">
<title>{description}</title><meta name="description" content="{description}"><link rel="canonical" href="{HOST+rel}">
<link rel="icon" href="/home/star.svg" type="image/svg+xml"><link rel="stylesheet" href="/universe/atlas.css"><script src="/universe/atlas.js" defer></script>{route_script}{extras}{navigation_assets(solar=True)}{sky_assets()}{observed_assets(p)}{ocean_exhibit_assets(p)}{life_exhibit_assets(p)}{energy_exhibit_assets(p)}{mission_exhibit_assets(p)}</head>
<body class="{'atlas-page' if rel else 'atlas-home'}" data-solar-room="{sky_room(p["slug"])}" data-solar-page="{escape(p["slug"] or "observatory")}"><div class="solar-sky" aria-hidden="true"></div>{ocean_exhibit_layer(p)}{life_exhibit_layer(p)}{energy_exhibit_layer(p)}{mission_exhibit_layer(p)}<a class="skip" href="#main">{bi('跳转到内容','Skip to content')}</a>
{header(p)}
<main id="main" class="shell {'atlas-reading' if rel else ''}">
{crumbs(p)}
{body(p)}
</main>
{footer}
</body></html>
'''

def legacy_script():
    anchors=json.dumps(DATA["anchors"],ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return f'''// Generated by scripts/build_universe.py: root anchors of the old one-page atlas.
(() => {{
  "use strict";
  const anchors={anchors};
  function preserveBookmark(){{
    let id;try{{id=decodeURIComponent(location.hash.slice(1));}}catch(_){{return;}}
    if(!Object.hasOwn(anchors,id))return;
    const scope=location.hostname==="universe.light-year.space"?"/":"/universe/";
    location.replace(scope+anchors[id]+"/"+location.search+"#"+encodeURIComponent(id));
  }}
  preserveBookmark();
  window.addEventListener("hashchange",preserveBookmark);
}})();
'''

from secondary_editions import edition

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    opt=parser.parse_args()
    outputs={PUBLIC/p["slug"]/"index.html":render(p) for p in PAGES.values()}
    home=render(PAGES[""])
    outputs[PUBLIC/"index.html"]=edition(home,"universe")
    outputs[PUBLIC/"zh/index.html"]=edition(home,"universe",True)
    outputs[PUBLIC/"atlas-legacy.js"]=legacy_script()
    changes=[]
    for path,content in outputs.items():
        if not path.exists() or path.read_text(encoding="utf-8")!=content:
            changes.append(str(path.relative_to(ROOT)))
            if not opt.check:
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(content,encoding="utf-8")
    if opt.check and changes:raise SystemExit("Stale output: "+", ".join(changes))
    print(f"{len(PAGES)} Solar Atlas pages and legacy bookmarks; {len(changes)} changed")

if __name__=="__main__":main()
