"""Keep the two native Matchday editions in sync with reviewed public snapshots.

Do not run a live scrape from this builder. Update normalized fixtures.json and
match-details.json only after checking each field's source and reuse conditions.
Run python scripts/build_matchday.py --check in validation.
"""
from __future__ import annotations
from pathlib import Path
import argparse,json,re
ROOT=Path(__file__).resolve().parents[1]/"matchday"
def compact(path:Path)->str:
    # Escaping '<' keeps supplied facts from ending an HTML script element.
    return json.dumps(json.loads(path.read_text(encoding="utf-8")),ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
def normalize(text:str)->str:
    for element,filename in (("dataset","fixtures.json"),("detail-overlay","match-details.json")):
        pattern=rf'(<script id="{element}" type="application/json">).*?(</script>)'
        text,n=re.subn(pattern,lambda m:m[1]+compact(ROOT/filename)+m[2],text,flags=re.S)
        if n!=1:raise ValueError(f"Expected exactly one {element}; found {n}")
    return text
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--check",action="store_true");args=ap.parse_args()
    data=json.loads((ROOT/"fixtures.json").read_text())
    matches=data["matches"]; ids=[m["id"] for m in matches]
    assert len(ids)==len(set(ids)) and all(m["home_id"]!=m["away_id"] for m in matches)
    assert all(m.get("source_ids") and set(m["source_ids"]).issubset(data["sources"]) for m in matches) if isinstance(data["sources"],dict) else True
    for p in (ROOT/"index.html",ROOT/"zh/index.html"):
        s=p.read_text(encoding="utf-8");out=normalize(s)
        if args.check:assert out==s,f"Matchday edition drift: {p}"
        else:p.write_text(out,encoding="utf-8")
    print(f"Matchday: {len(ids)} unique reviewed fixtures, both native editions synchronized.")
if __name__=="__main__":main()
