"""Offline integrity checks: independent era and dossier pages, search index and bookmarks."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter
import hashlib,json,re

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/"epoch"
manifest=json.loads((ROOT/"epoch-src/manifest.json").read_text())
pages={p["slug"]:p for p in manifest["pages"]}
class Atlas(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set();self.entries=[];self.dossiers=[];self.refs=[];self.options={};self.select=None;self.h1=0;self.classes=Counter()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs);self.classes.update(a.get("class","").split())
        if "id" in a:
            assert a["id"] not in self.ids,a["id"]
            self.ids.add(a["id"])
        if tag=="h1":self.h1+=1
        if tag=="article" and a.get("class")=="entry":self.entries.append(a)
        if tag=="article" and "dossier-article" in a.get("class","").split():self.dossiers.append(a)
        if tag=="select":self.select=a.get("id")
        if tag=="option" and self.select:self.options.setdefault(self.select,set()).add(a.get("value"))
        if "data-en" in a:assert a["data-en"].strip(),f"Empty translation: {tag}"
        for attr in ("href","src"):
            if attr in a:self.refs.append(a[attr])
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
    def handle_endtag(self,tag):
        if tag=="select":self.select=None
audits={}
for slug,p in pages.items():
    a=Atlas();content=(PUBLIC/slug/"index.html").read_text()
    a.feed(content);audits[slug]=a
    assert a.h1==1,(slug,a.h1)
    assert "https://epoch.light-year.space/"+(slug+"/" if slug else "") in a.refs
    if slug:assert p["parent"] in pages and a.classes["epoch-crumb"]==1
    assets=["/epoch/atlas.css","/epoch/atlas.js","/home/design.css"]
    if not slug:assets.append("/epoch/atlas-legacy.js")
    for asset in assets:
        digest=hashlib.sha256((ROOT/asset.lstrip("/")).read_bytes()).hexdigest()[:12]
        assert [ref for ref in a.refs if urlsplit(ref).path==asset]==[asset+"?v="+digest],(slug,asset)
    if slug:assert not any(urlsplit(ref).path=="/epoch/atlas-legacy.js" for ref in a.refs)

assert audits[""].classes["epoch-era-tile"]==6
assert not audits[""].entries
assert len(audits["chronicle"].entries)==66
assert all(x.get("data-search") for x in audits["chronicle"].entries)
assert audits["dossiers"].classes["epoch-era-tile"]==11
canonical=[x for slug,a in audits.items() if slug.startswith("chronicle/") for x in a.entries]
dossiers=[x for slug,a in audits.items() if slug.startswith("dossiers/") for x in a.dossiers]
assert len(canonical)==len(audits["chronicle"].entries)
assert len(dossiers)==11
assert {x["id"] for x in canonical}=={x["id"] for x in audits["chronicle"].entries}
assert {int(x["data-era"]) for x in canonical}==set(range(6))
index=audits["chronicle"]
assert all(x["data-theme"] in index.options["theme"] for x in canonical)
assert all(set(x["data-regions"].split())<=index.options["region"] for x in canonical)
assert all(re.fullmatch(r"e\d+",x["id"]) for x in canonical)
assert all(re.fullmatch(r"d\d+",x["id"]) for x in dossiers)
for anchor,slug in manifest["anchors"].items():
    assert slug in audits and anchor in audits[slug].ids,(anchor,slug)
for slug,a in audits.items():
    for ref in a.refs:
        u=urlsplit(ref)
        if u.scheme:
            assert u.scheme=="https",ref
        elif u.fragment and not u.path:
            assert u.fragment in a.ids,(slug,ref)
        elif u.path:
            target=ROOT/u.path.lstrip("/") if u.path.startswith("/") else PUBLIC/slug/u.path
            if target.is_dir():target=target/"index.html"
            assert target.is_file(),(slug,ref)
            if u.path.startswith("/epoch/") and u.fragment:
                other=u.path[len("/epoch/"):].strip("/")
                assert u.fragment in audits[other].ids,(slug,ref)
for slug in [p for p in pages if p.startswith("chronicle/")]:
    text=(PUBLIC/slug/"index.html").read_text()
    dates=[int(y) for y in re.findall(r'<article class="entry"[^>]+>\s*<div class="date"><a[^>]*>(\d{4})',text)]
    assert len(dates)==len(audits[slug].entries)
    assert dates==sorted(dates),(slug,dates)
    assert all('class="references"' in block and 'https://' in block for block in re.findall(r'<article class="entry"[\s\S]*?</article>',text))
assert all(any(ref.endswith("#"+i) for ref in audits["dossiers/parliamentary-power"].refs) for i in ("e56","e57","e58","e59"))
assert "https://www.legislation.gov.uk/ukpga/Geo5/1-2/13/enacted?timeline=false" in audits["dossiers/parliamentary-power"].refs
haiti=audits["dossiers/haiti-sovereignty"]
assert all(any(ref.endswith("#"+i) for ref in haiti.refs) for i in ("e36","e60","e61","e38"))
assert len([ref for ref in haiti.refs if ref.startswith("https://mjp.univ-perp.fr/constit/")])==4
from decimal import Decimal
ledger=(PUBLIC/"dossiers/haiti-sovereignty/index.html").read_text()
schedule=re.findall(r'data-annual="([0-9.]+)" data-years="(\d+)"',ledger)
assert len(schedule)==6 and sum(Decimal(amount)*int(years) for amount,years in schedule)==Decimal("60")
assert "24" in ledger and "6" in ledger and "30" in ledger
assert haiti.classes["epoch-debt-bar"]==6
zoll=audits["dossiers/zollverein"]
assert all(any(ref.endswith("#"+i) for ref in zoll.refs) for i in ("e62","e63","e14"))
raw=(PUBLIC/"dossiers/zollverein/index.html").read_text()
assert list(map(int,re.findall(r'data-area="(\d+)"',raw)))==[420301,447507,492621,510628]
assert sum(map(int,re.findall(r'data-votes="(\d+)"',raw)))==58
settle=[tuple(map(int,row)) for row in re.findall(r'data-collected="(\d+)" data-share="(\d+)" data-settlement="(-?\d+)"',raw)]
assert settle==[(70,54,-16),(20,27,7),(0,9,9)]
assert sum(x[0] for x in settle)==sum(x[1] for x in settle)==90 and sum(x[2] for x in settle)==0
assert all(c+s==v for c,v,s in settle)
meiji=audits["dossiers/meiji-land-tax"]
assert all(any(ref.endswith("#"+i) for ref in meiji.refs) for i in ("e64","e65","e13","d05","d01"))
raw=(PUBLIC/"dossiers/meiji-land-tax/index.html").read_text()
burden=re.findall(r'data-income="(\d+)" data-tax="([0-9.]+)".*?<i style="width:([0-9.]+)%"></i>.*?<strong>([0-9.]+)%</strong>',raw,re.S)
assert len(burden)==4 and [(int(i),Decimal(t)) for i,t,_,_ in burden]==[(12,Decimal("3")),(6,Decimal("3")),(12,Decimal("2.5")),(6,Decimal("2.5"))]
for income,tax,width,display in burden:
    ratio=Decimal(tax)/Decimal(income)*100
    assert abs(Decimal(width)-ratio)<Decimal(".0001") and abs(Decimal(display)-ratio)<Decimal(".01")
assert "https://www.archives.go.jp/ayumi/kobetsu/m06_1873_03.html" in meiji.refs
assert "https://www.digital.archives.go.jp/item/4151009" in meiji.refs
postal=audits["dossiers/postal-union"]
assert all(any(ref.endswith("#"+i) for ref in postal.refs) for i in ("e66","d04","d09"))
assert "https://www.govinfo.gov/content/pkg/STATUTE-19/pdf/STATUTE-19-Pg577.pdf" in postal.refs
raw=(PUBLIC/"dossiers/postal-union/index.html").read_text()
charges=[tuple(map(int,row)) for row in re.findall(r'data-weight="(\d+)" data-units="(\d+)" data-rate="(\d+)" data-charge="(\d+)"',raw)]
assert charges==[(15,1,25,25),(16,2,25,50),(30,2,25,50),(31,3,25,75)]
assert all(((w+14)//15)*r==c and n*r==c for w,n,r,c in charges)
settlements=[tuple(map(int,row)) for row in re.findall(r'data-collected="(\d+)" data-transfer="(-?\d+)" data-balance="(\d+)"',raw)]
assert settlements==[(25,-2,23),(0,2,2),(0,0,0)]
assert sum(x[1] for x in settlements)==0 and sum(x[2] for x in settlements)==25
assert all(c+t==b for c,t,b in settlements)
print(f"{len(pages)} independent pages, {len(canonical)} canonical records, {len(dossiers)} dossiers, {len(manifest['anchors'])} bookmarks, chronology and source links passed.")
