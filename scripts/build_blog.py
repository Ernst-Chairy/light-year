"""Generate Light-Year's static blog from human-editable metadata and HTML bodies.

No network or third-party dependencies. Run from any directory.
Use --check in CI to verify that the committed pages match the sources.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import html
from hashlib import sha256
from html.parser import HTMLParser
import json
import math
import re
from pathlib import Path
from footer_copyright import copyright_notice, copyright_script
from urllib.parse import quote
from xml.etree import ElementTree as ET
from resequence_fusheng import ordered_numbered

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.light-year.space"
JOURNAL = "https://journal.light-year.space"
CATALOG = json.loads((ROOT / "blog/posts.json").read_text(encoding="utf-8"))
ALL_POSTS = sorted(CATALOG["posts"], key=lambda p: (p.get("source_date", p["date"]), p["published"]), reverse=True)
POSTS = [p for p in ALL_POSTS if not p.get("revision_pending")]
REVISIONS = [p for p in ALL_POSTS if p.get("revision_pending")]
PAGES = CATALOG["pages"]
BLOG_POSTS = [p for p in POSTS if not p.get("series")]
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
        "description": ("从世纪之交的中国写起，循人物的脚步、制度的细部与时代的张力慢慢展开。历史为骨、文学为血肉，不追赶年代，不把后来知道的答案写进前人的心里。", "Beginning in 1900, a Chinese historical novel unfolds through the patient accumulation of lives, institutions and historical moments. History grounds the literary imagination."),
        "cover": "/blog/media/fusheng-series-cover.webp",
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

def tag_links(tags, series=None):
    route = series_url(series) if series else "/blog/"
    return "".join(f'<a class="pill" href="{route}?topic={quote(tag, safe='')}">{tag_label(tag)}</a>' for tag in tags)

def translation(p, locale="en"):
    return p.get("translations", {}).get(locale)

def article_url(p, locale="zh-CN"):
    return p["url"] + locale + "/" if locale != p["lang"] and translation(p, locale) else p["url"]

def article_link(p, locale="zh-CN"):
    href = article_url(p, locale)
    if translation(p):
        return f'href="{esc(href)}" data-zh-href="{esc(p["url"])}" data-en-href="{esc(article_url(p, "en"))}"'
    return f'href="{esc(href)}"'

def title_markup(p):
    trans = translation(p)
    return f'<span data-translation-title data-en="{esc(trans["title"])}">{esc(p["title"])}</span>' if trans else esc(p["title"])

def period_markup(p):
    period = p.get("historical_period", "")
    t = translation(p)
    return i18n(period, t["historical_period"]) if t and t.get("historical_period") else esc(period)

def source_body(p, locale=None):
    source = (ROOT / ((translation(p, locale) or {}).get("source", p["source"]) if locale else p["source"])).resolve()
    if not source.is_relative_to(ROOT / "blog/content"):
        raise ValueError(f"Invalid content path: {p['source']}")
    return source.read_text(encoding="utf-8").strip()

def volume_indexes(posts=None):
    posts = POSTS if posts is None else posts
    return sorted((p for p in posts if p.get("series") == "fusheng" and p.get("volume_index")), key=lambda p:p["volume"])

def fusheng_chapters(volume=None, posts=None):
    posts = POSTS if posts is None else posts
    return sorted((p for p in posts if p.get("series") == "fusheng" and not p.get("volume_index")
                   and (volume is None or p["volume"] == volume)),
                  key=lambda p:(p["volume"],p["chapter"]))

def validate_fusheng(posts):
    """A well-defined numeric reading sequence and exactly one directory per volume."""
    indexes, chapters = {}, set()
    for p in posts:
        if p.get("series") != "fusheng":
            if any(k in p for k in ("volume", "volume_index", "volume_title", "chapter", "prologue", "story_order")):
                raise ValueError(f"Volume metadata outside Fusheng: {p['url']}")
            continue
        volume = p.get("volume")
        if type(volume) is not int or volume < 1:
            raise ValueError(f"Fusheng volume must be a positive integer: {p['url']}")
        if p.get("volume_index"):
            if "chapter" in p or p.get("prologue") or not p.get("volume_title") or volume in indexes:
                raise ValueError(f"Invalid or duplicate volume index: {p['url']}")
            indexes[volume] = p
        else:
            chapter = p.get("chapter")
            if type(chapter) is not int or chapter < 0 or (chapter == 0) != (p.get("prologue") is True) or (volume, chapter) in chapters or not p.get("historical_period"):
                raise ValueError(f"Invalid or duplicate chapter: {p['url']}")
            chapters.add((volume,chapter))
    if any(p.get("story_order") for p in posts):
        for p,n in ordered_numbered(posts):
            if p["chapter"] != n:
                raise ValueError(f"Historical chapter sequence stale; run resequence_fusheng.py: {p['url']}")
    if any(volume not in indexes for volume, _ in chapters):
        raise ValueError("Each Fusheng chapter requires a volume index")

def volume_index_for(p):
    return next(q for q in volume_indexes() if q["volume"] == p["volume"])

def timestamp(value):
    return datetime.fromisoformat(value.replace("Z","+00:00"))

def effective_updated(p, posts=None):
    """Directory revision changes with the newest actual date of any included chapter."""
    times = [p["updated"], p["published"]]
    if p.get("volume_index"):
        for chapter in fusheng_chapters(p["volume"], posts):
            times.extend((chapter["updated"],chapter["published"]))
    return max(times,key=timestamp)

def volume_directory(p, locale="zh-CN"):
    chapters = fusheng_chapters(p["volume"])
    heading = i18n("本卷目录","Chapters in this volume")
    rows = []
    for c in chapters:
        rows.append(f"""<li class="volume-chapter" value="{c['chapter']}">
  <div class="volume-entry-meta"><span class="volume-chapter-n">{(i18n("楔子","Prologue") if c.get("prologue") else i18n(f"第 {c['chapter']} 章",f"Chapter {c['chapter']}"))}</span><span>{i18n("历史时间","Historical period")}: {period_markup(c)}</span></div>
  <a class="volume-chapter-link" {article_link(c, locale)}>{title_markup(c)}</a>
  <p>{i18n(c["summary_zh"], c["summary_en"])}</p>
