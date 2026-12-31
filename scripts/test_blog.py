"""Static smoke tests for the generated blog (standard library only)."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
import build_blog as builder
from resequence_fusheng import ordered_numbered, zh_number

ROOT = Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths=[]
    def handle_starttag(self, tag, attrs):
        for key,value in attrs:
            if key in ("href","src") and value:
                self.paths.append(value)
    handle_startendtag=handle_starttag

def main():
    subprocess.run([sys.executable,str(ROOT/"scripts/build_blog.py"),"--check"],check=True)
    catalogue=json.loads((ROOT/"blog/posts.json").read_text(encoding="utf-8"))
    all_pages=catalogue["posts"]+catalogue["pages"]
    active=[p for p in catalogue["posts"] if not p.get("revision_pending")]
    revisions=[p for p in catalogue["posts"] if p.get("revision_pending")]
    ns={"a":"http://www.w3.org/2005/Atom","ly":"https://light-year.space/ns/editorial"}
    entries=ET.parse(ROOT/"atom.xml").getroot().findall("a:entry",ns)
    assert len(entries)==len(active)
    for post in active:
        key="https://www.light-year.space"+post["url"]
        entry=next(e for e in entries if e.findtext("a:id",namespaces=ns)==key)
        assert entry.find("a:link",ns).attrib["href"]=="https://journal.light-year.space"+post["url"]
        assert entry.findtext("a:published",namespaces=ns)==post["published"]
        assert entry.findtext("ly:cover",namespaces=ns)==post["cover"]
        edition=builder.translation(post)
        assert entry.findtext("ly:titleEn",namespaces=ns)==(edition["title"] if edition else None)
        source=(ROOT/post["source"]).read_text(encoding="utf-8").strip()
        content=entry.findtext("a:content",namespaces=ns)
        if post.get("volume_index"):
            assert content.startswith(source)
            assert 'class="volume-directory"' in content
            assert entry.findtext("a:updated",namespaces=ns)==builder.effective_updated(post)
        else:
            assert content==source
            assert entry.findtext("a:updated",namespaces=ns)==post["updated"]

    for post in all_pages:
        url=post["url"]
        path=ROOT/url.lstrip("/")
        if url.endswith("/"):path=path/"index.html"
        source=(ROOT/post["source"]).read_text(encoding="utf-8").strip()
        page=path.read_text(encoding="utf-8")
        assert source in page, f"Source body missing from {url}"
        assert 'name="generator" content="Hexo' not in page, f"Old theme still present at {url}"
    translated = [post for post in active if builder.translation(post)]
    assert all(builder.translation(post) for post in active if post.get("editorial") or post.get("series"))
    assert all(not builder.translation(post) for post in active if not post.get("editorial") and not post.get("series"))
    for post in translated:
        edition = builder.translation(post)
        en_url = builder.article_url(post, "en")
        en_page = (ROOT/en_url.lstrip("/")/"index.html").read_text(encoding="utf-8")
        en_source = (ROOT/edition["source"]).read_text(encoding="utf-8").strip()
        assert len(en_source)>200 and en_source in en_page
        assert '<html lang="en">' in en_page
        assert 'class="article-body" lang="en"' in en_page
        assert f'rel="canonical" href="{builder.JOURNAL}{en_url}"' in en_page
        assert f'hreflang="zh-CN" href="{builder.JOURNAL}{post["url"]}"' in en_page
        assert f'href="{post["url"]}">阅读中文版' in en_page
        entry=next(e for e in entries if e.findtext("a:id",namespaces=ns)==builder.SITE+post["url"])
        assert any(link.get("hreflang")=="en" and link.get("href")==builder.JOURNAL+en_url for link in entry.findall("a:link",ns))
    # Generated static listings retain all metadata for combined filtering.
    class Listing(HTMLParser):
        def __init__(self):
            super().__init__()
            self.ids = {}
            self.cards = []
        def handle_starttag(self, tag, attrs):
            data = dict(attrs)
            if data.get("id"):
                self.ids[data["id"]] = data
            if tag == "article" and data.get("class") == "journal-card":
                self.cards.append(data)
    listing=Listing()
    listing.feed((ROOT/"blog/index.html").read_text(encoding="utf-8"))
    assert {"blog-search","blog-topic","blog-sort","blog-reset","blog-empty"} <= listing.ids.keys()
    assert "blog-date" not in listing.ids
    ordinary=[p for p in catalogue["posts"] if not p.get("series")]
    assert len(listing.cards)==len(ordinary)
    assert len({p["cover"] for p in ordinary})==len(ordinary)
    assert all(p.get("cover_caption_zh") and p.get("cover_caption_en") for p in ordinary)
    assert all(card.get("data-date") and card.get("data-topics") and "hidden" not in card for card in listing.cards)
    assert sorted(int(card["data-rank"]) for card in listing.cards)==list(range(len(ordinary)))
    assert builder.magazine_desk({"tags":["Technology"]})=="work"
    assert builder.magazine_desk({"tags":["Languages"]})=="study"
    assert builder.magazine_desk({"tags":["New-topic"]})=="notes"
    assert builder.magazine_desk({"tags":[]})=="notes"
    # A future imported ordinary article replaces the first Home entry while
    # the catalogue's independent series remain excluded by construction.
    original=builder.BLOG_POSTS
    try:
        future=dict(original[0],url="/2030/01/01/future-test/",title="Future test",date="2030-01-01",source_date="2030-01-01")
        builder.BLOG_POSTS=[future,*original]
        assert '/2030/01/01/future-test/' in builder.home_latest((ROOT/"index.html").read_text(),"en")
        assert builder.magazine_desk(dict(future,tags=["Future unknown topic"]))=="notes"
    finally:
        builder.BLOG_POSTS=original
    journal=(ROOT/"blog/index.html").read_text(encoding="utf-8")
    for series in ("observations","fusheng"):
        assert all(p["url"] not in journal for p in catalogue["posts"] if p.get("series")==series)
        route=f"/blog/{series}/"
        assert f'href="{route}"' in journal
        html=(ROOT/route.lstrip("/")/"index.html").read_text(encoding="utf-8")
        assert f'rel="canonical" href="https://journal.light-year.space{route}"' in html
        posts=[post for post in active if post.get("series")==series]
        parser=Listing()
        parser.feed(html)
        assert len(parser.cards)==len(posts)
        if not posts: assert "series-pending" in html
        else: assert parser.ids.get("blog-search")
        for post in posts:
            page=(ROOT/post["url"].lstrip("/")/"index.html").read_text(encoding="utf-8")
            assert f'href="{route}"' in page and "Publication date" in page
            assert "Original article." not in page and "Source note date" not in page
            if post.get("historical_period"):
                assert "Historical period" in page and post["historical_period"] in page
            if post.get("evidence_cutoff"):
                assert "Evidence through" in page and post["evidence_cutoff"] in page
    # Directory content is a post, not a chapter, with one source of truth.
    fusheng=[p for p in active if p.get("series")=="fusheng"]
    chapters=sorted((p for p in fusheng if not p.get("volume_index")),key=lambda p:(p["volume"],p["chapter"]))
    indexes=sorted((p for p in fusheng if p.get("volume_index")),key=lambda p:p["volume"])
    fusheng_html=(ROOT/"blog/fusheng/index.html").read_text(encoding="utf-8")
    for old in revisions:
        assert old["url"] not in fusheng_html
        page=(ROOT/old["url"].lstrip("/")/"index.html").read_text(encoding="utf-8")
        assert "Earlier working draft" in page and "Previous chapter" not in page and "Next chapter" not in page
        assert not any(e.findtext("a:id",namespaces=ns)=="https://www.light-year.space"+old["url"] for e in entries)
    for directory in indexes:
        url=directory["url"]
        page=(ROOT/url.lstrip("/")/"index.html").read_text(encoding="utf-8")
        index_entry=next(e for e in entries if e.findtext("a:id",namespaces=ns)=="https://www.light-year.space"+url)
        feed_content=index_entry.findtext("a:content",namespaces=ns)
        expected=[p for p in chapters if p["volume"]==directory["volume"]]
        parser=Links()
        # Restrict to generated contents (excludes top/bottom general navigation).
        directory_html=page.split('<section class="volume-directory"',1)[1].split("</section>",1)[0]
        parser.feed('<section class="volume-directory"'+directory_html)
        assert parser.paths==[p["url"] for p in expected]
        if any(p.get("prologue") for p in expected):
            assert expected[0]["prologue"] is True and expected[0]["chapter"] == 0
            assert 'data-en="Prologue">楔子<' in directory_html
            assert f"楔子及 {sum(not p.get('prologue') for p in expected)} 章" in directory_html
        for chapter in expected:
            assert builder.esc(chapter["title"]) in directory_html and builder.esc(chapter["historical_period"]) in directory_html
            assert builder.esc(chapter["summary_zh"]) in directory_html and builder.esc(chapter["summary_en"]) in directory_html
            assert f'href="{chapter["url"]}"' in feed_content
        assert f'class="volume-shelf-card" href="{url}"' in fusheng_html
        assert "Contents updated" in page and "not a narrative chapter" in page
        assert "Previous chapter" not in page and "Next chapter" not in page
    for n, chapter in enumerate(chapters):
        page=(ROOT/chapter["url"].lstrip("/")/"index.html").read_text(encoding="utf-8")
        directory=next(d for d in indexes if d["volume"]==chapter["volume"])
        assert f'class="back-link series-back volume-back" href="{directory["url"]}"' in page
        adjacent=page.split('<nav class="article-adjacent"',1)[1].split("</nav>",1)[0]
        parser=Links();parser.feed('<nav class="article-adjacent"'+adjacent)
        assert parser.paths==([chapters[n-1]["url"]] if n>0 else [])+([chapters[n+1]["url"]] if n+1<len(chapters) else [])+[directory["url"],"/blog/fusheng/"]
    # Exercise two future volumes and out-of-order publication without writing fixtures to disk.
    synthetic=[
      {"series":"fusheng","volume":2,"chapter":1,"historical_period":"1910","url":"/chapter-b/","updated":"2030-02-01T08:00:00+08:00","published":"2030-02-01T08:00:00+08:00"},
      {"series":"fusheng","volume":1,"chapter":2,"historical_period":"1909","url":"/chapter-a2/","updated":"2030-02-03T09:00:00+08:00","published":"2030-02-03T09:00:00+08:00"},
      {"series":"fusheng","volume":1,"chapter":1,"historical_period":"1900","url":"/chapter-a1/","updated":"2030-02-02T09:00:00+08:00","published":"2030-02-02T09:00:00+08:00"},
      {"series":"fusheng","volume":2,"volume_index":True,"volume_title":"B","url":"/volume-b/","updated":"2030-01-01T00:00:00Z","published":"2030-01-01T00:00:00Z"},
      {"series":"fusheng","volume":1,"volume_index":True,"volume_title":"A","url":"/volume-a/","updated":"2030-01-01T00:00:00Z","published":"2030-01-01T00:00:00Z"}
    ]
    builder.validate_fusheng(synthetic)
    calendar_fixture=[
        {"series":"fusheng","volume":1,"url":"/winter/","story_order":"1900-12-24:01"},
        {"series":"fusheng","volume":1,"url":"/january/","story_order":"1900-01-12:01"},
        {"series":"fusheng","volume":1,"url":"/spring/","story_order":"1900-03-01:01"},
        {"series":"fusheng","volume":1,"url":"/later/","story_order":"1901-01-29:01"},
    ]
    assert [(p["url"],n) for p,n in ordered_numbered(calendar_fixture)]==[("/january/",1),("/spring/",2),("/winter/",3),("/later/",4)]
    assert [zh_number(x) for x in (1,10,11,20,100,101,110,1001)]==["一","十","十一","二十","一百","一百零一","一百一十","一千零一"]
    try: ordered_numbered(calendar_fixture+[calendar_fixture[0]])
    except ValueError: pass
    else: raise AssertionError("Duplicate historical ordering key accepted")
    prologue={**synthetic[2],"chapter":0,"prologue":True,"url":"/prologue/"}
    builder.validate_fusheng(synthetic+[prologue])
    assert builder.fusheng_chapters(posts=synthetic+[prologue])[0]["url"]=="/prologue/"
    assert [p["url"] for p in builder.fusheng_chapters(posts=synthetic)]==["/chapter-a1/","/chapter-a2/","/chapter-b/"]
    assert builder.effective_updated(synthetic[-1],synthetic)==synthetic[1]["updated"]
    for invalid in (synthetic+[synthetic[0]],synthetic[:-1],synthetic+[synthetic[-1]],synthetic+[{**synthetic[0],"chapter":0}],synthetic+[{**synthetic[0],"chapter":3,"prologue":True}]):
        try:builder.validate_fusheng(invalid)
        except ValueError:pass
        else:raise AssertionError("Invalid Fusheng catalog accepted")
    home=(ROOT/"index.html").read_text(encoding="utf-8")
    assert 'href="/archives/"' not in home
    assert 'href="https://learn.light-year.space/"' in home and 'href="https://journal.light-year.space/"' in home
    assert 'href="/about/"' in home and 'id="about-heading"' not in home
    about=(ROOT/"about/index.html").read_text(encoding="utf-8")
    assert 'class="about-portrait"' in about and 'src="isaac-avatar.webp"' in about
    assert (ROOT/"about/isaac-avatar.webp").is_file()
    for route in ("archives/index.html", "archives/2025/index.html", "archives/2025/03/index.html"):
        if not (ROOT/route).exists(): continue
        page=(ROOT/route).read_text(encoding="utf-8")
        assert 'rel="canonical" href="https://journal.light-year.space/"' in page
    for post in catalogue["posts"]:
        if post.get("editorial") and not post.get("series"):
            page=(ROOT/post["url"].lstrip("/")/"index.html").read_text(encoding="utf-8")
            assert "AI-assisted public retrospective" in page
            assert "Editorial publication date" in page and "Source note date" in page
            assert post.get("source_date",post["date"]) in page and post["published"][:10] in page
    learning=(ROOT/"learn/index.html").read_text(encoding="utf-8")
    assert 'href="https://learn.light-year.space/non-life/"' in learning and 'id="roadmap"' in learning
    assert 'class="featured course-card" data-status="available"' in learning
    assert (ROOT/"learn/non-life/index.html").exists()
    errors=[]
    for path in ROOT.rglob("*.html"):
        if path.is_relative_to(ROOT/"blog/content") or ".git" in path.parts:continue
        parser=Links()
        parser.feed(path.read_text(encoding="utf-8"))
        for ref in parser.paths:
            url=urlsplit(ref)
            if not url.path:continue
            domains={"journal.light-year.space":"/blog/","explore.light-year.space":"/explore/","projects.light-year.space":"/projects/","learn.light-year.space":"/learn/","universe.light-year.space":"/universe/","epoch.light-year.space":"/epoch/","www.light-year.space":"/","light-year.space":"/"}
            if url.netloc:
                if url.hostname not in domains:continue
                local_path=domains[url.hostname] if url.path=="/" else url.path
                if url.hostname=="learn.light-year.space" and any(url.path=="/"+course or url.path.startswith("/"+course+"/") for course in ("non-life","japanese","english","excel","project-management","sql","python","power-bi","market-entry","career-roadmap")):
                    local_path="/learn"+url.path+("/" if url.path in ("/non-life","/japanese","/english","/excel","/project-management","/sql","/python","/power-bi","/market-entry","/career-roadmap") else "")
                if url.hostname=="universe.light-year.space" and url.path!="/" and not url.path.startswith(("/universe/","/home/")):
                    local_path="/universe"+url.path
                if url.hostname=="epoch.light-year.space" and url.path!="/" and not url.path.startswith(("/epoch/","/home/")):
                    local_path="/epoch"+url.path
                target=ROOT/unquote(local_path.lstrip("/"))
            elif url.scheme:continue
            else:target=(ROOT/unquote(url.path.lstrip("/"))) if url.path.startswith("/") else (path.parent/unquote(url.path))
            if target.is_dir():target=target/"index.html"
            if not target.exists():
                errors.append(f"{path.relative_to(ROOT)} -> {ref}")
    assert not errors, "\n".join(errors)
    print(f"{len(all_pages)} original bodies, {len(entries)} Atom entries and static internal links passed")
    from test_nonlife import run as test_nonlife
    test_nonlife()
if __name__=="__main__":main()
