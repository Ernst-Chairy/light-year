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
PROJECT_EDITIONS=(ROOT/'projects/index.html',ROOT/'projects/zh/index.html')
EXPLORE_EDITIONS=(ROOT/'explore/index.html',ROOT/'explore/zh/index.html')
ABOUT_EDITIONS=(ROOT/'about/index.html',ROOT/'zh/about/index.html')
ASSETS=('home/home.css','lab/shared.css','home/home.js')

def render(text):
    for file in ASSETS:
        version=sha256((ROOT/file).read_bytes()).hexdigest()[:12]
        pattern=r'((?:href|src)="/'+re.escape(file)+r')(?:\?v=[^"]*)?"'
        text,count=re.subn(pattern,lambda m:m.group(1)+'?v='+version+'"',text)
        if count!=1:raise ValueError(f'Expected exactly one entry reference to {file}; got {count}')
    return text

def embed_scroll_painting(text, edition):
    # Native picture selection requests one orientation-specific painting.
    portrait='home/art/night-scroll.webp'
    wide=f'home/art/{edition}-scroll-wide.webp'
    version=lambda file: sha256((ROOT/file).read_bytes()).hexdigest()[:12]
    block=(f'<div id="night-backdrop" aria-hidden="true"><picture>'
           f'<source media="(orientation: landscape)" srcset="/{wide}?v={version(wide)}" width="1672" height="941">'
           f'<img src="/{portrait}?v={version(portrait)}" width="793" height="1983" alt="" decoding="async">'
           f'</picture></div>')
    text,count=re.subn(r'<div id="night-backdrop" aria-hidden="true">.*?</div>',lambda _:block,text,flags=re.S)
    if count!=1:raise ValueError(f'Expected one scroll painting; got {count}')
    return text

def embed_atmosphere(text):
    # The home atmosphere must be delivered atomically with its markup.
    # An older cached CSS file can otherwise turn the 1983px artwork into
    # a normal block above the hero, even though the HTML is up to date.
    css=(ROOT/'home/nightfall.css').read_text().rstrip()+'\n'+(ROOT/'home/exhibit-palette.css').read_text().rstrip()+'\n'+(ROOT/'home/home-exhibit-light.css').read_text().rstrip()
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

def embed_project_gallery(text):
    # The gallery uses the exact approved home background layers and effects,
    # generated from the same source rather than maintaining a divergent copy.
    shared_css=(ROOT/'home/nightfall.css').read_text()
    layers=shared_css[shared_css.index('/* Approved original star-scroll painting.'):shared_css.index('[data-edition="home"] :is(.section-head')]
    spark=shared_css[shared_css.index('/* Touch and pointer feedback'):].rstrip()
    css=(ROOT/'home/exhibit-palette.css').read_text().rstrip()+'\n'+(ROOT/'home/projects-gallery.css').read_text().rstrip()+'\n'+(layers+spark).replace('[data-edition="home"]','[data-edition="projects"]')
    css+='\n@media(prefers-reduced-motion:reduce){[data-edition="projects"] #night-backdrop img{will-change:auto}}'
    shared_js=(ROOT/'home/nightfall.js').read_text()
    motion=shared_js[shared_js.index('  const reduced = matchMedia'):shared_js.index('  const fine = matchMedia')]
    canvas=shared_js[shared_js.index('  // A continuous, independent star layer'):].rstrip()
    js="(() => {\n  'use strict';\n"+motion+(ROOT/'home/projects-gallery.js').read_text()+canvas
    if '</style' in css.lower() or '</script' in js.lower():raise ValueError('Unsafe closing tag')
    block=('<style id="project-gallery-style">\n'+css+'\n</style>\n<script id="project-gallery-script">\n'
           "document.addEventListener('DOMContentLoaded', () => {\n"+js+"\n}, {once:true});\n</script>")
    pattern=r'<style id="project-gallery-style">.*?</script>|<link rel="stylesheet" href="/home/museum\.css[^"]*">'
    text,count=re.subn(pattern,lambda _:block,text,flags=re.S)
    if count!=1:raise ValueError(f'Expected one project exhibition bundle; got {count}')
    return text

