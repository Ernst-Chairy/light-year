"""Conservative, repeatable refresh of the public Matchday fixture snapshot.

Fetch only the already-adopted CC0 OpenFootball and CC BY-SA Wikimedia
sources; retain exact per-revision attribution. Official observations are a
separate, human-verified factual input (no scraping of restricted reports).
A dry run never writes; errors or conflicts leave the original file intact.
"""
from __future__ import annotations
import argparse, copy, hashlib, json, re, sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
from lxml import html

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "matchday/fixtures.json"
DETAILS = ROOT / "matchday/match-details.json"
SOURCES = {"pl":"https://raw.githubusercontent.com/openfootball/football.json/master/2026-27/en.1.json",
           "pl-wiki":"https://en.wikipedia.org/wiki/2026%E2%80%9327_Premier_League",
           "ucl":"https://en.wikipedia.org/wiki/2026%E2%80%9327_UEFA_Champions_League_league_phase"}
CODES = dict(zip("ARS AVL BOU BRE BHA CHE COV CRY EVE FUL HUL IPS LEE LIV MCI MUN NEW NFO SUN TOT".split(),
    ["Arsenal","Aston Villa","Bournemouth","Brentford","Brighton & Hove Albion","Chelsea","Coventry City","Crystal Palace","Everton","Fulham","Hull City","Ipswich Town","Leeds United","Liverpool","Manchester City","Manchester United","Newcastle United","Nottingham Forest","Sunderland","Tottenham Hotspur"]))
OFFICIAL_HOSTS = {"premierleague.com","uefa.com","mancity.com","manutd.com","thefa.com","efl.com","leedsunited.com","evertonfc.com"}
COMPETITIONS = {"premier-league","champions-league","efl-cup","fa-cup","community-shield","friendly"}
SEASON_START, SEASON_END = date(2026,7,1), date(2027,6,30)
class RefreshError(ValueError): pass

def require(condition, msg):
    if not condition: raise RefreshError(msg)
def digest(raw): return hashlib.sha256(raw).hexdigest()
def strip(node): return " ".join(node.text_content().split())
def pl_name(name): return re.sub(r" (?:FC|AFC)$","",name.removeprefix("AFC "))
def checked_date(s):
    try: d=date.fromisoformat(s)
    except (TypeError,ValueError) as exc: raise RefreshError(f"Invalid fixture date: {s!r}") from exc
    require(SEASON_START<=d<=SEASON_END, f"Outside 2026/27 season: {s}")
    return d
