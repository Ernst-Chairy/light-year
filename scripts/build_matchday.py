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
