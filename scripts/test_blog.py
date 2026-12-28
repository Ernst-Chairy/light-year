"""Static smoke tests for the generated blog (standard library only)."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import subprocess
import sys
import xml.etree.ElementTree as ET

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
    ns={"a":"http://www.w3.org/2005/Atom"}
    entries=ET.parse(ROOT/"atom.xml").getroot().findall("a:entry",ns)
    assert len(entries)==len(catalogue["posts"])
    for post in catalogue["posts"]:
        key="https://www.light-year.space"+post["url"]
        entry=next(e for e in entries if e.findtext("a:id",namespaces=ns)==key)
        assert entry.find("a:link",ns).attrib["href"]=="https://journal.light-year.space"+post["url"]
        assert entry.findtext("a:published",namespaces=ns)==post["published"]
        assert entry.findtext("a:content",namespaces=ns)==(ROOT/post["source"]).read_text(encoding="utf-8").strip()

    for post in all_pages:
        url=post["url"]
        path=ROOT/url.lstrip("/")
        if url.endswith("/"):path=path/"index.html"
        source=(ROOT/post["source"]).read_text(encoding="utf-8").strip()
        page=path.read_text(encoding="utf-8")
        assert source in page, f"Source body missing from {url}"
        assert 'name="generator" content="Hexo' not in page, f"Old theme still present at {url}"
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
    assert len(listing.cards)==len(catalogue["posts"])
    assert all(card.get("data-date") and card.get("data-topics") and "hidden" not in card for card in listing.cards)
    journal=(ROOT/"blog/index.html").read_text(encoding="utf-8")
    for series in ("observations","fusheng"):
        route=f"/blog/{series}/"
        assert f'href="{route}"' in journal
        html=(ROOT/route.lstrip("/")/"index.html").read_text(encoding="utf-8")
        assert f'rel="canonical" href="https://journal.light-year.space{route}"' in html
        posts=[post for post in catalogue["posts"] if post.get("series")==series]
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
                if url.hostname=="learn.light-year.space" and (url.path=="/non-life" or url.path.startswith("/non-life/")):
                    local_path="/learn/non-life/" if url.path=="/non-life" else "/learn"+url.path
                target=ROOT/unquote(local_path.lstrip("/"))
            elif url.scheme:continue
            else:target=(ROOT/unquote(url.path.lstrip("/"))) if url.path.startswith("/") else (path.parent/unquote(url.path))
            if target.is_dir():target=target/"index.html"
            if not target.exists():
                errors.append(f"{path.relative_to(ROOT)} -> {ref}")
    assert not errors, "\n".join(errors)
    print(f"{len(all_pages)} original bodies, {len(entries)} Atom entries and static internal links passed")
if __name__=="__main__":main()
