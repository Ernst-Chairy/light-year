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
JOURNAL = "https://journal.light-year.space"
CATALOG = json.loads((ROOT / "blog/posts.json").read_text(encoding="utf-8"))
POSTS = sorted(CATALOG["posts"], key=lambda p: (p.get("source_date", p["date"]), p["published"]), reverse=True)
PAGES = CATALOG["pages"]
SERIES = {
    "observations": {
        "title": ("社会观察", "Observations"),
        "kicker": ("记录当下 · 时事与社会", "The present · Society and current affairs"),
        "description": ("从具体事件入手，追问制度、经济与日常生活之间的联系。记录有证据的事实，也保留尚未回答的问题；随时回访、更正。", "Starting from specific events, we trace institutions, economics and everyday life. Evidence first; questions remain open to revision."),
        "cover": "/home/art/train.webp",
    },
    "fusheng": {
        "title": ("浮生录——盛世长歌", "Chronicle of Mortal Lives"),
        "kicker": ("1900 年迄今 · 国 / 世 / 人", "1900 onward · State / Society / Lives"),
        "description": ("从庚子年起步，在一日、一席谈、一项制度的变迁中写时代的潮汐与人物的命运。以历史的真实为骨、文学的想象为血肉，不把后来知道的答案写进前人的心里。", "Beginning in 1900, a Chinese historical novel explores the people who seek to shape their era, one day, conversation or institution at a time. History grounds the literary imagination."),
        "cover": "/home/art/epoch.webp",
    },
}
TAGS = sorted({tag for p in POSTS for tag in p["tags"]}, key=str.casefold)
TAG_NAMES = {"Kaoyan": ("学习计划", "Study"), "task": ("任务清单", "Tasks"),
             "journal": ("生活随笔", "Journal"),
             "Study": ("学习方法", "Learning"), "Technology": ("科技", "Technology"),
             "Economics": ("经济", "Economics"), "Culture": ("文化", "Culture"),
             "Languages": ("语言", "Languages"), "History": ("历史", "History"), "Society": ("社会", "Society"),
             "Projects": ("项目", "Projects")}

def esc(value):
    return html.escape(str(value), quote=True)

def i18n(zh, en):
    return f'<span data-en="{esc(en)}">{esc(zh)}</span>'

def tag_url(tag):
    return "/tags/" + quote(tag, safe="") + "/"

def tag_label(tag):
    return i18n(*TAG_NAMES.get(tag, (tag, tag)))

def tag_links(tags):
    return "".join(f'<a class="pill" href="/blog/?topic={quote(tag, safe='')}">{tag_label(tag)}</a>' for tag in tags)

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
    canonical = JOURNAL + ("/" if url == "/blog/" else url)
    nav = [(SITE + "/", "首页", "Home", "home"), (JOURNAL + "/", "博客", "Blog", "blog"),
           ("https://explore.light-year.space/", "探索", "Explore", "explore"), ("https://projects.light-year.space/", "项目", "Projects", "projects"), ("https://learn.light-year.space/", "学习", "Learn", "learn"), (SITE + "/about/", "关于", "About", "about")]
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
<meta property="og:url" content="{esc(canonical)}">
<link rel="canonical" href="{esc(canonical)}">
<link rel="icon" type="image/svg+xml" href="/home/star.svg">
<link rel="alternate" type="application/atom+xml" title="Light-year Space" href="/atom.xml">
<link rel="stylesheet" href="/home/home.css?v=3">
<link rel="stylesheet" href="/blog/blog.css?v=4">
<script src="/blog/blog.js?v=4" defer></script>
</head>
<body class="blog-page">
<a class="skip" href="#main">{i18n('跳到内容','Skip to content')}</a>
<header class="blog-header"><div class="blog-wrap blog-nav">
  <a class="blog-brand" href="{SITE}/"><img src="/home/star.svg" width="38" height="38" alt=""><span>Light-year</span></a>
  <nav aria-label="Navigation">{links}<a href="/atom.xml">RSS</a></nav>
  <button type="button" id="blog-language" aria-label="Switch to English">EN</button>
