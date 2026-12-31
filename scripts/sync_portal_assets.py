"""Update only the portal's known public entry asset URLs from their bytes.

New deployments naturally get new cache keys; unchanged files retain reuse.
No cache purge, redirect, DNS or Worker settings are needed.
"""
from pathlib import Path
from hashlib import sha256
import argparse,re
ROOT=Path(__file__).resolve().parents[1]
PORTAL=ROOT/'index.html'
HOME_EDITIONS=(PORTAL,ROOT/'zh/index.html')
ASSETS=('home/home.css','lab/shared.css','home/home.js')

def render(text):
    for file in ASSETS:
        version=sha256((ROOT/file).read_bytes()).hexdigest()[:12]
        pattern=r'((?:href|src)="/'+re.escape(file)+r')(?:\?v=[^"]*)?"'
        text,count=re.subn(pattern,lambda m:m.group(1)+'?v='+version+'"',text)
        if count!=1:raise ValueError(f'Expected exactly one entry reference to {file}; got {count}')
    return text

def embed_atmosphere(text):
    # The home atmosphere must be delivered atomically with its markup.
    # An older cached CSS file can otherwise turn the 1983px artwork into
    # a normal block above the hero, even though the HTML is up to date.
    css=(ROOT/'home/nightfall.css').read_text().rstrip()
    js=(ROOT/'home/nightfall.js').read_text().rstrip()
    if '</style' in css.lower() or '</script' in js.lower():
        raise ValueError('Unsafe closing tag in atmosphere source')
    block=('<style id="nightfall-style">\n'+css+'\n</style>\n'
           '<script id="nightfall-script">\n'
           "document.addEventListener('DOMContentLoaded', () => {\n"+js+'\n}, {once:true});\n</script>')
    pattern=(r'<style id="nightfall-style">.*?</script>|'
             r'<link rel="stylesheet" href="/home/nightfall\.css[^"]*">\s*'
             r'<script defer src="/home/nightfall\.js[^"]*"></script>')
    text,count=re.subn(pattern,lambda _:block,text,flags=re.S)
    if count!=1:raise ValueError(f'Expected exactly one atmosphere bundle; got {count}')
    return text

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--check',action='store_true');args=cli.parse_args()
    for portal in HOME_EDITIONS:
        old=portal.read_text()
        new=embed_atmosphere(render(old))
        if old!=new:
            if args.check:raise SystemExit(f'{portal.relative_to(ROOT)} assets stale; run python scripts/sync_portal_assets.py')
            portal.write_text(new)
    print('Both homepage editions bundle their matching atmosphere CSS/JS and fingerprint shared entry assets.')