</li>""")
    listing = f'<ol class="volume-chapters">{"".join(rows)}</ol>' if rows else f'<p>{i18n("本卷的首章尚未刊出。","The first chapter has not yet appeared.")}</p>'
    count = sum(not c.get("prologue") for c in chapters)
    prefix = ("楔子及 ", "Prologue and ") if any(c.get("prologue") for c in chapters) else ("", "")
    return f'<section class="volume-directory" aria-labelledby="volume-chapters-heading"><h2 id="volume-chapters-heading">{heading}</h2><p class="volume-directory-count">{i18n(f"已刊 {prefix[0]}{count} 章，按故事顺序排列。",f"{prefix[1]}{count} published chapters, in narrative order.")}</p>{listing}</section>'

def body(p, locale="zh-CN"):
    markup = source_body(p, locale)
    return markup + "\n" + volume_directory(p, locale) if p.get("volume_index") else markup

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

def layout(title, description, url, content, *, section="blog", article=False, locale="zh-CN", alternate=None, reading_room=False):
    canonical = JOURNAL + ("/" if url == "/blog/" else url)
    locale_attrs = f' data-article-locale="{locale}" data-alt-url="{esc(alternate)}"' if alternate else ""
    localized_links = (f'<link rel="alternate" hreflang="{locale}" href="{esc(canonical)}">\n<link rel="alternate" hreflang="{"en" if locale == "zh-CN" else "zh-CN"}" href="{JOURNAL}{esc(alternate)}">\n' if alternate else "")
    nav = [(SITE + "/", "主站", "Home", "home"), ("/blog/", "博客", "Blog", "blog"),
           ("/blog/observations/", "社会观察", "Observations", "observations"), ("/blog/fusheng/", "浮生录", "Fusheng", "fusheng")]
    links = "".join(
        f'<a href="{href}"' + ((' aria-current="location"' if article else ' aria-current="page"') if active == section else '') +
        f'>{i18n(zh,en)}</a>' for href,zh,en,active in nav
    )
    series_styles = '\n<link rel="stylesheet" href="/blog/fusheng-series.css?v=2">' if section == "fusheng" and not article else ""
    nav_assets = '\n'.join(f'<link rel="stylesheet" href="/{file}?v={sha256((ROOT/file).read_bytes()).hexdigest()[:12]}">' for file in ('home/poetic-navigation.css','blog/navigation-art.css'))
    nav_script = f'<script defer src="/home/poetic-navigation.js?v={sha256((ROOT/"home/poetic-navigation.js").read_bytes()).hexdigest()[:12]}"></script>'
    page = f'''<!doctype html>
<html lang="{locale}">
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
{localized_links}<link rel="icon" type="image/svg+xml" href="/home/star.svg">
<link rel="alternate" type="application/atom+xml" title="Light-year Space" href="/atom.xml">
<link rel="stylesheet" href="/home/home.css?v=3">
<link rel="stylesheet" href="/blog/blog.css?v=7">{chr(10) + '<link rel="stylesheet" href="/blog/blog-listing.css?v=3">' if not article else ""}{chr(10) + '<link rel="stylesheet" href="/blog/fusheng.css?v=2">' if section=="fusheng" else ""}{series_styles}
{nav_assets}
{nav_script}
{'<link rel="stylesheet" id="journal-reader-style" href="/blog/journal-reader.css?v=1">' + chr(10) if reading_room else ""}{'<link rel="stylesheet" id="observations-room-style" href="/blog/observations-room.css?v=1">' + chr(10) if section == "observations" else ""}<script src="/blog/blog.js?v=7" defer></script>
</head>
<body class="blog-page{' journal-reader' if reading_room else ' observation-room' if section=='observations' else ''}"{locale_attrs}>
<a class="skip" href="#main">{i18n('跳到内容','Skip to content')}</a>
<header class="blog-header" data-poetic-navigation="journal"><div class="blog-wrap blog-nav">
  <a class="blog-brand" href="{SITE}/"><img src="/home/star.svg" width="38" height="38" alt=""><span>Light-year</span></a>
  <nav aria-label="Navigation">{links}</nav>
  <button type="button" id="blog-language" aria-label="{'切换为中文' if locale=='en' else 'Switch to English'}">{"中" if locale=="en" else "EN"}</button>
</div></header>
<main id="main" class="blog-wrap">
{content}
</main>
<footer class="blog-footer"><div class="blog-wrap">
  {copyright_notice()}
  <a href="{SITE}/">{i18n('返回首页','Home')}</a><a href="/atom.xml">RSS</a>
  <a href="https://github.com/Ernst-Chairy/light-year">GitHub</a>
</div>{copyright_script()}</footer>
</body></html>
'''
    page = journal_mast(page)
    if section == 'observations':
        return observations_shell(page, listing=not article)
    if section == 'fusheng':
        return fusheng_shell(page, listing=not article)
    return page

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
        entries.sort(key=lambda p: (p["volume"], -1 if p.get("volume_index") else p["chapter"]))
    return entries

def volume_label(p):
    if p.get("series") != "fusheng":
        return ""
    index = volume_index_for(p)
    if p.get("volume_index"):
        return f'<span class="pill volume-pill">{i18n(f"卷 {p["volume"]} · 目录",f"Volume {p["volume"]} · Contents")}</span>'
    return f'<a class="pill volume-pill" {article_link(index)}>{i18n(f"卷 {p["volume"]} · {index["volume_title"]}",f"Volume {p["volume"]} · {index.get('volume_title_en','')}".rstrip(" ·"))}</a>'

def volume_shelf():
    indexes = volume_indexes()
    if not indexes: return ""
    cards = []
    for index in indexes:
        entries = fusheng_chapters(index["volume"])
        n = sum(not p.get("prologue") for p in entries)
        prefix = ("楔子及 ", "Prologue and ") if any(p.get("prologue") for p in entries) else ("", "")
        cards.append(f"""<a class="volume-shelf-card" {article_link(index)}>
  <span class="eyebrow">{i18n(f"卷 {index['volume']} · 目录", f"VOLUME {index['volume']} · CONTENTS")}</span>
  <strong>{i18n(index["volume_title"],index.get("volume_title_en",index["volume_title"]))}</strong>
  <span class="volume-shelf-count">{i18n(f"已刊 {prefix[0]}{n} 章",f"{prefix[1]}{n} published chapters")} · {i18n("阅读目录","Open contents")} ↗</span>