</div></header>
<main id="main" class="blog-wrap">
{content}
</main>
<footer class="blog-footer"><div class="blog-wrap">
  <span>Light-year Space · Isaac Cheney</span>
  <a href="{SITE}/">{i18n('返回首页','Home')}</a><a href="/atom.xml">RSS</a>
  <a href="https://github.com/Ernst-Chairy/light-year">GitHub</a>
</div></footer>
</body></html>
'''

def chronology_date(p):
    return p["date"] if p.get("series") else p.get("source_date", p["date"])

def editorial_label(p):
    if not p.get("editorial") or p.get("series"):
        return ""
    return f'<span class="pill editorial">{i18n("AI 协助整理","AI-assisted retrospective")}</span>'

def series_url(key):
    if key not in SERIES:
        raise ValueError(f"Unknown series: {key}")
    return f"/blog/{key}/"

def series_entries(key):
    entries = [p for p in POSTS if p.get("series") == key]
    if key == "fusheng":
        entries.sort(key=lambda p: (p.get("chapter", 999999), p["date"]))
    return entries

def series_label(p):
    key = p.get("series")
    if not key:
        return ""
    return f'<a class="pill series-pill" href="{series_url(key)}">{i18n(*SERIES[key]["title"])}</a>'

def series_nav(active=None):
    cards = []
    for key, series in SERIES.items():
        count = sum(p.get("series") == key for p in POSTS)
        selected = ' aria-current="page"' if key == active else ''
        cards.append(f"""<a class="series-card" href="{series_url(key)}"{selected}>
  <span class="series-cover" style="--series-cover:url('{esc(series['cover'])}')" aria-hidden="true"></span>
  <div class="series-discovery">
    <p class="micro">{i18n(*series["kicker"])}</p>
    <h2>{i18n(*series["title"])}</h2>
    <p>{i18n(*series["description"])}</p>
    <span class="read-link">{i18n(f"{count} 篇 · 阅读专题",f"{count} entries · Explore series")} ↗</span>
  </div>
</a>""")
    return f'<section class="series-nav" aria-label="Journal series">{"".join(cards)}</section>'

def card(p, hidden=False):
    date = chronology_date(p)
    context = ""
    if p.get("historical_period"):
        context = f'<span>{i18n("历史时间","Historical period")}: {esc(p["historical_period"])}</span>'
    if p.get("evidence_cutoff"):
        context = f'<span>{i18n("资料截至","Evidence through")}: {esc(p["evidence_cutoff"])}</span>'
    terms = " ".join([p["title"], date, p["published"][:10], p.get("historical_period", ""), p["summary_zh"], p["summary_en"], " ".join(p["tags"]), plain(body(p))])
    return f'''<article class="journal-card" data-search="{esc(terms)}" data-topics="{esc(" ".join(p["tags"]) or "__untagged")}" data-date="{esc(date)}"{" hidden" if hidden else ""}>
  <a class="journal-picture" href="{esc(p['url'])}" tabindex="-1" aria-hidden="true"><img src="{esc(p['cover'])}" alt="" loading="lazy" width="718" height="356"></a>
  <div class="journal-details">
    <div class="micro"><time datetime="{esc(date)}">{esc(date)}</time>{context}{editorial_label(p)}{series_label(p)}{tag_links(p['tags'])}</div>
    <h2><a href="{esc(p['url'])}" lang="{esc(p['lang'])}">{esc(p['title'])}</a></h2>
    <p>{i18n(p['summary_zh'],p['summary_en'])}</p>
    <a class="read-link" href="{esc(p['url'])}">{i18n('阅读全文','Read article')} <span aria-hidden="true">↗</span></a>
  </div>
