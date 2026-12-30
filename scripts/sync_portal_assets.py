"""Update only the portal's known public entry asset URLs from their bytes.

New deployments naturally get new cache keys; unchanged files retain reuse.
No cache purge, redirect, DNS or Worker settings are needed.
"""
from pathlib import Path
from hashlib import sha256
import argparse,re
ROOT=Path(__file__).resolve().parents[1]
PORTAL=ROOT/'index.html'
ASSETS=('home/home.css','lab/shared.css','home/home.js')

def render(text):
    for file in ASSETS:
        version=sha256((ROOT/file).read_bytes()).hexdigest()[:12]
        pattern=r'((?:href|src)="/'+re.escape(file)+r')(?:\?v=[^"]*)?"'
        text,count=re.subn(pattern,lambda m:m.group(1)+'?v='+version+'"',text)
        if count!=1:raise ValueError(f'Expected exactly one entry reference to {file}; got {count}')
    return text

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--check',action='store_true');args=cli.parse_args()
    old=PORTAL.read_text();new=render(old)
    if old!=new:
        if args.check:raise SystemExit('Portal asset fingerprint is stale; run python scripts/sync_portal_assets.py')
        PORTAL.write_text(new)
    print('Portal links track exact content hashes for three entry assets.')