</a>""")
    return f'<section class="volume-shelf" aria-labelledby="volume-shelf-heading"><h2 id="volume-shelf-heading">{i18n("按卷阅读","Read by volume")}</h2><div class="volume-shelf-grid">{"".join(cards)}</div></section>'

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
        context = f'<span>{i18n("历史时间","Historical period")}: {period_markup(p)}</span>'
    if p.get("evidence_cutoff"):
        context = f'<span>{i18n("资料截至","Evidence through")}: {esc(p["evidence_cutoff"])}</span>'
    terms = " ".join([p["title"], date, p["published"][:10], p.get("historical_period", ""), p.get("volume_title",""), p["summary_zh"], p["summary_en"], " ".join(p["tags"]), plain(body(p))])
    if translation(p): terms += " " + translation(p)["title"] + " " + plain(body(p, "en"))
    return f'''<article class="journal-card" data-search="{esc(terms)}" data-topics="{esc(" ".join(p["tags"]) or "__untagged")}" data-date="{esc(date)}"{" hidden" if hidden else ""}>
  <a class="journal-picture" {article_link(p)} tabindex="-1" aria-hidden="true"><img src="{esc(p['cover'])}" alt="" loading="lazy" width="718" height="356"></a>
  <div class="journal-details">
    <div class="micro"><time datetime="{esc(date)}">{esc(date)}</time>{context}{editorial_label(p)}{series_label(p)}{volume_label(p)}{tag_links(p['tags'],p.get("series"))}</div>
    <h2><a {article_link(p)}>{title_markup(p)}</a></h2>
    <p>{i18n(p['summary_zh'],p['summary_en'])}</p>
    <a class="read-link" {article_link(p)}>{i18n("阅读目录","Open contents") if p.get("volume_index") else i18n("阅读全文","Read article")} <span aria-hidden="true">↗</span></a>
  </div>
</article>'''

# One front page, not three separate article collections. An article appears
# once, within the first applicable editorial desk. Future unfamiliar tags
# fall back to the open-ended notes desk, never to an invented empty section.
MAGAZINE_DESKS = (
    ("work", "项目与技术", "Projects & technology", {"Projects", "Technology", "History"}),
    ("study", "学习", "Learning", {"Study", "Kaoyan", "Languages", "Economics", "task"}),
    ("notes", "生活与文化", "Life & culture", set()),
)

def magazine_desk(p):
    return next(key for key, _, _, tags in MAGAZINE_DESKS if not tags or tags.intersection(p["tags"]))

def magazine_cards(entries):
    if not entries:
        return ""
    ranks = {p["url"]: i for i, p in enumerate(entries)}
    def ranked(p, desk, position):
        return card(p).replace('<article class="journal-card"', f'<article class="journal-card" data-rank="{ranks[p["url"]]}" data-desk="{desk}" data-desk-position="{position}"', 1)
    parts = [ranked(entries[0], "lead", 0)]
    for key, zh, en, _ in MAGAZINE_DESKS:
        group = [p for p in entries[1:] if magazine_desk(p) == key]
        if group:
            parts.append(f'<h2 class="journal-desk" data-desk="{key}">{i18n(zh,en)}</h2>')
            parts.extend(ranked(p, key, index) for index, p in enumerate(group))
    return "".join(parts)

def journal_mast(page):
    """Idempotent Journal mast: all published readers retain existing routes."""
    if 'id="journal-navigation"' in page:
        return page
    page = page.replace('<nav aria-label="Navigation">', '<nav id="journal-navigation" aria-label="Navigation">', 1)
    page = page.replace('<button type="button" id="blog-language"', '<div class="journal-tools"><button type="button" id="blog-language"', 1)
    return page.replace('</button>\n</div></header>', '</button><button type="button" id="journal-menu" aria-controls="journal-navigation" aria-expanded="false" aria-label="Navigation menu / 导航菜单"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button></div>\n</div></header>', 1)

def observations_shell(page, *, listing=False):
    """Keep the independent research journal's existing layout and shared mast."""
    page = journal_mast(page.replace("/blog/blog.js?v=7", "/blog/blog.js?v=10").replace("/blog/observations-room.css?v=1", "/blog/observations-room.css?v=2"))
    # This rain-night lives only in Observations, without altering any article source.
    for asset in ("observations-room.css", "observations-night.js"):
        digest = sha256((ROOT / "blog" / asset).read_bytes()).hexdigest()[:12]
        if asset.endswith(".css"):
            page = page.replace("/blog/observations-room.css?v=2", f"/blog/{asset}?v={digest}")
        else:
            page = page.replace("</head>", f'<script defer src="/blog/{asset}?v={digest}"></script></head>', 1)
    atmosphere = '<div class="observation-sky" aria-hidden="true"><div class="observation-night-art"></div><canvas class="observation-rain"></canvas><div class="observation-reading-veil"></div></div>'
    page = page.replace('<main id="main" class="blog-wrap">', atmosphere + '<main id="main" class="blog-wrap">', 1)
    motion = '<button type="button" id="observation-motion" aria-pressed="false" aria-label="Pause atmosphere / 暂停背景动画"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5v14M15 5v14"/></svg></button>'
    page = page.replace('<div class="journal-tools">', '<div class="journal-tools">' + motion, 1)
    if listing:
        page = re.sub(r'<div class="journal-count">.*?</div>', '', page, count=1)
        page = page.replace('<div class="filter-grid">', '<details class="observation-filters" open><summary>' + i18n("搜索与筛选", "Search and filters") + '</summary><div class="filter-grid">', 1)
        page = page.replace('<div class="filter-status">', '</details><div class="filter-status">', 1)
        years = sorted({p["date"][:4] for p in POSTS if p.get("series") == "observations"}, reverse=True)
        register = ' · '.join(years)
        page = page.replace('<div class="journal-list">', '<div class="observation-issue"><h2>' + i18n("刊录", "Issue register") + '</h2><span>' + esc(register) + '</span></div><div class="journal-list">', 1)
    page = page.replace(f'<a href="{SITE}/">{i18n("返回首页","Home")}</a><a href="/atom.xml">RSS</a>', '<a href="/atom.xml">RSS</a>', 1)
    return page.replace('  <a href="https://github.com/Ernst-Chairy/light-year">GitHub</a>\n', '', 1)

