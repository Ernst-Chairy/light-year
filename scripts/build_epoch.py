"""Build the historical reading atlas from independent bilingual fragments."""
from pathlib import Path
from footer_copyright import copyright_notice, copyright_script
from html import escape
from html.parser import HTMLParser
import argparse,hashlib,json,re
from atlas_navigation import navigation_assets

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"epoch-src"
PUBLIC=ROOT/"epoch"
HOST="https://epoch.light-year.space/"
MANIFEST=json.loads((SRC/"manifest.json").read_text())
PAGES={p["slug"]:p for p in MANIFEST["pages"]}
NAV=[("","总览","Overview"),("chronicle","历史纪事","Chronicle"),("dossiers","专题档案","Dossiers"),("method","方法","Approach"),("sources","资料","Sources")]
def bi(zh,en):return f'<span data-en="{escape(en,quote=True)}">{escape(zh)}</span>'
def route(slug):return "/epoch/"+(slug+"/" if slug else "")
def navigation(p):
    active=p["slug"].split("/")[0]
    links=[]
    for slug,zh,en in NAV:
        ar=' aria-current="page"' if slug==active else ''
        links.append(f'<a href="{route(slug)}"{ar}>{bi(zh,en)}</a>')
    return '<header class="mast ly-mast" data-poetic-navigation="atlas"><a class="brand ly-brand" href="https://light-year.space/"><img src="/home/star.svg" width="35" height="35" alt="">Light-Year <small>/ EPOCH</small></a><nav aria-label="Historical atlas">'+''.join(links)+'</nav><button id="language" type="button" aria-label="Switch to English">EN</button></header>'
def crumbs(p):
    if not p["slug"]:return ""
    chain=[]
    while p["parent"] is not None:
        chain.append(p);p=PAGES[p["parent"]]
    nodes=[f'<a href="{route("")}">Victoria Epoch</a>']
    nodes += [f'<a href="{route(item["slug"])}">{bi(item["zh"],item["en"])}</a>' for item in reversed(chain[1:])]
    nodes.append('<span aria-current="page">'+bi(chain[0]["zh"],chain[0]["en"])+'</span>')
    return '<nav class="wrap epoch-crumb" aria-label="Breadcrumb">'+'<span aria-hidden="true">/</span>'.join(nodes)+'</nav>'
class Keywords(HTMLParser):
    def __init__(self):
        super().__init__();self.terms=[]
    def handle_data(self,text):self.terms.append(text)
    def handle_starttag(self,tag,attrs):
        en=dict(attrs).get("data-en")
        if en:self.terms.append(en)

def chronology_index():
    # Use the full canonical source for bilingual search; only the short
    # opening text and tags are visible in the index. No second manual copy.
    order=("revolution","restoration","nations","global-capital","great-war","fragile-peace")
    output=['<div class="wrap timeline">']
    for slug in order:
        era=PAGES["chronicle/"+slug]
        fragment=(SRC/era["source"]).read_text(encoding="utf-8")
        header=re.search(r'<div class="era-head">.*?</div></div>',fragment,re.S)
        assert header,slug
        output.append('<section class="era">'+header.group().replace("h1>","h2>"))
        for match in re.finditer(r'(<article class="entry" id="(e\d+)"[^>]*>)(.*?)</article>',fragment,re.S):
            tag,ident,content=match.groups()
            keys=Keywords();keys.feed(content)
            summary=re.sub(r'<aside class="lens">.*?</aside>|<p class="(?:references|dossier-link)">.*?</p>',"",content,flags=re.S)
            summary=re.sub(r'(</div>\s*)$',lambda m:'<p class="entry-open"><a href="'+route(era["slug"])+'#'+ident+'">'+bi("阅读全文与史料 →","Read the record & sources →")+'</a></p>'+m.group(),summary,count=1)
            assert "entry-open" in summary,ident
            output.append(tag[:-1]+' data-search="'+escape(" ".join(" ".join(keys.terms).split()),quote=True)+'">'+summary+'</article>')
        output.append("</section>")
    output.append('<p class="empty" id="empty" hidden>'+bi("找不到符合条件的历史记录。","No historical records match these filters.")+'</p></div>')
    return "\n".join(output)

def asset_version(path, content=None):
    """A changed asset gets a fresh cache key; unchanged bytes keep their URL."""
    data=content.encode("utf-8") if content is not None else (ROOT/path.lstrip("/")).read_bytes()
    return path+"?v="+hashlib.sha256(data).hexdigest()[:12]