</article>'''

def listing(entries, zh, en, url, section="blog", subtitle=None, series=None):
    subtitle = subtitle or ("保留往日记录，也为社会观察与历史文学留下长期阅读的空间。", "Original posts and retrospectives sit alongside ongoing social observation and historical literature.")
    selected_topic = next((tag for tag in TAGS if tag_url(tag) == url), "")
    selected_date = next((period for period in sorted({chronology_date(p)[:4] for p in POSTS} | {chronology_date(p)[:7] for p in POSTS}) if "/archives/" + period.replace("-", "/") + "/" == url), "")
    scoped_posts = entries if series else POSTS
    scoped_tags = sorted({tag for p in scoped_posts for tag in p["tags"]}, key=str.casefold)
    periods = sorted({chronology_date(p)[:4] for p in scoped_posts} | {chronology_date(p)[:7] for p in scoped_posts}, reverse=True)
    def option(value, zh, en, selected):
        return f'<option value="{esc(value)}" data-en="{esc(en)}"{" selected" if selected == value else ""}>{esc(zh)}</option>'
    topics = option("", "全部分类", "All topics", selected_topic)
    topics += "".join(option(tag, *TAG_NAMES.get(tag, (tag, tag)), selected_topic) for tag in scoped_tags)
    if any(not p["tags"] for p in scoped_posts):
        topics += option("__untagged", "其他记录", "Other entries", selected_topic)
    dates = option("", "全部日期", "All dates", selected_date)
    dates += "".join(option(period, period, period, selected_date) for period in periods)
    selected_urls = {p["url"] for p in entries}
    back = f'<a class="back-link" href="/blog/">← {i18n("全部日志","All journal entries")}</a>' if series else ''
    route = series_url(series) if series else ""
    pending = f'<p class="series-pending" role="status">{i18n("首篇正在筹备；待查证与编辑完成后再刊出。","The first entry is pending research and editorial review.")}</p>' if series and not entries else ""
    series_intro = f'<p class="eyebrow">{i18n(*SERIES[series]["kicker"])}</p>' if series else ""
    nav = series_nav(series) if not series else ""
    if series and not entries:
        return layout(f"{zh} / {en}", subtitle[1], url,
            f'<section class="series-heading">{back}<p class="eyebrow">LIGHT-YEAR / JOURNAL</p>{series_intro}<h1>{i18n(zh,en)}</h1><p class="lead">{i18n(*subtitle)}</p></section>{pending}{series_nav(series)}')

    content = f"""<section class="journal-intro">
  <div>{back}<p class="eyebrow">LIGHT-YEAR / JOURNAL</p>{series_intro}<h1>{i18n(zh,en)}</h1>
  <p class="lead">{i18n(*subtitle)}</p></div>
  <div class="journal-count"><strong id="journal-total">{len(entries):02d}</strong>{i18n('篇记录','entries')}</div>
</section>
{nav}
<section aria-label="Posts" class="journal-listing">
  <div class="search-panel filter-panel" data-default-topic="{esc(selected_topic)}" data-default-date="{esc(selected_date)}" data-route="{esc(route)}">
    <div class="filter-grid">
      <div class="search-field"><label for="blog-search">{i18n('搜索文章','Search articles')}</label>
      <input id="blog-search" type="search" autocomplete="off" placeholder="标题、日期、正文关键词" data-placeholder-en="Title, date or article text"></div>
      <div><label for="blog-topic">{i18n('文章分类','Topic')}</label><select id="blog-topic">{topics}</select></div>
      <div><label for="blog-date">{i18n('按日期归档','By date')}</label><select id="blog-date">{dates}</select></div>
      <button id="blog-reset" type="button">{i18n('清除筛选','Reset filters')}</button>
    </div>
    <div class="filter-status"><p id="search-status" class="micro" role="status">{i18n(f"共 {len(entries)} 篇文章",f"{len(entries)} articles")}</p><a href="/atom.xml" class="read-link">Atom / RSS ↗</a></div>
    <noscript><p class="micro">{i18n("筛选需要 JavaScript；你仍可直接浏览下方全部文章。","Filters require JavaScript; you can still browse every article below.")}</p><p class="pills"><a class="pill" href="/blog/">{i18n("全部文章","All articles")}</a>{tag_links(TAGS)}{"".join(f'<a class="pill" href="/archives/{period.replace("-","/")}/">{period}</a>' for period in periods)}</p></noscript>
  </div>
  <p id="blog-empty" role="status" hidden>{i18n("没有符合条件的文章，请调整筛选。","No articles match. Try adjusting the filters.")}</p>
  <div class="journal-list">{''.join(card(p, p["url"] not in selected_urls) for p in scoped_posts)}</div>
</section>"""
    # Legacy filtered listings retain the same URL and static fallback; the blog is the canonical collection.
    return layout(f"{zh} / {en}", subtitle[1], url if series else "/blog/", content, section="blog")

def article(p, index=None):
    other = ""
    if index is not None:
        adjacent = []
        collection = series_entries(p["series"]) if p.get("series") else POSTS
        index = collection.index(p)
        if p.get("series") == "fusheng":
            labels = [(-1, ("上一章", "Previous chapter")), (1, ("下一章", "Next chapter"))]
        else:
            labels = [(-1, ("上一篇（更新）", "Newer entry")), (1, ("下一篇（更早）", "Older entry"))]
        for offset, label in labels:
            n = index+offset
            if 0<=n<len(collection):
                q=collection[n]
                adjacent.append(f'<a href="{esc(q["url"])}">{i18n(*label)}<strong lang="{esc(q["lang"])}">{esc(q["title"])}</strong></a>')
        if p.get("series"):
            adjacent.append(f'<a href="{series_url(p["series"])}">{i18n("专题目录","Series index")}<strong>{i18n(*SERIES[p["series"]]["title"])}</strong></a>')
        other = '<nav class="article-adjacent" aria-label="Adjacent articles">'+"".join(adjacent)+"</nav>"
    else:
        others = [q for q in PAGES if q["url"] != p["url"]]
        other = '<nav class="article-adjacent" aria-label="Other archived pages">' + "".join(f'<a href="{esc(q["url"])}">{i18n("历史页面","Archived page")}<strong>{esc(q["title"])}</strong></a>' for q in others) + '</nav>'
    legacy_note = ""
    if p["title"] == "Hello World":
        legacy_note = f'<p class="legacy-note">{i18n("这篇建站示例保留原文；现有网站已迁移至独立静态博客，无需 Hexo。","Archived starter post, preserved as originally published. The active site no longer requires Hexo.")}</p>'
    if p.get("series"):
        dates = f'{i18n("发布日期","Publication date")}: <time itemprop="datePublished" datetime="{esc(p["published"])}">{esc(p["date"])}</time>'
        if p["series"] == "fusheng":
            note = i18n("AI 协助创作与编辑的历史文学专题。史实、分析与文学虚构按正文标注；语言切换仅影响界面。","A historical-literary series developed with AI assistance. Historical facts, interpretation and fictional scenes are labelled in the text; language switching changes the interface only.")
            if p.get("historical_period"):
                dates += f' · {i18n("历史时间","Historical period")}: {esc(p["historical_period"])}'
        else:
            note = i18n("AI 协助研究与编辑的社会观察文章。资料来源及观点区分见正文；不代表新闻原文或私人经历。语言切换仅影响界面。","An AI-assisted research and editorial commentary. Sources and interpretation are distinguished in the text; this is neither original news reporting nor a private account. Language switching changes the interface only.")
            if p.get("evidence_cutoff"):
                dates += f' · {i18n("资料截至","Evidence through")}: <time datetime="{esc(p["evidence_cutoff"])}">{esc(p["evidence_cutoff"])}</time>'
    elif p.get("editorial"):
        dates = f'{i18n("原始记录日期","Source note date")}: <time datetime="{esc(chronology_date(p))}">{esc(chronology_date(p))}</time> · {i18n("整理发布日期","Editorial publication date")}: <time itemprop="datePublished" datetime="{esc(p["published"])}">{esc(p["published"][:10])}</time> {editorial_label(p)}'
        note = i18n("这是一篇 AI 协助整理的公开回顾，依据早期记录编写，并非逐字原文；语言切换仅影响站点界面。","This is an AI-assisted public retrospective based on earlier notes, not a verbatim original. Language switching changes the site interface only.")
    else:
        dates = f'<time itemprop="datePublished" datetime="{esc(p["date"])}">{esc(p["date"])}</time>'
        note = i18n("以下为原文，语言切换仅影响站点界面。","Original article. Language switching changes the interface only.")
    content = f'''<article class="journal-article" itemscope itemtype="https://schema.org/BlogPosting">
  <a class="back-link" href="/blog/">← {i18n("返回博客","Back to blog")}</a>
{f'<a class="back-link series-back" href="{series_url(p["series"])}">← {i18n(*SERIES[p["series"]]["title"])}</a>' if p.get("series") else ""}
  <header class="article-hero" style="--cover:url('{esc(p["cover"])}')">
    <p class="eyebrow">LIGHT-YEAR / JOURNAL</p>
    <h1 itemprop="headline" lang="{esc(p["lang"])}">{esc(p["title"])}</h1>
    <div class="micro">{dates}{series_label(p)}{tag_links(p["tags"])}</div>
  </header>
  <div class="reading">
    <p class="original-note">{note}</p>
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
    for p in sorted(POSTS,key=lambda p:p["published"],reverse=True):
        e=node(r,"entry")
        node(e,"title",p["title"])
        node(e,"link",href=JOURNAL+p["url"])
        node(e,"id",SITE+p["url"])
        node(e,"published",p["published"])
        node(e,"updated",p["updated"])
        source_ns="https://light-year.space/ns/editorial"
        ET.register_namespace("ly", source_ns)
        ET.SubElement(e,f"{{{source_ns}}}summaryZh").text=p["summary_zh"]
        ET.SubElement(e,f"{{{source_ns}}}cover").text=p["cover"]
        if p.get("series"):
            ET.SubElement(e,f"{{{source_ns}}}series").text=p["series"]
            if p.get("historical_period"):
                ET.SubElement(e,f"{{{source_ns}}}historicalPeriod").text=p["historical_period"]
            if p.get("evidence_cutoff"):
                ET.SubElement(e,f"{{{source_ns}}}evidenceCutoff").text=p["evidence_cutoff"]
            node(node(e,"author"),"name","Light-Year Editorial (AI-assisted)")
        elif p.get("editorial"):
            ET.SubElement(e,f"{{{source_ns}}}sourceDate").text=chronology_date(p)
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

