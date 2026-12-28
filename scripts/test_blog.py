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
