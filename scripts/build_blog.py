"""Generate Light-Year's static blog from human-editable metadata and HTML bodies.

No network or third-party dependencies. Run from any directory.
Use --check in CI to verify that the committed pages match the sources.
"""
from __future__ import annotations

import argparse
import html
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.light-year.space"
CATALOG = json.loads((ROOT / "blog/posts.json").read_text(encoding="utf-8"))
POSTS = sorted(CATALOG["posts"], key=lambda p: p["published"], reverse=True)
PAGES = CATALOG["pages"]
TAGS = sorted({tag for p in POSTS for tag in p["tags"]}, key=str.casefold)
TAG_NAMES = {"Kaoyan": ("学习计划", "Study"), "task": ("任务清单", "Tasks"),
             "journal": ("生活随笔", "Journal")}

def esc(value):
    return html.escape(str(value), quote=True)

def i18n(zh, en):
    return f'<span data-en="{esc(en)}">{esc(zh)}</span>'

def tag_url(tag):
    return "/tags/" + quote(tag, safe="") + "/"

def tag_label(tag):
    return i18n(*TAG_NAMES.get(tag, (tag, tag)))

def tag_links(tags):
    return "".join(f'<a class="pill" href="{tag_url(tag)}">{tag_label(tag)}</a>' for tag in tags)

def body(p):
    source = (ROOT / p["source"]).resolve()
    if not source.is_relative_to(ROOT / "blog/content"):
        raise ValueError(f"Invalid content path: {p['source']}")
    return source.read_text(encoding="utf-8").strip()

class TextReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)

def plain(markup):
    reader = TextReader()
    reader.feed(markup)
    return " ".join(" ".join(reader.parts).split())

def layout(title, description, url, content, *, section="blog", article=False):
    nav = [("/", "首页", "Home", "home"), ("/blog/", "博客", "Blog", "blog"),
           ("/archives/", "归档", "Archive", "archives"), ("/#projects", "项目", "Projects", "projects")]
    links = "".join(
        f'<a href="{href}"' + (' aria-current="page"' if active == section else '') +
        f'>{i18n(zh,en)}</a>' for href,zh,en,active in nav
    )
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · Light-year Space</title>
<meta name="description" content="{esc(description)}">
<meta property="og:type" content="{'article' if article else 'website'}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:site_name" content="Light-year Space">
<meta property="og:url" content="{SITE}{esc(url)}">
<link rel="canonical" href="{SITE}{esc(url)}">
<link rel="icon" type="image/svg+xml" href="/home/star.svg">
<link rel="alternate" type="application/atom+xml" title="Light-year Space" href="/atom.xml">
<link rel="stylesheet" href="/home/home.css?v=2">
<link rel="stylesheet" href="/blog/blog.css?v=2">
<script src="/blog/blog.js" defer></script>
</head>
<body class="blog-page">
<a class="skip" href="#main">{i18n('跳到内容','Skip to content')}</a>
<header class="blog-header"><div class="blog-wrap blog-nav">
  <a class="blog-brand" href="/"><img src="/home/star.svg" width="38" height="38" alt=""><span>Light-year</span></a>
  <nav aria-label="Navigation">{links}<a href="/atom.xml">RSS</a></nav>
  <button type="button" id="blog-language" aria-label="Switch to English">EN</button>
</div></header>
<main id="main" class="blog-wrap">
{content}
</main>
<footer class="blog-footer"><div class="blog-wrap">
  <span>Light-year Space · Isaac Cheney</span>
  <a href="/">{i18n('返回首页','Home')}</a><a href="/atom.xml">RSS</a>
  <a href="https://github.com/Ernst-Chairy/light-year">GitHub</a>
