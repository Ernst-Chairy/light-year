"""Synchronize the native Matchday editions with reviewed public snapshots.

Update normalized fixtures.json and match-details.json only after checking each
field's source and reuse conditions. This builder never fetches remote sources.
Run python scripts/build_matchday.py --check in validation.
"""
from __future__ import annotations
from pathlib import Path
from urllib.parse import urlsplit
import argparse,hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]/"matchday"
SITE="https://explore.light-year.space/matchday/"
LANG_ROOMS=["","calendar","season","archive","city","united"]
def compact(data)->str:
    return json.dumps(data,ensure_ascii=False,separators=(",",":"))
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--check",action="store_true");args=ap.parse_args()
    data=json.loads((ROOT/"fixtures.json").read_text(encoding="utf-8"))
    overlay=json.loads((ROOT/"match-details.json").read_text(encoding="utf-8"))
    matches=data["matches"]; ids=[m["id"] for m in matches]
    assert len(ids)==len(set(ids)) and all(m["home_id"]!=m["away_id"] for m in matches)
    assert all(m.get("source_ids") and set(m["source_ids"]).issubset(data["sources"]) for m in matches)
    # The separately researched factual overlay is deliberately partial. Verify
    # provenance and internal arithmetic, not completeness of unknown fields.
    fixture_by_id={m["id"]:m for m in matches}
    for match_id, detail in overlay["matches"].items():
        match=fixture_by_id[match_id]
        assert match["status"]=="finished", (match_id,"details for unplayed fixture")
        assert detail.get("date",match["date"])==match["date"], (match_id,"date mismatch")
        assert detail.get("full_time",match["score"]["ft"])==match["score"]["ft"], (match_id,"score mismatch")
        for side, lineup in (detail.get("lineups") or {}).items():
            if lineup is not None:
                names=[p.get("name") if isinstance(p,dict) else p for p in lineup]
                assert len(names)==len(set(names))==11 and all(names), (match_id,side,"invalid starting XI")
        for metric, values in (detail.get("statistics") or {}).items():
            if values is not None:
                assert isinstance(values,list) and len(values)==2 and all(v is None or isinstance(v,(int,float)) and v>=0 for v in values), (match_id,metric,"invalid paired statistics")
        stats=detail.get("statistics") or {}
        if all(isinstance(stats.get(k),list) and all(isinstance(v,(int,float)) for v in stats[k]) for k in ("shots","shots_on_target")):
            assert all(total>=target for total,target in zip(stats["shots"],stats["shots_on_target"])), (match_id,"shot total below on target")
        if isinstance(stats.get("possession"),list) and all(isinstance(v,(int,float)) for v in stats["possession"]):
            assert abs(sum(stats["possession"])-100)<=1, (match_id,"possession sum")
        if detail.get("half_time") is not None:
            assert len(detail["half_time"])==2 and all(0<=h<=f for h,f in zip(detail["half_time"],match["score"]["ft"])), (match_id,"invalid half-time")
            assert detail.get("half_time_method","derived") in ("reported","derived"), (match_id,"half-time provenance")
        if detail.get("goalless_verified") is not None:
            assert detail["goalless_verified"] is True and detail.get("events")==[] and match["score"]["ft"]==[0,0] and detail.get("half_time")==[0,0] and detail.get("half_time_method")=="reported" and isinstance(detail.get("events_source"),str) and urlsplit(detail["events_source"]).scheme=="https", (match_id,"invalid verified goalless chronology")
        events=detail.get("events") or []
        if events and all(event.get("side") in ("home","away") for event in events):
            assert [sum(event["side"]==side for event in events) for side in ("home","away")]==match["score"]["ft"], (match_id,"goal count mismatch")
            if detail.get("half_time") is not None:
                # These complete goal timelines use the base minute for half-time
                # accounting (45+N is first-half; all shootout kicks excluded).
                minute=lambda e:int(str(e["minute"]).split("+",1)[0])
                assert [sum(event["side"]==side and minute(event)<=45 for event in events) for side in ("home","away")]==detail["half_time"], (match_id,"half-time chronology mismatch")
        for key in ("report","stats_source","lineups_source","formation_source","events_source","half_time_source"):
            source=detail.get(key)
            if isinstance(source,str):assert urlsplit(source).scheme=="https" and urlsplit(source).hostname, (match_id,key,"invalid source")
        for key in ("stat_sources","statistics_sources"):
            for source in (detail.get(key) or {}).values():
                if isinstance(source,str):assert urlsplit(source).scheme=="https" and urlsplit(source).hostname, (match_id,key,"invalid field source")
    # Remote fan/editorial crest references are limited to exact known club IDs
    # and the documented logo image provider; do not copy marks into the repo.
    fixture_clubs={m["home_id"] for m in matches}|{m["away_id"] for m in matches}
    for club, crest in (overlay.get("crests") or {}).items():
        assert club in fixture_clubs, (club,"unknown crest club")
        image=urlsplit(crest["image_url"]); source=urlsplit(crest["source_url"])
        assert image.scheme==source.scheme=="https" and image.hostname=="assets.football-logos.cc" and source.hostname=="football-logos.cc", (club,"unexpected crest source")
        assert not image.username and not image.password and not source.username and not source.password, (club,"unexpected credential")
    js=f"window.MATCHDAY_DATA={compact(data)};\nwindow.MATCHDAY_OVERLAY={compact(overlay)};\n"
    # Chinese display names are separate localization, not a change to source facts.
    translation=(ROOT/"club-names.zh-CN.js").read_text(encoding="utf-8").strip()
    prefix="window.MATCHDAY_CLUB_NAMES_ZH="
    assert translation.startswith(prefix) and translation.endswith(";"), "Invalid localization module format"
    names=json.loads(translation[len(prefix):-1])
    all_clubs={m["home_id"] for m in matches}|{m["away_id"] for m in matches}
    assert set(names)==all_clubs, "Every snapshot club ID needs an exact display name"
    assert all(isinstance(v,str) and re.search(r"[\u3400-\u9fff]",v) for v in names.values()), "Chinese display labels must contain Han characters"
    records=ROOT/"records.js"
    if args.check:assert records.read_text(encoding="utf-8")==js,"Matchday shared data drift."
    else:records.write_text(js,encoding="utf-8")
    assets={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()[:12]
            for name in ("style.css","records.js","app.js","club-names.zh-CN.js")}
    for lang in ("","zh/"):
        for room in LANG_ROOMS:
            route=(room+"/") if room else ""
            p=ROOT/lang/route/"index.html";s=p.read_text(encoding="utf-8")
            assert f'<html lang="{"zh-Hans" if lang else "en"}">' in s,p
            assert f'<link rel="canonical" href="{SITE+lang+route}">' in s,p
            result=s
            for name,version in assets.items():
                pattern=r'((?:src|href)="(?:\.\.?/)*'+re.escape(name)+r')(?:\?v=[a-f0-9]+)?(")'
                result,count=re.subn(pattern,lambda match: match[1]+"?v="+version+match[2],result)
                assert count==1,(p,name)
            # Keep the shared interactive header assets versioned in all native editions.
            for nav_path in ("home/poetic-navigation.css","home/poetic-navigation.js","lab/poetic-interactions.css"):
                nav_version=hashlib.sha256((ROOT.parent/nav_path).read_bytes()).hexdigest()[:12]
                pattern=r'((?:href|src)="/'+re.escape(nav_path)+r')(?:\?v=[a-f0-9]+)?(")'
                result,count=re.subn(pattern,lambda m:m[1]+"?v="+nav_version+m[2],result)
                assert count==1,(p,nav_path)
            if args.check: assert s==result,(p,"stale resource version")
            elif result!=s:p.write_text(result,encoding="utf-8")
    print(f"Matchday: {len(ids)} unique reviewed fixtures, shared data and twelve native pages synchronized.")
if __name__=="__main__":main()
