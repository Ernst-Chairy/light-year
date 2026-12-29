"""Offline structural integrity checks for the bilingual static atlas."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re

ROOT=Path(__file__).resolve().parent
class Atlas(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.entries=[]
        self.dossiers=[]
        self.refs=[]
        self.options={}
        self.select=None
        self.current=None
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, a['id']
            self.ids.add(a['id'])
        if tag=='article' and a.get('class')=='entry':
            self.entries.append(a)
        if tag=='details' and a.get('class')=='dossier':
            self.dossiers.append(a)
        if tag=='select':
            self.select=a.get('id')
        if tag=='option' and self.select:
            self.options.setdefault(self.select,set()).add(a.get('value'))
        if 'data-en' in a:
            assert a['data-en'].strip(), f"Empty translation: {tag}"
        for attr in ('href','src'):
            if attr in a: self.refs.append(a[attr])
    def handle_endtag(self, tag):
        if tag=='select': self.select=None
p=Atlas()
html=(ROOT/'index.html').read_text(encoding='utf-8')
p.feed(html)
assert len(p.entries)>=59
assert len(p.dossiers)>=7
assert {'e01','e31','e36','e55','e56','e57','e58','e59','d01','d06','d07'}<=p.ids
assert {int(x['data-era']) for x in p.entries}==set(range(6))
assert {'institutions','economy','order','society'}<=p.options['theme']
assert all(x['data-theme'] in p.options['theme'] for x in p.entries)
assert all(set(x['data-regions'].split())<=p.options['region'] for x in p.entries)
assert all(re.fullmatch(r'e\d+',x['id']) for x in p.entries)
assert all(re.fullmatch(r'd\d+',x['id']) for x in p.dossiers)
for ref in p.refs:
    u=urlsplit(ref)
    if u.scheme:
        assert u.scheme=='https', ref
    elif u.fragment and not u.path:
        assert u.fragment in p.ids, ref
    elif u.path:
        target=ROOT.parent/u.path.lstrip('/') if u.path.startswith('/') else ROOT/u.path
        assert target.is_file(), ref
chronology=re.findall(r'<article class="entry" id="(e\d+)" data-era="(\d+)"[^>]*>\s*<div class="date"><a[^>]*>(\d{4})',html)
assert len(chronology)==len(p.entries)
for era in range(6):
    dates=[int(y) for _,e,y in chronology if int(e)==era]
    assert dates==sorted(dates), (era,dates)
assert re.search(r'<strong>'+str(len(p.entries))+r'</strong><span data-en="entries">',html)
assert re.search(r'<strong>'+str(len(p.dossiers))+r'</strong><span data-en="dossiers">',html)
assert len(re.findall(r'class="dossier-lens"',html))==len(p.dossiers)
assert all('class="references"' in block and 'https://' in block for block in re.findall(r'<article class="entry"[\s\S]*?</article>',html))
assert all(f'href="#{id}"' in html[html.index('id="d07"'):] for id in ("e56","e57","e58","e59"))
assert "https://www.legislation.gov.uk/ukpga/Geo5/1-2/13/enacted?timeline=false" in p.refs
print(f"{len(p.entries)} historical entries, {len(p.dossiers)} dossiers, stable IDs, chronology, local assets, metadata and source links passed.")
