"""Static hierarchy, legacy anchors, source/route coverage; no network."""
from pathlib import Path
from html.parser import HTMLParser
import json
import re
from collections import Counter
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/"universe-src/manifest.json").read_text())
pages={p["slug"]:p for p in manifest["pages"]}
class Audit(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.classes=Counter();self.hrefs=[];self.h1=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=="h1":self.h1+=1
        if "id" in attrs:self.ids.append(attrs["id"])
        self.classes.update(attrs.get("class","").split())
        if "href" in attrs:self.hrefs.append(attrs["href"])
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
audits={}
for slug,p in pages.items():
    a=Audit();path=ROOT/"universe"/slug/"index.html";a.feed(path.read_text())
    audits[slug]=a
    assert a.h1==1,(slug,a.h1)
    assert len(a.ids)==len(set(a.ids)),slug
    canonical="https://universe.light-year.space/"+(slug+"/" if slug else "")
    assert canonical in a.hrefs,(slug,canonical)
    assert (ROOT/"universe-src"/p["source"]).is_file()
    if slug:
        assert p["parent"] in pages,slug
        assert "atlas-crumb" in a.classes,slug
for slug,a in audits.items():
    for href in a.hrefs:
        url=urlsplit(href)
        if not url.netloc and url.path.startswith("/universe/"):
            target=url.path[len("/universe/"):].strip("/")
            if target=="light-time":continue
            assert target in pages or (ROOT/url.path.lstrip("/")).is_file(),(slug,href)
            if url.fragment and target in audits:assert url.fragment in audits[target].ids,(slug,href)
old_anchors=manifest["anchors"]
assert len(old_anchors)>=75
for anchor,slug in old_anchors.items():
    assert slug in audits and anchor in audits[slug].ids,(anchor,slug)
assert audits[""].classes["atlas-tile"]==6
assert audits[""].classes["world-card"]==0
assert audits[""].classes["rocket"]==0
assert audits["planets"].classes["world-card"]==8
assert audits["planets"].classes["profile-link"]==8
assert audits["planets"].classes["deep-profile"]==0
for planet in ("mercury","venus","earth","mars","jupiter","saturn","uranus","neptune"):
    assert audits[f"planets/{planet}"].classes["deep-profile"]==1
for slug,key,num in [
    ("worlds/moons","satellite-card",13),("spaceflight/updates","update-card",7),
    ("spaceflight/launchers","rocket",14),("spaceflight/missions","mission",15),
    ("spaceflight/history","history-entry",11)]:
    assert audits[slug].classes[key]>=num,(slug,key,num)
assert audits["worlds/ocean-worlds"].classes["ocean-card"]==4
assert audits["worlds/ocean-worlds"].classes["ocean-mission"]==3
assert audits["worlds/ocean-worlds"].classes["ocean-layer"]==14
assert all(id in audits["worlds/ocean-worlds"].ids for id in ("ocean-europa","ocean-enceladus","ocean-ganymede","ocean-titan"))
assert "https://pubmed.ncbi.nlm.nih.gov/41407902/" in audits["worlds/ocean-worlds"].hrefs
assert "/universe/worlds/ocean-worlds/" in audits["worlds"].hrefs
assert "/universe/worlds/ocean-worlds/#ocean-titan" in audits["worlds/moons"].hrefs
assert "/universe/planets/energy-balance/" in audits["planets"].hrefs
assert "/universe/planets/energy-balance/" in audits["planets/compare"].hrefs
assert audits["planets/energy-balance"].classes["energy-pair"]==4
assert "https://science.nasa.gov/earth/earth-observatory/climate-and-earths-energy-budget/" in audits["planets/energy-balance"].hrefs
# The static table is also usable without JavaScript; independently calculate both output columns.
rows=re.findall(r'data-planet="(\w+)" data-s="([\d.]+)" data-a="([\d.]+)".*?</th><td>[\d.]+</td><td>[\d.]+</td><td>([\d.]+)</td><td>([\d.]+)</td>', (ROOT/"universe-src/planets-energy-balance.fragment").read_text())
assert len(rows)==4,rows
for key,irradiance,albedo,absorption,temperature in rows:
    absorbed=float(irradiance)*(1-float(albedo))/4
    assert abs(absorbed-float(absorption))<0.051,key
    assert abs((absorbed/5.670374419e-8)**.25-float(temperature))<0.051,key
# The seasons reference is the sole input table for the browser model.
assert "/universe/planets/seasons/" in audits["planets"].hrefs
assert "/universe/planets/seasons/" in audits["planets/compare"].hrefs
season = (ROOT/"universe-src/planets-seasons.fragment").read_text()
season_rows = re.findall(r'<tr data-season-world="(\w+)" data-tilt="([\d.]+)" data-solar-day="([\d.]+)" data-year="([\d.]+)" data-kind="(\w+)"><th.*?</th><td>([\d.]+)°</td><td>([−\d.]+)</td><td>([\d.]+)</td><td>([\d,.]+)</td><td>([\d,.]+)</td><td>([\d.]+)</td>', season)
expected_seasons = [
    ("mercury", .034, 1407.6, 4222.6, 88, .206, "slow"),
    ("venus", 177.4, -5832.5, 2802, 224.7, .007, "slow"),
    ("earth", 23.4, 23.9, 24, 365.2, .017, "rock"),
    ("mars", 25.2, 24.6, 24.7, 687, .094, "rock"),
    ("jupiter", 3.1, 9.9, 9.9, 4331, .049, "giant"),
    ("saturn", 26.7, 10.7, 10.7, 10747, .052, "giant"),
    ("uranus", 97.8, -17.2, 17.2, 30589, .047, "giant"),
    ("neptune", 28.3, 16.1, 16.1, 59800, .010, "giant"),
]
assert len(season_rows)==len(expected_seasons)==8
for row,ref in zip(season_rows,expected_seasons):
    key,tilt,solar,year,kind,shown_tilt,spin,shown_solar,shown_year,quarter,ecc=row
    observed=(key,float(tilt),float(spin.replace("−","-")),float(solar),float(year),float(ecc),kind)
    assert observed==ref,(observed,ref)
    assert float(tilt)==float(shown_tilt) and float(solar)==float(shown_solar) and float(year)==float(shown_year.replace(",",""))
    assert abs(float(quarter.replace(",",""))-float(year)/4)<.006
assert "https://nssdc.gsfc.nasa.gov/planetary/factsheet/" in audits["planets/seasons"].hrefs
assert "https://nssdc.gsfc.nasa.gov/planetary/factsheet/planetfact_notes.html" in audits["planets/seasons"].hrefs
assert audits["planets/seasons"].classes["season-plot"]==1 and audits["planets/seasons"].classes["season-case"]==3
assert "/universe/settlement/water-loop/" in audits["settlement"].hrefs
water = (ROOT/"universe-src/settlement-water-loop.fragment").read_text()
water_rows = re.findall(r'<tr data-rate="(\d+)"><th scope="row">\d+%</th><td>([\d,.]+)</td>',water)
assert len(water_rows)==4,water_rows
for rate,loss in water_rows:
    assert abs(4*4*180*(100-int(rate))/100-float(loss.replace(",","")))<1e-9
assert "https://www.nasa.gov/reference/environmental-control-and-life-support-systems-eclss/" in audits["settlement/water-loop"].hrefs
assert "https://www.nasa.gov/missions/station/iss-research/nasa-achieves-water-recovery-milestone-on-international-space-station/" in audits["settlement/water-loop"].hrefs
assert "/universe/worlds/sun-weather/" in audits["worlds"].hrefs
sun = (ROOT/"universe-src/worlds-sun-weather.fragment").read_text()
sun_rows = re.findall(r'<tr data-speed="(\d+)"><td>\d+</td><td>([\d.]+)</td><td>([\d.]+)</td>',sun)
assert len(sun_rows)==3,sun_rows
for v,hours,days in sun_rows:
    seconds=149597870.7/int(v)
    assert abs(seconds/3600-float(hours))<0.0051
    assert abs(seconds/86400-float(days))<0.0051
assert "https://ssd.jpl.nasa.gov/glossary/au.html" in audits["worlds/sun-weather"].hrefs
assert "https://physics.nist.gov/cuu/Constants/Value/c.html" in audits["worlds/sun-weather"].hrefs
assert "https://www.swpc.noaa.gov/phenomena/coronal-mass-ejections" in audits["worlds/sun-weather"].hrefs
assert "https://science.nasa.gov/blogs/parker-solar-probe/2026/12/09/nasas-parker-solar-probe-marks-30th-solar-encounter/" in audits["worlds/sun-weather"].hrefs
all_links=set(href for a in audits.values() for href in a.hrefs if href.startswith("https://") and "light-year.space" not in href)
assert len(all_links)>=92,len(all_links)
print(f"Solar Atlas: {len(pages)+1} independently addressable pages including light-time, {len(old_anchors)} bookmark IDs, all preserved feature counts, {len(all_links)} external references.")

# Unrounded values in the NSSDCA Jovian satellite table and independent ratios.
from decimal import Decimal
fragment=(ROOT/"universe-src/worlds-resonance.fragment").read_text()
rows=re.findall(r'<tr data-res-moon="(\w+)" data-a="([\d.]+)" data-period="([\d.]+)" data-phase="(\d+)"><th.*?</th><td>([\d.]+)</td><td>([\d.]+)</td><td>([\d.]+)</td><td>([\d.]+)</td>',fragment)
expected=[("io","421.8","1.769138","0.004"),("europa","671.1","3.551181","0.009"),("ganymede","1070.4","7.154553","0.001"),("callisto","1882.7","16.689017","0.007")]
assert len(rows)==4
for (key,a,period,phase,a2,p2,e,ratio),ref in zip(rows,expected):
 assert (key,a,period,e)==ref and a==a2 and period==p2
 assert Decimal(ratio)==(Decimal("7.154553")/Decimal(period)).quantize(Decimal(".001"))
for parent in ("worlds/moons","worlds/ocean-worlds"):assert "/universe/worlds/moons/resonance/" in audits[parent].hrefs
assert "https://nssdc.gsfc.nasa.gov/planetary/factsheet/joviansatfact.html?level=1" in audits["worlds/moons/resonance"].hrefs
assert all(id in audits["worlds/moons/resonance"].ids for id in ("res-time","res-model","res-play","res-reset","res-count-io","res-count-europa","res-count-ganymede","res-count-callisto"))
print("Four source moons and ratios, precise hierarchy and source links passed.")