def fusheng_shell(page, *, listing=False):
    """Share the mast, not the atmosphere or the order of the historical folio."""
    page = journal_mast(page.replace('<body class="blog-page"', '<body class="blog-page fusheng-room"', 1)
        .replace("/blog/blog.js?v=7", "/blog/blog.js?v=11")
        .replace("/blog/fusheng.css?v=2", "/blog/fusheng.css?v=3")
        .replace("/blog/fusheng-series.css?v=2", "/blog/fusheng-series.css?v=3"))
    def local_asset(asset):
        return f"/blog/{asset}?v={sha256((ROOT/'blog'/asset).read_bytes()).hexdigest()[:12]}"
    scenery = (
        '<div class="folio-atmosphere" aria-hidden="true"><picture>'
        f'<source media="(orientation: landscape)" srcset="{local_asset("media/fusheng-long-night-landscape.webp")}">'
        f'<img class="folio-night-art" src="{local_asset("media/fusheng-long-night-portrait.webp")}" alt="" decoding="async">'
        '</picture><canvas class="folio-moving-light"></canvas><div class="folio-reading-veil"></div></div>'
    )
    page = page.replace('</head>', f'<link rel="stylesheet" id="folio-atmosphere-style" href="{local_asset("fusheng-atmosphere.css")}">'
        f'<script defer src="{local_asset("fusheng-atmosphere.js")}"></script></head>', 1)
    page = page.replace('<main id="main" class="blog-wrap">', scenery+'<main id="main" class="blog-wrap">', 1)
    motion = '<button type="button" id="folio-motion" aria-pressed="false" aria-label="Pause atmosphere / 暂停背景动画"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5v14M15 5v14"/></svg></button>'
    page = page.replace('<div class="journal-tools">', '<div class="journal-tools">'+motion, 1)
    if listing:
        page = re.sub(r'<div class="journal-count">.*?</div>', '', page, count=1)
        # Both identical title strings remain intact, with independent locale
        # spans so the shared language switch cannot erase the calligraphy.
        title = i18n("浮生录——盛世长歌", "Chronicle of Mortal Lives")
        poetic = '<span class="folio-ink-title" data-en="Chronicle">浮生录</span><span data-en=" of Mortal Lives">——盛世长歌</span>'
        page = page.replace(f'<h1>{title}</h1>', f'<h1>{poetic}</h1>', 1)
    page = page.replace(f'<a href="{SITE}/">{i18n("返回首页","Home")}</a><a href="/atom.xml">RSS</a>', '<a href="/atom.xml">RSS</a>', 1)
    return page.replace('  <a href="https://github.com/Ernst-Chairy/light-year">GitHub</a>\n', '', 1)