</div></footer>
</body></html>
'''

def card(p):
    terms = " ".join([p["title"], p["date"], p["summary_zh"], p["summary_en"], " ".join(p["tags"]), plain(body(p))])
    return f'''<article class="journal-card" data-search="{esc(terms)}">
  <a class="journal-picture" href="{esc(p['url'])}" tabindex="-1" aria-hidden="true"><img src="{esc(p['cover'])}" alt="" loading="lazy" width="718" height="356"></a>
  <div class="journal-details">
    <div class="micro"><time datetime="{esc(p['date'])}">{esc(p['date'])}</time>{tag_links(p['tags'])}</div>
    <h2><a href="{esc(p['url'])}" lang="{esc(p['lang'])}">{esc(p['title'])}</a></h2>
    <p>{i18n(p['summary_zh'],p['summary_en'])}</p>
    <a class="read-link" href="{esc(p['url'])}">{i18n('阅读原文','Read article')} <span aria-hidden="true">↗</span></a>
  </div>
</article>'''

def listing(entries, zh, en, url, section="blog", subtitle=None):
    subtitle = subtitle or ("从过去的计划与日常，走向更远的地方。", "Notes from the journey, preserved as originally written.")
    tag_glyphs = "".join(f'<a href="{tag_url(t)}" class="pill"' + (' aria-current="page"' if tag_url(t)==url else '') + f'>{tag_label(t)}</a>' for t in TAGS)
    periods = sorted({p["date"][:4] for p in POSTS} | {p["date"][:7] for p in POSTS}, reverse=True)
    dates = "".join(f'<a href="/archives/{period.replace("-","/")}/" class="pill">{period}</a>' for period in periods)
    content = f'''<section class="journal-intro">
  <div><p class="eyebrow">LIGHT-YEAR / JOURNAL</p><h1>{i18n(zh,en)}</h1>
  <p class="lead">{i18n(*subtitle)}</p></div>
  <div class="journal-count"><strong>{len(entries):02d}</strong>{i18n('篇记录','entries')}</div>
</section>
<div class="journal-layout">
  <section aria-label="Posts">
    <div class="search-panel">
      <label for="blog-search">{i18n('搜索文章','Search articles')}</label>
      <input id="blog-search" type="search" autocomplete="off" placeholder="标题、日期、正文关键词" data-placeholder-en="Title, date or article text">
      <p id="search-status" class="micro" role="status"></p>
    </div>
    <div class="journal-list">{''.join(card(p) for p in entries)}</div>
  </section>
  <aside class="journal-sidebar">
    <h2>{i18n('分类','Topics')}</h2>
    <div class="pills"><a href="/blog/" class="pill">{i18n('全部','All')}</a>{tag_glyphs}</div>
    <h2>{i18n('按日期归档','By date')}</h2><div class="pills"><a href="/archives/" class="pill">{i18n('全部年份','All dates')}</a>{dates}</div>
    <h2>{i18n('订阅','Subscribe')}</h2><p><a href="/atom.xml">Atom / RSS ↗</a></p>
  </aside>
</div>'''
    return layout(zh + " / " + en, subtitle[1], url, content, section=section)

def article(p, index=None):
    other = ""
    if index is not None:
        adjacent = []
        for offset, label in [(-1, ("上一篇（更新）", "Newer entry")), (1, ("下一篇（更早）", "Older entry"))]:
            n = index+offset
            if 0<=n<len(POSTS):
                q=POSTS[n]
                adjacent.append(f'<a href="{esc(q["url"])}">{i18n(*label)}<strong lang="{esc(q["lang"])}">{esc(q["title"])}</strong></a>')
        other = '<nav class="article-adjacent" aria-label="Adjacent articles">'+"".join(adjacent)+"</nav>"
    else:
        others = [q for q in PAGES if q["url"] != p["url"]]
        other = '<nav class="article-adjacent" aria-label="Other archived pages">' + "".join(f'<a href="{esc(q["url"])}">{i18n("历史页面","Archived page")}<strong>{esc(q["title"])}</strong></a>' for q in others) + '</nav>'
    legacy_note = ""
    if p["title"] == "Hello World":
        legacy_note = f'<p class="legacy-note">{i18n("这篇建站示例保留原文；现有网站已迁移至独立静态博客，无需 Hexo。","Archived starter post, preserved as originally published. The active site no longer requires Hexo.")}</p>'
    content = f'''<article class="journal-article" itemscope itemtype="https://schema.org/BlogPosting">
  <a class="back-link" href="/blog/">← {i18n("返回博客","Back to blog")}</a>
  <header class="article-hero" style="--cover:url('{esc(p["cover"])}')">
    <p class="eyebrow">LIGHT-YEAR / JOURNAL</p>
    <h1 itemprop="headline" lang="{esc(p["lang"])}">{esc(p["title"])}</h1>
    <div class="micro"><time itemprop="datePublished" datetime="{esc(p["date"])}">{esc(p["date"])}</time>{tag_links(p["tags"])}</div>
  </header>
  <div class="reading">
    <p class="original-note">{i18n("以下为原文，语言切换仅影响站点界面。","Original article. Language switching changes the interface only.")}</p>
{legacy_note}
    <div itemprop="articleBody" class="article-body" lang="{esc(p["lang"])}">
{body(p)}
    </div>
    {other}
  </div>