def legacy_listing(target):
    # GitHub Pages supports only static files. Preserve the old URL as a small
    # client-side redirect with a canonical and a real accessible fallback link.
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>光年日志 / Light-Year Journal</title>
<link rel="canonical" href="{JOURNAL}/">
<meta http-equiv="refresh" content="0; url={esc(target)}">
</head><body><main><h1>归档与分类已合并到博客</h1>
<p>Archives and categories are now part of Journal.</p>
<a href="{esc(target)}">打开光年日志 / Open Journal</a></main></body></html>
'''

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    opts=parser.parse_args()
    routes = {"/blog/":listing(POSTS,"光年日志","Light-Year Journal","/blog/"),
              "/archives/":legacy_listing("/blog/")}
    for key, series in SERIES.items():
        entries = series_entries(key)
        zh, en = series["title"]
        routes[series_url(key)] = listing(entries, zh, en, series_url(key), subtitle=series["description"], series=key)
    for date in sorted({chronology_date(p)[:4] for p in POSTS} | {chronology_date(p)[:7] for p in POSTS}):
        url="/archives/"+date.replace("-","/")+"/"
        routes[url]=legacy_listing("/blog/?date="+quote(date,safe=""))
    for tag in TAGS:
        zh,en=TAG_NAMES.get(tag,(tag,tag))
        routes[tag_url(tag)]=legacy_listing("/blog/?topic="+quote(tag,safe=""))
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