def listing(entries, zh, en, url, section="blog", subtitle=None, series=None):
    subtitle = subtitle or ("个人文章、阅读与学习记录，以及项目的回顾。", "Personal articles, reading and learning notes, and project retrospectives.")
    selected_topic = next((tag for tag in TAGS if tag_url(tag) == url), "")
    selected_date = next((period for period in sorted({chronology_date(p)[:4] for p in POSTS} | {chronology_date(p)[:7] for p in POSTS}) if "/archives/" + period.replace("-", "/") + "/" == url), "")
    scoped_posts = entries if series else BLOG_POSTS
    scoped_tags = sorted({tag for p in scoped_posts for tag in p["tags"]}, key=str.casefold)
    def option(value, zh, en, selected):
        return f'<option value="{esc(value)}" data-en="{esc(en)}"{" selected" if selected == value else ""}>{esc(zh)}</option>'
    topics = option("", "所有标签", "All tags", selected_topic)
    topics += "".join(option(tag, *TAG_NAMES.get(tag, (tag, tag)), selected_topic) for tag in scoped_tags)
    if any(not p["tags"] for p in scoped_posts):
        topics += option("__untagged", "其他记录", "Other entries", selected_topic)
    default_order = "oldest" if series == "fusheng" else "latest"
    if series == "fusheng":
        sorts = option("oldest", "卷章正序", "Narrative order", default_order)
        sorts += option("latest", "卷章倒序", "Reverse narrative order", default_order)
    else:
        sorts = option("latest", "最新 → 最早", "Latest → Oldest", default_order)
        sorts += option("oldest", "最早 → 最新", "Oldest → Latest", default_order)
    selected_urls = {p["url"] for p in entries}
    back = ""
    route = series_url(series) if series else ""
    pending = f'<p class="series-pending" role="status">{i18n("首篇正在筹备；待查证与编辑完成后再刊出。","The first entry is pending research and editorial review.")}</p>' if series and not entries else ""
    series_intro = f'<p class="eyebrow">{i18n(*SERIES[series]["kicker"])}</p>' if series else ""
    if series and not entries:
        return layout(f"{zh} / {en}", subtitle[1], url,
            f'<section class="series-heading">{back}<p class="eyebrow">LIGHT-YEAR / JOURNAL</p>{series_intro}<h1>{i18n(zh,en)}</h1><p class="lead">{i18n(*subtitle)}</p></section>{pending}{series_nav(series)}', section=series)

    shelf = volume_shelf() if series == "fusheng" else ""
    illustrated = series == "fusheng"
    series_cover = (f'<figure class="chronicle-cover"><img src="{esc(SERIES[series]["cover"])}" width="700" height="933" alt="浮生录——盛世长歌 · Chronicle of Mortal Lives, illustrated series cover" fetchpriority="high"><figcaption>{i18n("全书封面 · 原创 AI 插画","Series cover · Original AI artwork")}</figcaption></figure>' if illustrated else "")
    magazine = not series and url == "/blog/"
    cards = magazine_cards(scoped_posts) if magazine else ''.join(card(p, p["url"] not in selected_urls) for p in scoped_posts)
    content = f"""<section class="journal-intro{' chronicle-frontispiece' if illustrated else ''}">
  <div>{back}<p class="eyebrow">LIGHT-YEAR / JOURNAL</p>{series_intro}<h1>{i18n(zh,en)}</h1>
  <p class="lead">{i18n(*subtitle)}</p></div>
  {series_cover}<div class="journal-count"><strong id="journal-total">{len(entries):02d}</strong>{i18n('篇记录','entries')}</div>
</section>
{shelf}
<section aria-label="Posts" class="journal-listing" data-collection="{esc(series or 'blog')}">
  <div class="search-panel filter-panel" data-default-topic="{esc(selected_topic)}" data-default-date="{esc(selected_date)}" data-default-order="{default_order}" data-route="{esc(route)}">
    <div class="filter-grid">
      <div class="search-field"><label for="blog-search">{i18n('搜索文章','Search articles')}</label>
        <div class="search-combined"><input id="blog-search" type="search" autocomplete="off" placeholder="标题、正文、日期…" data-placeholder-en="Title, text, date…">
          <label class="visually-hidden" for="blog-topic">{i18n('筛选标签','Filter by tag')}</label><select id="blog-topic">{topics}</select>
        </div>
      </div>
      <div class="sort-field"><label for="blog-sort">{i18n('阅读顺序','Reading order')}</label><select id="blog-sort">{sorts}</select></div>
    </div>
    <div class="filter-status"><p id="search-status" class="micro" role="status">{i18n(f"共 {len(entries)} 篇文章",f"{len(entries)} articles")}</p><button id="blog-reset" type="button">{i18n('重置','Reset')}</button></div>
    <noscript><p class="micro">{i18n("搜索与排序需要 JavaScript；你仍可直接阅读下方文章。","Search and sorting require JavaScript; every article remains available below.")}</p></noscript>
  </div>
  <p id="blog-empty" role="status" hidden>{i18n("没有符合条件的文章，请调整筛选。","No articles match. Try adjusting the filters.")}</p>
  <div class="journal-list"{' data-magazine="front"' if magazine else ''}>{cards}</div>
</section>"""
    # Legacy filtered listings retain the same URL and static fallback; the blog is the canonical collection.
    result = layout(f"{zh} / {en}", subtitle[1], url if series else "/blog/", content, section=series or "blog")
    if magazine:
        result = journal_mast(result.replace("/blog/blog.js?v=7", "/blog/blog.js?v=8"))
        result = result.replace(i18n("博客","Blog"),i18n("博客","Journal"),1)
        result = result.replace('<body class="blog-page">','<body class="blog-page journal-front">',1)
        result = result.replace('</head>','<script defer src="/blog/journal-front.js?v=1"></script></head>',1)
        result = result.replace('<main id="main" class="blog-wrap">', '<div class="journal-sky" aria-hidden="true"><div class="journal-night-art"></div><div class="journal-haze"></div><canvas class="journal-stars"></canvas></div><main id="main" class="blog-wrap">',1)
        result = result.replace('<p class="eyebrow">LIGHT-YEAR / JOURNAL</p>', '',1)
        result = result.replace('<div class="search-panel filter-panel"', f'<details class="journal-search"><summary><svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="10" cy="10" r="6"/><path d="m15 15 5 5"/></svg>{i18n("查找文章","Find an article")}<span class="search-caret" aria-hidden="true">＋</span></summary><div class="search-panel filter-panel"',1)
        result = result.replace('<p id="blog-empty"', '</details><p id="blog-empty"',1)
        result = result.replace(f'<a href="{SITE}/">{i18n("返回首页","Home")}</a><a href="/atom.xml">RSS</a>', '<a href="/atom.xml">RSS</a>',1)
        result = result.replace('  <a href="https://github.com/Ernst-Chairy/light-year">GitHub</a>\n','',1)
        result = result.replace('</footer>', '</footer><button id="journal-motion" class="journal-motion" type="button" aria-pressed="false" hidden>'+i18n("暂停星光","Pause sky")+'</button>',1)
    return result

