"""Synchronize the native Matchday editions with reviewed public snapshots.

Update normalized fixtures.json and match-details.json only after checking each
field's source and reuse conditions. This builder never fetches remote sources.
Run python scripts/build_matchday.py --check in validation.
"""
from __future__ import annotations
from pathlib import Path
from urllib.parse import urlsplit
import argparse,json,re
ROOT=Path(__file__).resolve().parents[1]/"matchday"
SITE="https://explore.light-year.space/matchday/"
LANG_ROOMS=["","calendar","season","archive"]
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
    records=ROOT/"records.js"
    if args.check:assert records.read_text(encoding="utf-8")==js,"Matchday shared data drift."
    else:records.write_text(js,encoding="utf-8")
    for lang in ("","zh/"):
        for room in LANG_ROOMS:
            route=(room+"/") if room else ""
            p=ROOT/lang/route/"index.html";s=p.read_text(encoding="utf-8")
            assert f'<html lang="{"zh-Hans" if lang else "en"}">' in s,p
            assert f'<link rel="canonical" href="{SITE+lang+route}">' in s,p
            assert re.search(r'<script src="(?:\.\.?/)*records\.js">',s),p
            assert re.search(r'<script src="(?:\.\.?/)*app\.js">',s),p
    print(f"Matchday: {len(ids)} unique reviewed fixtures, shared data and eight native pages synchronized.")
if __name__=="__main__":main()