</article>'''
    return layout(p["title"], p["summary_en"], p["url"], content, article=True)

def atom():
    ns="http://www.w3.org/2005/Atom"
    ET.register_namespace("",ns)
    def node(parent, name, text=None, **attrs):
        child=ET.SubElement(parent,f"{{{ns}}}{name}",attrs)
        if text is not None: child.text=text
        return child
    r=ET.Element(f"{{{ns}}}feed")
    node(r,"title","Light-year Space")
    node(r,"subtitle","All in Universe")
    node(r,"link",href=SITE+"/atom.xml",rel="self")
    node(r,"link",href=SITE+"/")
    node(r,"updated",max(p["updated"] for p in POSTS))
    node(r,"id",SITE+"/")
    node(node(r,"author"),"name","Isaac Cheney")
    node(r,"generator","Light-Year static blog")
    for p in POSTS:
        e=node(r,"entry")
        node(e,"title",p["title"])
        node(e,"link",href=SITE+p["url"])
        node(e,"id",SITE+p["url"])
        node(e,"published",p["published"])
        node(e,"updated",p["updated"])
        node(e,"content",body(p),type="html")
        node(e,"summary",p["summary_en"],type="text")
        for tag in p["tags"]:
            node(e,"category",term=tag,scheme=SITE+tag_url(tag))
    ET.indent(r,space="  ")
    return '<?xml version="1.0" encoding="utf-8"?>\n'+ET.tostring(r,encoding="unicode")+"\n"

def output_path(url):
    if not url.startswith("/") or ".." in url.split("/") or "?" in url or "#" in url:
        raise ValueError(f"Invalid route: {url}")
    path=ROOT/url.lstrip("/")
    if url.endswith("/"): path=path/"index.html"
    return path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    opts=parser.parse_args()
    routes = {"/blog/":listing(POSTS,"光年日志","Light-Year Journal","/blog/"),
              "/archives/":listing(POSTS,"文章归档","Archive","/archives/",section="archives")}
    for date in sorted({p["date"][:4] for p in POSTS} | {p["date"][:7] for p in POSTS}):
        url="/archives/"+date.replace("-","/")+"/"
        routes[url]=listing([p for p in POSTS if p["date"].startswith(date)],date+" 归档",date+" Archive",url,section="archives")
    for tag in TAGS:
        zh,en=TAG_NAMES.get(tag,(tag,tag))
        routes[tag_url(tag)]=listing([p for p in POSTS if tag in p["tags"]],zh,en,tag_url(tag),section="archives")
    for i,p in enumerate(POSTS):
        if p["url"] in routes: raise ValueError("Duplicate post route")
        routes[p["url"]]=article(p,i)
    for p in PAGES:
        if p["url"] in routes: raise ValueError("Duplicate page route")
        routes[p["url"]]=article(p)
    routes["/atom.xml"]=atom()
    changed=[]
    for url,contents in routes.items():
        file=output_path(url)
        old=file.read_text(encoding="utf-8") if file.exists() else None
        if old!=contents:
            changed.append(str(file.relative_to(ROOT)))
            if not opts.check:
                file.parent.mkdir(parents=True,exist_ok=True)
                file.write_text(contents,encoding="utf-8")
    if opts.check and changed:
        raise SystemExit("Generated files differ: "+", ".join(changed))
    print(f"{len(routes)} generated files; {len(changed)} changed")

if __name__=="__main__":
    main()
