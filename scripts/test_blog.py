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
    assert {"blog-search","blog-topic","blog-date","blog-reset","blog-empty"} <= listing.ids.keys()
    assert len(listing.cards)==len(catalogue["posts"])
    assert all(card.get("data-date") and card.get("data-topics") and "hidden" not in card for card in listing.cards)
    home=(ROOT/"index.html").read_text(encoding="utf-8")
    assert 'href="/archives/"' not in home
    assert 'href="/learn/"' in home and 'href="/blog/"' in home
    for route in ("archives/index.html", "archives/2025/index.html", "archives/2025/03/index.html"):
        if not (ROOT/route).exists(): continue
        page=(ROOT/route).read_text(encoding="utf-8")
        assert 'rel="canonical" href="https://www.light-year.space/blog/"' in page
    for post in catalogue["posts"]:
        if post.get("editorial"):
            page=(ROOT/post["url"].lstrip("/")/"index.html").read_text(encoding="utf-8")
            assert "AI-assisted public retrospective" in page
            assert "Editorial publication date" in page and "Source note date" in page
            assert post.get("source_date",post["date"]) in page and post["published"][:10] in page
    errors=[]
    for path in ROOT.rglob("*.html"):
        if path.is_relative_to(ROOT/"blog/content") or ".git" in path.parts:continue
        parser=Links()
        parser.feed(path.read_text(encoding="utf-8"))
        for ref in parser.paths:
            url=urlsplit(ref)
            if url.netloc or url.scheme or not url.path:continue
            target=(ROOT/unquote(url.path.lstrip("/"))) if url.path.startswith("/") else (path.parent/unquote(url.path))
            if target.is_dir():target=target/"index.html"
            if not target.exists():
                errors.append(f"{path.relative_to(ROOT)} -> {ref}")
    assert not errors, "\n".join(errors)
    print(f"{len(all_pages)} original bodies, {len(entries)} Atom entries and static internal links passed")
if __name__=="__main__":main()