def checked_time(t):
    require(t is None or isinstance(t,str) and re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d",t),f"Invalid kickoff time {t!r}")
    return t
def pair(v):
    require(isinstance(v,list) and len(v)==2 and all(type(x) is int and 0<=x<=99 for x in v),f"Invalid score: {v!r}")
    return v
def parse_score(s):
    m=re.fullmatch(r"(\d{1,2})\s*[–−-]\s*(\d{1,2})",s)
    return pair(list(map(int,m.groups()))) if m else None
def utc_kickoff(d,t,z):
    checked_date(d); checked_time(t); require(z in ("Europe/London","Europe/Paris"),f"Unknown timezone {z}")
    return datetime.fromisoformat(f"{d}T{t}:00").replace(tzinfo=ZoneInfo(z)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if t else None
def read_sources():
    found={}
    for key,url in SOURCES.items():
        req=Request(url,headers={"User-Agent":"Light-Year Matchday noncommercial archive/1.0 (https://explore.light-year.space/matchday/)", "Accept":"application/json,text/html"})
        with urlopen(req,timeout=30) as r:
            require(urlsplit(r.geturl()).hostname==urlsplit(url).hostname, f"Unexpected source redirect: {key}")
            raw=r.read(8_000_001);require(0<len(raw)<=8_000_000,f"Unexpected source size: {key}")
        found[key]=raw
    return found
def wiki_doc(raw,kind,sources):
    doc=html.fromstring(raw,parser=html.HTMLParser(encoding="utf-8"))
    rev=doc.xpath('//*[@id="t-permalink"]//a/@href')
    require(len(rev)==1 and re.search(r"\boldid=(\d+)",rev[0]),f"Missing exact Wikimedia revision: {kind}")
    rid=re.search(r"\boldid=(\d+)",rev[0])[1]
    key=f"{kind}-r{rid}"
    src=copy.deepcopy(sources[kind]);src.update(revision_url=f"https://en.wikipedia.org/w/index.php?oldid={rid}",sha256=digest(raw))
    date_text=doc.xpath('//li[@id="footer-info-lastmod"]/text()')
    if date_text: src["source_last_edited"]=" ".join(date_text[0].split())
    return doc,key,src

def parse_pl_matrix(raw,sources):
    doc,key,src=wiki_doc(raw,"pl-wiki",sources)
    candidates=[]
    for t in doc.xpath("//table"):
        rows=t.xpath("./tbody/tr|./tr")
        if len(rows)==21 and len(rows[0])==21 and strip(rows[0][0])=="Home \\ Away": candidates.append(rows)
    require(len(candidates)==1,"Missing or ambiguous Premier League results matrix")
    rows=candidates[0]; cols=[strip(c) for c in rows[0][1:]]
    require(len(cols)==20 and set(cols)==set(CODES),"Premier League matrix team columns changed")
    out={}; homes=set()
    for row in rows[1:]:
        require(len(row)==21,"Malformed matrix row")
        home=strip(row[0]);require(home in CODES.values() and home not in homes,"Unexpected/duplicate matrix home team")
        homes.add(home)
        for code,cell in zip(cols,row[1:]):
            away=CODES[code];s=strip(cell)
            if home==away:
                require(s in ("—","–","-"),"Unexpected self-match in matrix");continue
            v=parse_score(s)
            # Empty or footnote cells are unknown; never transform text into a result.
            out[(home,away)]=v
    require(len(out)==380,"Matrix coverage changed")
    return out,key,src

def parse_openfootball(raw,sources):
    try: data=json.loads(raw)
    except Exception as exc: raise RefreshError("OpenFootball JSON invalid") from exc
    require(isinstance(data,dict) and isinstance(data.get("matches"),list),"OpenFootball schema changed")
    out={}
    for m in data["matches"]:
        key=(pl_name(m["team1"]),pl_name(m["team2"]))
        require(key not in out and all(x in CODES.values() for x in key) and key[0]!=key[1],"OpenFootball unexpected pair")
        checked_date(m["date"]); checked_time(m.get("time"))
        require(re.fullmatch(r"Matchday (?:[1-9]|[12]\d|3[0-8])",m["round"]), "Unexpected EPL round")
        score=m.get("score") or {}
        if isinstance(score,list):score={"ft":pair(score)}
        require(isinstance(score,dict),"Unexpected OpenFootball score schema")
        m["score"]=score
        for k in ("ft","ht"):
            if score.get(k) is not None: pair(score[k])
        if score.get("ht") is not None:
            require(score.get("ft") is not None and all(h<=f for h,f in zip(score["ht"],score["ft"])),"Invalid OpenFootball half time")
        out[key]=m
    require(len(out)==380,"OpenFootball pair coverage changed")
    h=digest(raw);key=f"pl-refresh-{h[:12]}";src=copy.deepcopy(sources["pl"]);src["sha256"]=h
    return out,key,src

def parse_ucl(raw,sources):
    doc,key,src=wiki_doc(raw,"ucl",sources)
    out={}
    boxes=doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," footballbox ")]')
    for b in boxes:
        home=b.xpath('.//th[@class="fhome"]'); away=b.xpath('.//th[@class="faway"]')
        dt=b.xpath('.//*[contains(concat(" ",normalize-space(@class)," ")," dtstart ")]/text()')
        tm=b.xpath('.//*[@class="ftime"]/text()'); sc=b.xpath('.//*[@class="fscore"]')
        rounds=b.xpath("preceding::h3[1]/text()|preceding::h4[1]/text()")
        round_=next((x for x in reversed(rounds) if re.fullmatch(r"Matchday [1-8]",x)),None)
        require(len(home)==len(away)==len(dt)==len(sc)==1 and round_,"Malformed UCL league-phase fixture")
        t=tm[0].strip() if tm else None;checked_date(dt[0]);checked_time(t)
        k=(strip(home[0]),strip(away[0]),round_)
        require(k not in out,"Duplicate UCL fixture")
        out[k]={"date":dt[0],"time":t,"score":parse_score(strip(sc[0]))}
    require(len(out)==144,"UCL league-phase coverage changed")
    # An independently structured matchday summary on the same exact
    # licensed revision must agree with each individual result box.
    tables=doc.xpath('//table[contains(concat(" ",normalize-space(@class)," ")," sports-series ")]')
    require(len(tables)==8,"UCL matchday summary layout changed")
    summary={}
    for n,t in enumerate(tables,1):
        rows=t.xpath("./tbody/tr|./tr")
        require(len(rows)==19 and [strip(c) for c in rows[0]]==["Home team","Score","Away team"],"Malformed UCL round summary")
        for row in rows[1:]:
            require(len(row)==3,"Malformed UCL summary match")
            home,score,away=map(strip,row);k=(home,away,f"Matchday {n}")
            require(k not in summary,"Duplicate UCL summary pair")
            summary[k]=parse_score(score)
    require(set(summary)==set(out) and all(out[k]["score"]==v for k,v in summary.items()),"UCL box / matchday table disagreement")
    return out,key,src