def render(p):
    slug=p["slug"];rel=slug+"/" if slug else ""
    content=(SRC/p["source"]).read_text(encoding="utf-8").strip()
    if slug=="chronicle":content+="\n"+chronology_index()
    if slug.startswith("chronicle/"):content='<div class="wrap timeline epoch-era-reader">'+content+'</div>'
    if slug.startswith("dossiers/"):content='<div class="wrap epoch-dossier-reader">'+content+'</div>'
    room=("home" if not slug else "era" if slug.startswith("chronicle/") else "dossier" if slug.startswith("dossiers/") else slug)
    title=escape(p["zh"]+" · "+p["en"]+" | Victoria Epoch")
    legacy_tag='<script defer src="'+asset_version("/epoch/atlas-legacy.js",legacy())+'"></script>' if not slug else ''
    footer='<footer class="wrap foot"><a href="https://light-year.space/">✦ Light-Year</a><span>Victoria Epoch · 1789–1939</span>'+copyright_notice()+'<button class="epoch-light-toggle" type="button" aria-pressed="false"><span class="epoch-light-icon" aria-hidden="true">◌</span><span class="en">Still background</span><span class="zh">静止背景</span></button><a href="/epoch/chronicle/">'+bi("返回纪事","Back to chronicle")+' ↑</a>'+copyright_script()+'</footer>'
    return f'''<!doctype html>
<!-- Generated by scripts/build_epoch.py; edit epoch-src/{p["source"]}. -->
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#080e1d">
<title>{title}</title><meta name="description" content="{title}"><link rel="canonical" href="{HOST+rel}">
<link rel="icon" href="/home/star.svg" type="image/svg+xml"><link rel="stylesheet" href="{asset_version('/epoch/atlas.css')}"><link rel="stylesheet" href="{asset_version('/home/design.css')}">
<script defer src="{asset_version('/epoch/atlas.js')}"></script>{legacy_tag}{navigation_assets()}</head>
<body class="epoch-hierarchy {'epoch-home' if not slug else 'epoch-page'}" data-section="history" data-epoch-room="{room}" data-epoch-desk="{slug.rsplit("/",1)[-1] or "overview"}"><div class="epoch-atmosphere" aria-hidden="true"></div><a class="skip" href="#main">{bi('跳到正文','Skip to content')}</a>
{navigation(p)}
<main id="main">
{crumbs(p)}
{content}
</main>
{footer}
</body></html>
'''
def legacy():
    anchors=json.dumps(MANIFEST["anchors"],ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return f'''// Generated legacy root bookmarks; canonical content is in independent chapters.
(() => {{
  "use strict";
  const anchors={anchors};
  function route(){{
    let id;try{{id=decodeURIComponent(location.hash.slice(1));}}catch(_){{return;}}
    if(!Object.hasOwn(anchors,id))return;
    const base=location.hostname==="epoch.light-year.space"?"/":"/epoch/";
    const target=anchors[id];
    const fragment=/^[ed]\\d+$/.test(id)||["search","region","theme","result","empty","reset"].includes(id)?"#"+encodeURIComponent(id):"";
    location.replace(base+target+"/"+location.search+fragment);
  }}
  route(); window.addEventListener("hashchange",route);
}})();
'''
from secondary_editions import edition, exhibit

def with_folio(source):
    # Insert after shared exhibit CSS, including the existing inline home edition.
    tags=f'<link rel="stylesheet" href="{asset_version("/epoch/folio.css")}"><script defer src="{asset_version("/epoch/folio.js")}"></script>'
    # A compact page-local editorial style for the long Zollverein reading
    # index and its evidence displays. It does not load any new public asset.
    if 'data-epoch-desk="zollverein"' in source:
        css=(SRC/"dossiers-zollverein.css").read_text(encoding="utf-8")
        if "</style" in css.lower():raise ValueError("Unsafe closing style tag in Zollverein editorial source")
        tags+='<style id="epoch-zollverein-reader-style">'+chr(10)+css+chr(10)+'</style>'
    if 'data-epoch-desk="meiji-land-tax"' in source:
        tags+=f'<link rel="preload" as="image" media="(orientation: landscape)" href="{asset_version("/epoch/art/meiji-field-landscape.webp")}"><link rel="preload" as="image" media="(orientation: portrait)" href="{asset_version("/epoch/art/meiji-field-portrait.webp")}"><link rel="stylesheet" href="{asset_version("/epoch/meiji-reading.css")}">'
    if 'data-epoch-desk="postal-union"' in source:
        tags+=f'<link rel="preload" as="image" media="(orientation: landscape)" href="{asset_version("/epoch/art/postal-letters-landscape.webp")}"><link rel="preload" as="image" media="(orientation: portrait)" href="{asset_version("/epoch/art/postal-letters-portrait.webp")}"><link rel="stylesheet" href="{asset_version("/epoch/postal-reading.css")}">'
    if 'data-epoch-desk="labor-and-insurance"' in source:
        tags+=f'<link rel="preload" as="image" media="(orientation: landscape)" href="{asset_version("/epoch/art/labor-dawn-landscape.webp")}"><link rel="preload" as="image" media="(orientation: portrait)" href="{asset_version("/epoch/art/labor-dawn-portrait.webp")}"><link rel="stylesheet" href="{asset_version("/epoch/labor-reading.css")}">'
    if 'data-epoch-desk="haiti-sovereignty"' in source:
        tags+=f'<link rel="preload" as="image" media="(orientation: landscape)" href="{asset_version("/epoch/art/haiti-horizon-landscape.webp")}"><link rel="preload" as="image" media="(orientation: portrait)" href="{asset_version("/epoch/art/haiti-horizon-portrait.webp")}"><link rel="stylesheet" href="{asset_version("/epoch/haiti-reading.css")}">'
    return source.replace("</head>",tags+"</head>",1)

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--check",action="store_true");opt=parser.parse_args()
    output={PUBLIC/p["slug"]/"index.html":with_folio(exhibit(render(p))) for p in PAGES.values()}
    home=render(PAGES[""])
    output[PUBLIC/"index.html"]=with_folio(edition(home,"epoch"))
    output[PUBLIC/"zh/index.html"]=with_folio(edition(home,"epoch",True))
    output[PUBLIC/"atlas-legacy.js"]=legacy()
    changed=[]
    for file,content in output.items():
        if not file.exists() or file.read_text(encoding="utf-8")!=content:
            changed.append(str(file.relative_to(ROOT)))
            if not opt.check:file.parent.mkdir(parents=True,exist_ok=True);file.write_text(content,encoding="utf-8")
    if opt.check and changed:raise SystemExit("Stale output: "+", ".join(changed))
    print(f"{len(PAGES)} independent Victoria Epoch pages and bookmark router; {len(changed)} changed")
if __name__=="__main__":main()