def embed_explore_walk(text):
    # Reuse the original painting and proven touch/meteor engine atomically.
    shared_css=(ROOT/'home/nightfall.css').read_text()
    layers=shared_css[shared_css.index('/* Approved original star-scroll painting.'):shared_css.index('[data-edition="home"] :is(.section-head')]
    spark=shared_css[shared_css.index('/* Touch and pointer feedback'):].rstrip()
    showers=shared_css[shared_css.index('/* Two independent showers'):shared_css.index('[data-edition="home"] main>.section')]
    css=(ROOT/'home/explore-walk.css').read_text().rstrip()+'\n'+(layers+spark+showers.replace('.sky','.walk-sky')).replace('[data-edition="home"]','[data-edition="explore"]')
    shared_js=(ROOT/'home/nightfall.js').read_text()
    motion=shared_js[shared_js.index('  const reduced = matchMedia'):shared_js.index('  const fine = matchMedia')]
    canvas=shared_js[shared_js.index('  // A continuous, independent star layer'):].rstrip()
    js="(() => {\n  'use strict';\n"+motion+(ROOT/'home/explore-walk.js').read_text()+canvas
    if '</style' in css.lower() or '</script' in js.lower():raise ValueError('Unsafe closing tag')
    block=('<style id="explore-walk-style">\n'+css+'\n</style>\n<script id="explore-walk-script">\n'
           "document.addEventListener('DOMContentLoaded', () => {\n"+js+"\n}, {once:true});\n</script>")
    text,count=re.subn(r'<style id="explore-walk-style">.*?</script>',lambda _:block,text,flags=re.S)
    if count!=1:raise ValueError(f'Expected one exploration bundle; got {count}')
    return text

def embed_about_room(text):
    # The personal folio uses the exact Home starfield, with its own content.
    # The matching style and shared engine travel together in both editions.
    css=(ROOT/'about/about.css').read_text(encoding='utf-8').rstrip()
    if '</style' in css.lower():raise ValueError('Unsafe closing tag in About source')
    block='<style id="about-room-style">\n'+css+'\n</style>'
    if '<style id="about-room-style">' not in text:
        text,count=re.subn(r'<link rel="stylesheet" href="/about/about\.css[^"]*">','',text)
        if count!=1:raise ValueError(f'Expected one About stylesheet; got {count}')
        return text.replace('</head>',block+'\n</head>',1)
    text,count=re.subn(r'<style id="about-room-style">.*?</style>',lambda _:block,text,flags=re.S)
    if count!=1:raise ValueError(f'Expected one About room bundle; got {count}')
    shared_css=(ROOT/'home/nightfall.css').read_text()
    # Keep only the shared pointer feedback rules, not other portal styles.
    spark=shared_css[shared_css.index('/* Touch and pointer feedback'):].rstrip().replace('[data-edition="home"]','[data-edition="about"]')
    shared_js=(ROOT/'home/nightfall.js').read_text()
    canvas=shared_js[shared_js.index('  // A continuous, independent star layer'):].rstrip()
    js="(() => {\n  'use strict';\n"+(ROOT/'about/threshold.js').read_text()+canvas
    if '</style' in spark.lower() or '</script' in js.lower():raise ValueError('Unsafe About sky bundle')
    style='<style id="about-spark-style">\n'+spark+'\n</style>'
    script='<script id="about-sky-script">\n'+"document.addEventListener('DOMContentLoaded', () => {\n"+js+"\n}, {once:true});\n</script>"
    text,count=re.subn(r'<style id="about-spark-style">.*?</style>',lambda _:style,text,flags=re.S)
    if count!=1:raise ValueError(f'Expected one About spark style; got {count}')
    text,count=re.subn(r'<script id="about-sky-script">.*?</script>',lambda _:script,text,flags=re.S)
    if count!=1:raise ValueError(f'Expected one About sky script; got {count}')
    return text

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--check',action='store_true');args=cli.parse_args()
    for portal in HOME_EDITIONS:
        old=portal.read_text()
        new=embed_scroll_painting(embed_atmosphere(render(old)), "home")
        if old!=new:
            if args.check:raise SystemExit(f'{portal.relative_to(ROOT)} assets stale; run python scripts/sync_portal_assets.py')
            portal.write_text(new)
    for portal in PROJECT_EDITIONS:
        old=portal.read_text();new=embed_scroll_painting(embed_project_gallery(old), "projects")
        if old!=new:
            if args.check:raise SystemExit(f'{portal.relative_to(ROOT)} gallery stale; run python scripts/sync_portal_assets.py')
            portal.write_text(new)
    for portal in EXPLORE_EDITIONS:
        old=portal.read_text();new=embed_scroll_painting(embed_explore_walk(old), "explore")
        if old!=new:
            if args.check:raise SystemExit(f'{portal.relative_to(ROOT)} walk stale; run python scripts/sync_portal_assets.py')
            portal.write_text(new)
    for portrait in ABOUT_EDITIONS:
        old=portrait.read_text();new=embed_about_room(old)
        if old!=new:
            if args.check:raise SystemExit(f'{portrait.relative_to(ROOT)} About room stale; run python scripts/sync_portal_assets.py')
            portrait.write_text(new)
    print('Home, Projects, Explore and About share matched page-specific styles.')