def summarize(data):
    m=data["matches"]; s=data["summary"]
    s.update(records=len(m),competition_counts=dict(Counter(x["competition"] for x in m)),status_counts=dict(Counter(x["status"] for x in m)),
       focus_counts=dict(Counter(c for x in m for c in x["focus"])), kickoff_known=sum(bool(x.get("kickoff_utc")) for x in m),
       halftime_known=sum(x["score"].get("ht") is not None for x in m),penalties_known=sum(x["score"].get("penalties") is not None for x in m))
    notes=data["coverage_notes"]
    notes[0]=f'All {sum(x["competition"]=="premier-league" for x in m)} PL pairs and {sum(x["competition"]=="premier-league" and x["status"]=="finished" for x in m)} published completed scores; club-sourced City/United dates take precedence over provisional OpenFootball schedules.'
    notes[1]=f'UCL qualifying rounds and league phase: {sum(x["competition"]=="champions-league" for x in m)} documented matches, {sum(x["competition"]=="champions-league" and x["status"]=="finished" for x in m)} confirmed results; future knockout opponents only when drawn.'

def refresh(data,overlay,raw=None,official=(),now=None):
    now=now or datetime.now(timezone.utc)
    require(now.tzinfo is not None,"Refresh needs timezone-aware current time")
    original=copy.deepcopy(data); data=copy.deepcopy(data); changes=[]
    matches=data["matches"]; sources=data["sources"]; protected=overlay["matches"]; ids={m["id"]:m for m in matches}
    def record(m,field,value,sid,src):
        if m[field]==value:return
        before=copy.deepcopy(m[field]);m[field]=value;changes.append({"id":m["id"],"field":field,"before":before,"after":value,"source":sid})
        sources.setdefault(sid,src)
        if sid not in m["source_ids"]:m["source_ids"].append(sid)
    def scored(m,ft,ht,sid,src):
        if ft is None:return
        pair(ft)
        require(m["score"]["ft"] is None or m["score"]["ft"]==ft,f"Final-score conflict {m['id']}: {m['score']['ft']} versus {ft}")
        if ht is not None:
            pair(ht);require(all(h<=f for h,f in zip(ht,ft)),"Half time exceeds final")
            require(m["score"]["ht"] is None or m["score"]["ht"]==ht,f"Half-time conflict {m['id']}")
        if m["score"]["ft"] is None:
            require(m["id"] not in protected,"Cannot fill score for manually archived match")
            kickoff=m.get("kickoff_utc")
            if kickoff:require(datetime.fromisoformat(kickoff.replace("Z","+00:00"))+timedelta(minutes=90)<=now,f"Result before plausible final whistle: {m['id']}")
            else: require(checked_date(m["date"])<now.astimezone(ZoneInfo(m["source_timezone"] or "Europe/London")).date(),f"Unknown kickoff; cannot accept same-day score {m['id']}")
            value=copy.deepcopy(m["score"]);value["ft"]=ft
            record(m,"score",value,sid,src);m["provenance"]["score"]=sid
            record(m,"status","finished",sid,src)
        if ht is not None and m["score"]["ht"] is None and m["id"] not in protected:
            value=copy.deepcopy(m["score"]);value["ht"]=ht
            record(m,"score",value,sid,src);m["provenance"]["halftime"]=sid
    def kickoff(m,d,t,z,sid,src,*,explicit=False):
        checked_date(d);checked_time(t); u=utc_kickoff(d,t,z)
        if m["status"]=="finished" or m["id"] in protected:
            if explicit: require(m["date"]==d and (t is None or u==m["kickoff_utc"]),f"Cannot revise completed/archive fixture {m['id']}")
            return
        # A blank/time-unknown source must not erase a known kickoff. A verified
        # reschedule with a new date but unannounced time may deliberately null it.
        if t is None and d==m["date"] and not explicit:return
        if d==m["date"] and u==m["kickoff_utc"]:return
        for field,value in (("date",d),("kickoff_utc",u),("source_time",t),("source_timezone",z)):
            record(m,field,value,sid,src)
        if any(c["id"]==m["id"] and c["field"] in ("date","kickoff_utc","source_time","source_timezone") for c in changes):
            m["provenance"]["fixture"]=sid;m["provenance"]["kickoff"]=sid if u else None
    if raw is not None:
        require(set(raw)==set(SOURCES),"Incomplete source batch")
        pl,pid,ps=parse_openfootball(raw["pl"],sources);wiki,wid,ws=parse_pl_matrix(raw["pl-wiki"],sources);ucl,uid,us=parse_ucl(raw["ucl"],sources)
        pairs={(m["home"],m["away"]):m for m in matches if m["competition"]=="premier-league"}
        require(set(pl)==set(wiki)==set(pairs),"EPL club pair mapping mismatch")
        for k,m in pairs.items():
            ob=pl[k];ft=(ob.get("score") or {}).get("ft");ht=(ob.get("score") or {}).get("ht")
            require(ob["round"]==m["round"],f"OpenFootball round conflict {m['id']}")
            require(not(ft is not None and wiki[k] is not None and ft!=wiki[k]),f"OpenFootball / Wikimedia disagreement {m['id']}")
            # The Manchester club fixtures already reconcile club-reported
            # reschedules; a provisional league grid must never override them.
            if not m["focus"] and (m["provenance"].get("kickoff")=="pl" or str(m["provenance"].get("kickoff","")).startswith("pl-refresh-")):
                if ob.get("time") is not None:kickoff(m,ob["date"],ob["time"],"Europe/London",pid,ps)
            if wiki[k] is not None:scored(m,wiki[k],None,wid,ws)
            if ft is not None:scored(m,ft,ht,pid,ps)
        existing={(m["home"],m["away"],m["round"]):m for m in matches if m["competition"]=="champions-league" and re.fullmatch(r"Matchday [1-8]",m["round"])}
        require(set(existing)==set(ucl),"UCL team / round mapping mismatch")
        for k,m in existing.items():
            o=ucl[k]
            if o["time"] is not None:kickoff(m,o["date"],o["time"],"Europe/Paris",uid,us)
            scored(m,o["score"],None,uid,us)
    for o in official:
        # This input must have been independently reviewed against an official
        # club/competition report. It is never scraped or obtained from model guesses.
        ident=o["id"];host=urlsplit(o["source_url"]).hostname or ""
        require(urlsplit(o["source_url"]).scheme=="https" and any(host==h or host.endswith("."+h) for h in OFFICIAL_HOSTS),"Official evidence URL outside approved domains")
        require(isinstance(o.get("source_name"),str) and 0<len(o["source_name"])<=100,"Missing official source name")
        require(not urlsplit(o["source_url"]).username and not urlsplit(o["source_url"]).password,"Credentials in evidence URL")
        sid="official-"+hashlib.sha256(o["source_url"].encode()).hexdigest()[:14]
        src={"name":o["source_name"],"url":o["source_url"],"revision_url":None,"license":"Independent factual observation; source rights retained","license_url":o["source_url"]}
        if ident not in ids:
            # Only independently verified future draws, and already localized teams.
            require(o.get("status")=="scheduled" and o.get("competition") in COMPETITIONS-{"premier-league"} and o.get("round"),"New fixture requires a verified cup/friendly draw")
            club={c["id"]:c["name"] for c in data["clubs"]};home=o["home_id"];away=o["away_id"]
            require(home in club and away in club and home!=away,"New club needs reviewed localization")
            require(re.fullmatch(r"[a-z0-9-]{8,180}",ident) and ident.startswith(o["competition"]+"-"+home+"-"+away), "New match ID must use canonical competition and team IDs")
            require(not any(x["competition"]==o["competition"] and x["home_id"]==home and x["away_id"]==away and x["round"]==o["round"] for x in matches),"Duplicate official fixture")
            focus=[c for c in ("manchester-city","manchester-united") if c in (home,away)]
            require(focus or o["competition"]=="champions-league","Outside current club/competition scope")
            require(o["competition"]!="champions-league" or not re.fullmatch(r"Matchday [1-8]",o["round"]),"Cannot add already complete league phase")
            d=o["date"];t=o.get("time");z=o.get("timezone","Europe/London");u=utc_kickoff(d,t,z)
            require(checked_date(d)>=now.astimezone(ZoneInfo(z)).date(),"New drawn fixture is historical")
            m={"id":ident,"competition":o["competition"],"season":data["season"],"round":o["round"],"date":d,"kickoff_utc":u,"source_time":t,"source_timezone":z,"home":club[home],"away":club[away],"home_id":home,"away_id":away,"neutral":o.get("neutral"),"status":"scheduled","score":{"ht":None,"ft":None,"penalties":None,"extra_time":None},"lineups":{"home":None,"away":None},"formation":{"home":None,"away":None},"statistics":{"shots":None,"shots_on_target":None,"corners":None},"source_ids":[sid],"provenance":{"fixture":sid,"kickoff":sid if u else None,"score":None,"halftime":None,"penalties":None,"lineups":None,"formation":None,"statistics":None},"reference_url":o["source_url"],"focus":focus}
            matches.append(m);ids[ident]=m;sources.setdefault(sid,src)
            changes.append({"id":ident,"field":"new_fixture","before":None,"after":m,"source":sid})
            continue
        m=ids[ident];require((o["home_id"],o["away_id"],o["competition"])==(m["home_id"],m["away_id"],m["competition"]),"Official fixture identity mismatch")
        if "date" in o:kickoff(m,o["date"],o.get("time"),o.get("timezone",m["source_timezone"]),sid,src,explicit=True)
        status=o.get("status")
        require(status in (None,"finished","scheduled","postponed"),"Invalid official status")
        if status=="finished":
            require(o.get("ft") is not None,"Finished official observation needs score")
            scored(m,o["ft"],o.get("ht"),sid,src)
        elif status in ("scheduled","postponed"):
            require(m["status"]!="finished" and m["id"] not in protected,"Cannot change completed/archived fixture")
            record(m,"status",status,sid,src)
        require(not(o.get("ft") is not None and status!="finished"),"Score needs finished status")
        if m["id"] not in protected and m.get("reference_url") is None:record(m,"reference_url",o["source_url"],sid,src)
        # Exact linked official support even if the licensed matrix supplied score first.
        if sid not in m["source_ids"] and any(c["id"]==ident for c in changes):
            m["source_ids"].append(sid);sources.setdefault(sid,src)
    # Never mutate manually researched entries or existing non-null scores.
    for old,new in zip(original["matches"],matches):
        require(old["id"]==new["id"] and old["home_id"]==new["home_id"] and old["away_id"]==new["away_id"],"Unexpected fixture identity change")
        if old["id"] in protected: require(new==old,f"Manually archived fixture changed: {old['id']}")
        for k,v in old["score"].items():
            if v is not None:require(new["score"][k]==v,f"Lost existing score: {old['id']}")
        for k in ("lineups","formation","statistics"):require(old[k]==new[k],f"Non-fixture record changed: {old['id']}")
    if changes:
        if any(c["field"] in ("date","kickoff_utc","new_fixture") for c in changes):
            data["matches"].sort(key=lambda m:(m["date"],m.get("kickoff_utc") or m["date"]))
        summarize(data);data["snapshot_utc"]=now.isoformat()
    return data,changes

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    mode=ap.add_mutually_exclusive_group(required=True);mode.add_argument("--fetch",action="store_true");mode.add_argument("--source-dir",type=Path,help="Captured pl.json, pl-wiki.html, ucl.html");mode.add_argument("--official-only",action="store_true")
    ap.add_argument("--official",type=Path,help="JSON array of independently verified official observations");ap.add_argument("--write",action="store_true");ap.add_argument("--fixtures",type=Path,default=FIXTURES);ap.add_argument("--details",type=Path,default=DETAILS)
    args=ap.parse_args()
    try:
        data=json.loads(args.fixtures.read_text());overlay=json.loads(args.details.read_text())
        raw=read_sources() if args.fetch else ({k:(args.source_dir/(k+(".json" if k=="pl" else ".html"))).read_bytes() for k in SOURCES} if args.source_dir else None)
        official=json.loads(args.official.read_text()) if args.official else []
        require(isinstance(official,list),"Official evidence must be an array")
        new,changes=refresh(data,overlay,raw,official)
        print(json.dumps({"checked_utc":datetime.now(timezone.utc).isoformat(),"changes":changes},ensure_ascii=False,indent=2))
        if changes and args.write:
            tmp=args.fixtures.with_suffix(".tmp")
            tmp.write_text(json.dumps(new,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8");tmp.replace(args.fixtures)
    except Exception as exc:
        print(f"Refresh rejected; existing data retained: {exc}",file=sys.stderr);return 1
    return 0
if __name__=="__main__":raise SystemExit(main())