def article(p, index=None, locale=None):
    locale = locale or p["lang"]
    trans = translation(p, locale)
    translated = bool(translation(p))
    page_title = trans["title"] if trans else p["title"]
    page_url = article_url(p, locale)
    alternate = article_url(p, "en" if locale=="zh-CN" else "zh-CN") if translated else None
    other = ""
    if p.get("revision_pending"):
        directory=volume_index_for(p)
        other = f'<nav class="article-adjacent" aria-label="Current edition"><a href="{esc(directory["url"])}">{i18n("阅读新版目录","Read the current editions")}<strong>{esc(directory["volume_title"])}</strong></a><a href="{series_url("fusheng")}">{i18n("专题目录","Series index")}</a></nav>'
    elif index is not None:
        adjacent = []
        collection = fusheng_chapters() if p.get("series") == "fusheng" else (series_entries(p["series"]) if p.get("series") else BLOG_POSTS)
        index = collection.index(p) if not p.get("volume_index") else None
        if p.get("series") == "fusheng":
            labels = [(-1, ("上一章", "Previous chapter")), (1, ("下一章", "Next chapter"))]
        else:
            labels = [(-1, ("上一篇（更新）", "Newer entry")), (1, ("下一篇（更早）", "Older entry"))]
        for offset, label in labels if index is not None else []:
            n = index+offset
            if 0<=n<len(collection):
                q=collection[n]
                adjacent.append(f'<a {article_link(q, locale)}>{i18n(*label)}<strong>{title_markup(q)}</strong></a>')
        if p.get("series") == "fusheng" and not p.get("volume_index"):
            directory = volume_index_for(p)
            adjacent.append(f'<a class="article-volume-index" {article_link(directory, locale)}>{i18n("本卷目录","Volume contents")}<strong>{i18n(directory["volume_title"],directory.get("volume_title_en",directory["volume_title"]))}</strong></a>')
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
            if p.get("volume_index"):
                update = effective_updated(p)
                dates += f' · {i18n("目录更新","Contents updated")}: <time itemprop="dateModified" datetime="{esc(update)}">{esc(update[:16].replace("T"," "))}</time>'
                note = i18n("本篇是卷目录，不是故事章节。目录随本卷实际刊发的章节自动更新，语言切换仅影响界面与双语摘要。","A volume directory, not a narrative chapter. It updates from the chapters actually published; language switching changes the interface and bilingual summaries.")
            else:
                note = i18n("AI 协助创作与编辑的历史文学专题。史实、分析与文学虚构按正文标注；语言切换仅影响界面。","A historical-literary series developed with AI assistance. Historical facts, interpretation and fictional scenes are labelled in the text; language switching changes the interface only.")
            if p.get("historical_period"):
                dates += f' · {i18n("历史时间","Historical period")}: {period_markup(p)}'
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
    if p.get("revision_pending"):
        note = i18n("旧版试写稿 · 不属于当前正文或阅读顺序。此前文字完整保留，待叙事抵达相应时间后再编辑。请从新版目录阅读。","Earlier working draft, not in the current narrative or reading order. The original text remains here until re-edited at the appropriate historical point; use the current volume contents.")
    if translated and not p.get("revision_pending"):
        if p.get("volume_index"):
            note = i18n("本篇是卷目录，不是故事章节。目录随本卷刊发自动更新，中英正文可独立阅读。","A volume directory, not a narrative chapter. It updates when chapters are published; either language can be read in full.")
        elif p.get("series")=="fusheng":
            note = i18n("AI 协助创作的历史文学，中英正文独立润色，人物与史实一致；史实与虚构按正文标注。","AI-assisted historical fiction, with separately crafted Chinese and English editions. Historical material and invented scenes are distinguished in the text.")
        elif p.get("series")=="observations":
            note = i18n("AI 协助研究与编辑的社会观察，中英正文独立润色，资料与观点见正文。","AI-assisted editorial analysis, available in separately edited Chinese and English editions; evidence and interpretation are distinguished in the text.")
        else:
            note = i18n("AI 协助整理的公开回顾；非逐字原文，中英正文均经编辑。","An AI-assisted public retrospective, not a verbatim original. Both Chinese and English editions are separately edited.")
    markup = body(p, locale)
    words = plain(markup)
    chinese = len(re.findall(r"[\u3400-\u9fff]", words))
    english_words = len(re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*", words))
    minutes = max(1, math.ceil(chinese/420 + english_words/220))
    theme = p.get("series") or ("essay" if p.get("editorial") else "original")
    heading = esc(page_title)
    if theme=="fusheng":
        prefix, separator, main_title = page_title.partition(" | " if locale=="en" else "｜")
        if separator:
            if p.get("revision_pending"): prefix="旧版试写稿 · "+prefix
            heading = f'<span class="literary-prefix">{esc(prefix)}<span class="visually-hidden">｜</span></span><span class="literary-main-title">{esc(main_title)}</span>'
    if (theme=="observations" and locale=="zh-CN" and p["url"]=="/2026/12/29/the-city-and-fifteen-minutes/"
            and page_title=="城市的平均值，等车人的十五分钟"):
        first, comma, second = page_title.partition("，")
        heading = f'<span class="headline-phrase">{esc(first+comma)}</span><span class="headline-phrase">{esc(second)}</span>'
    art_caption = i18n(p["cover_caption_zh"], p["cover_caption_en"]) if p.get("cover_caption_zh") and p.get("cover_caption_en") else ""
    content = f'''<article class="journal-article" data-article-theme="{esc(theme)}" itemscope itemtype="https://schema.org/BlogPosting">
{f'<a class="back-link" href="/blog/">← {i18n("返回博客","Back to blog")}</a>' if not p.get("series") else ""}
{f'<a class="back-link series-back" href="{series_url(p["series"])}">← {i18n(*SERIES[p["series"]]["title"])}</a>' if p.get("series") else ""}
{f'<a class="back-link series-back volume-back" {article_link(volume_index_for(p), locale)}>← {i18n("本卷目录","Volume contents")}</a>' if p.get("series") == "fusheng" and not p.get("volume_index") else ""}
  <header class="article-hero">
    <div class="article-hero-copy">
      <p class="eyebrow">LIGHT-YEAR / JOURNAL {f" / {esc(SERIES[p['series']]['title'][1].upper())}" if p.get("series") else ""}</p>
      <h1 itemprop="headline" lang="{esc(locale)}">{heading}</h1>
      <p class="article-deck">{i18n(p["summary_zh"],p["summary_en"])}</p>
      {f'<a class="read-link locale-edition-link" href="{esc(alternate)}">{"阅读中文版" if locale=="en" else "Read the English edition"} ↗</a>' if alternate else ""}
      <div class="micro">{dates}{series_label(p)}{volume_label(p)}{tag_links(p["tags"],p.get("series"))}</div>
      <p class="article-estimate">{i18n(f"约 {minutes} 分钟阅读", f"About {minutes} min read")}</p>
    </div>
    <figure class="article-cover"><img src="{esc(p["cover"])}" alt="" width="1400" height="788" fetchpriority="high">{f"<figcaption>{art_caption}</figcaption>" if art_caption else ""}</figure>
  </header>
  <div class="reading-layout">
    <aside class="reading-sidebar" hidden>
      <section class="reading-tools" aria-label="Reading controls">
        <div class="reading-tools-head"><p class="eyebrow">{i18n("阅读进度","Reading progress")}</p><output id="reading-percent">0%</output></div>
        <progress id="article-progress" max="100" value="0" aria-label="Reading progress"></progress>
        <div class="reading-tools-head"><span>{i18n("字号","Text size")}</span>
          <div class="reading-size" role="group" aria-label="Text size"><button type="button" data-reading-size="small" aria-label="Small text">A−</button><button type="button" data-reading-size="medium" aria-label="Normal text">A</button><button type="button" data-reading-size="large" aria-label="Large text">A+</button></div>
        </div>
        <details class="reading-outline" open hidden><summary>{i18n("本篇目录","Contents")}</summary><ol id="article-outline"></ol></details>
        <button type="button" id="reading-top" class="read-link">{i18n("返回篇首 ↑","Back to top ↑")}</button>
      </section>
    </aside>
    <div class="reading">
      <p class="original-note">{note}</p>
{legacy_note}
      <div itemprop="articleBody" class="article-body" lang="{esc(locale)}">
{markup}
      </div>
      {other}
    </div>
  </div>
</article>'''
    page = layout(page_title, p["summary_en" if locale == "en" else "summary_zh"], page_url, content, section=p.get("series") or "blog", article=True, locale=locale if translated else "zh-CN", alternate=alternate, reading_room=index is not None and not p.get("series"))
    if index is not None and not p.get("series"):
        page = journal_mast(page.replace("/blog/blog.js?v=7", "/blog/blog.js?v=9").replace("/blog/journal-reader.css?v=1", "/blog/journal-reader.css?v=2"))
        page = page.replace('<article class="journal-article"', f'<article class="journal-article" data-reading-minutes="{minutes}"', 1)
        # The source-language article still has reversible interface labels.
        blog_href = "/blog/" if locale == "en" else "/blog/zh/"
        return_link = f'href="{blog_href}" data-en-href="/blog/" data-zh-href="/blog/zh/"'
        page = page.replace('<a class="back-link" href="/blog/">', f'<a class="back-link" {return_link}>', 1)
        # Add the existing return destination at the end of the actual reading sequence.
        page = page.replace(other, other.replace("</nav>", f'<a class="article-return" {return_link}>{i18n("返回博客","Back to blog")}<strong>{i18n("光年手记","Light-year Journal")}</strong></a></nav>'), 1)
        page = page.replace(f'<a href="{SITE}/">{i18n("返回首页","Home")}</a><a href="/atom.xml">RSS</a>', '<a href="/atom.xml">RSS</a>', 1)
        page = page.replace('  <a href="https://github.com/Ernst-Chairy/light-year">GitHub</a>\n', '', 1)
    if translated and locale == "en":
        # Translate generated UI spans even for browsers without JavaScript;
        # retain the Chinese label for the shared language controller.
        page = re.sub(r'<span([^>]*?) data-en="([^"]*)"([^>]*)>([^<]*)</span>',
                      lambda m: f'<span{m[1]} data-zh="{m[4]}" data-en="{m[2]}"{m[3]}>{m[2]}</span>', page)
    return page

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
    node(r,"updated",max((effective_updated(p) for p in POSTS),key=timestamp))
    node(r,"id",SITE+"/")
    node(node(r,"author"),"name","Isaac Cheney")
    node(r,"generator","Light-Year static blog")
    for p in sorted(POSTS,key=lambda p:p["published"],reverse=True):
        e=node(r,"entry")
        node(e,"title",p["title"])
        node(e,"link",href=JOURNAL+p["url"])
        if translation(p): node(e,"link",href=JOURNAL+article_url(p,"en"),rel="alternate",hreflang="en")
        node(e,"id",SITE+p["url"])
        node(e,"published",p["published"])
        node(e,"updated",effective_updated(p))
        source_ns="https://light-year.space/ns/editorial"
        ET.register_namespace("ly", source_ns)
        ET.SubElement(e,f"{{{source_ns}}}summaryZh").text=p["summary_zh"]
        if translation(p):
            ET.SubElement(e,f"{{{source_ns}}}titleEn").text=translation(p)["title"]
        ET.SubElement(e,f"{{{source_ns}}}cover").text=p["cover"]
        if p.get("series"):
            ET.SubElement(e,f"{{{source_ns}}}series").text=p["series"]
            if p.get("series") == "fusheng":
                ET.SubElement(e,f"{{{source_ns}}}volume").text=str(p["volume"])
                if p.get("volume_index"):
                    ET.SubElement(e,f"{{{source_ns}}}volumeIndex").text="true"
                else:
                    ET.SubElement(e,f"{{{source_ns}}}chapter").text=str(p["chapter"])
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

from secondary_editions import edition

def home_latest(page, locale):
    """Render the same published ordinary-post index before any client JS."""
    def attr(zh, en):
        return f'data-en="{esc(en)}" data-zh="{esc(zh)}"'
    def value(zh,en):
        return esc(en if locale == "en" else zh)
    cards=[]
    for p in BLOG_POSTS[:3]:
        t=translation(p)
        title=(p["title"], t["title"] if t else p["title"])
        zh_url=JOURNAL+article_url(p,"zh-CN")
        en_url=JOURNAL+article_url(p,"en")
        tag=TAG_NAMES.get(p["tags"][0],(p["tags"][0],p["tags"][0])) if p["tags"] else ("生活随笔","Journal")
        date=chronology_date(p)
        summary=(p["summary_zh"],p["summary_en"])
        cards.append(f'''        <a class="post" href="{esc(en_url if locale=="en" else zh_url)}" data-zh-href="{esc(zh_url)}" data-en-href="{esc(en_url)}">
          <div class="cover"><img src="{esc(p["cover"])}" width="718" height="356" alt=""></div>
          <div class="meta"><time datetime="{esc(date)}">{esc(date.replace("-","."))}</time><span {attr(*tag)}>{value(*tag)}</span></div>
          <h3 {attr(*title)}>{value(*title)}</h3>
          <p {attr(*summary)}>{value(*summary)}</p>
        </a>''')
    rendered='<div class="posts" id="posts">\n'+"\n".join(cards)+'\n      </div>'
    page,n=re.subn(r'<div class="posts" id="posts">.*?\n      </div>',lambda _:rendered,page,count=1,flags=re.S)
    if n!=1:
        raise ValueError("Expected exactly one Home journal index")
    return page

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    opts=parser.parse_args()
    validate_fusheng(POSTS)
    home=listing(BLOG_POSTS,"光年手记","The Light-Year Journal","/blog/", subtitle=("在这里，记录所见、所思与所爱。","Notes on the world as I see it."))
    routes = {"/blog/":edition(home,"blog"), "/blog/zh/":edition(home,"blog",True),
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
        matching_series = {p.get("series") for p in POSTS if tag in p["tags"]}
        scope = series_url(next(iter(matching_series))) if len(matching_series)==1 and None not in matching_series else "/blog/"
        routes[tag_url(tag)]=legacy_listing(scope+"?topic="+quote(tag,safe=""))
    for i,p in enumerate(POSTS):
        if p["url"] in routes: raise ValueError("Duplicate post route")
        routes[p["url"]]=article(p,i)
        for locale in p.get("translations",{}):
            url=article_url(p,locale)
            if url in routes: raise ValueError("Duplicate language edition route")
            routes[url]=article(p,i,locale)
    for p in REVISIONS:
        if p.get("series")!="fusheng" or p.get("volume_index"):
            raise ValueError("Only Fusheng narrative drafts may be held for revision")
        if p["url"] in routes: raise ValueError("Duplicate revision route")
        routes[p["url"]]=article(p)
    for p in PAGES:
        if p["url"] in routes: raise ValueError("Duplicate page route")
        routes[p["url"]]=article(p)
    routes["/atom.xml"]=atom()
    for path,locale in (("/","en"),("/zh/","zh-CN")):
        routes[path]=home_latest(output_path(path).read_text(encoding="utf-8"),locale)
    changed=[]
    for url,contents in routes.items():
        if '<header class="blog-header" data-poetic-navigation="journal">' in contents:
            for nav_asset in ('home/home.css', 'blog/blog.css', 'blog/blog.js', 'blog/fusheng.css', 'blog/journal-reader.css', 'blog/observations-room.css'):
                contents=re.sub(r'((?:href|src)="/'+re.escape(nav_asset)+r')(?:\?v=[^"]*)?"',lambda m:m[1]+'?v='+sha256((ROOT/nav_asset).read_bytes()).hexdigest()[:12]+'"',contents)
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
