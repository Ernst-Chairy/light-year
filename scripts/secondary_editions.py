"""Native English and Chinese landing editions, from the existing bilingual copy."""
from pathlib import Path
import re,html,sys
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
HOSTS={'blog':'journal','epoch':'epoch','universe':'universe','learn':'learn','career':'career'}
TITLES={'blog':('The Light-Year Journal','光年手记'),'epoch':('Victoria Epoch','Victoria Epoch'),'universe':('Solar Atlas','太阳系百科'),'learn':('The learning library','学习空间'),'career':('Career Compass','远航')}
def exhibit(source):
    link='<link rel="stylesheet" href="/home/exhibits.css?v='+sha256((ROOT/'home/exhibits.css').read_bytes()).hexdigest()[:12]+'">'
    source=re.sub(r'<link rel="stylesheet" href="/home/exhibits\.css(?:\?v=[^"]*)?">', '', source)
    return source.replace('</head>',link+'</head>',1)
def edition(source,section,zh=False):
    # Keep the native page and reversible labels in the same generated edition.
    source=re.sub(r'<html lang="[^"]+">','<html lang="'+('zh-Hans' if zh and section=='blog' else 'zh-CN' if zh else 'en')+'">',source,count=1)
    def label(m):
        tag,en,visible=m.groups()
        old=re.search(r'data-zh="([^"]*)"',tag)
        cn=old[1] if old else html.escape(html.unescape(visible),quote=True)
        if not old:tag+=' data-zh="'+cn+'"'
        return tag+'>'+html.escape(html.unescape(cn if zh else en),quote=False)
    source=re.sub(r'(<[a-zA-Z][^<>]*?\bdata-en="([^"]*)"[^<>]*)>([^<>]*)',label,source)
    source=re.sub(r'<body([^>]*?)>',lambda m:'<body'+re.sub(r'\sdata-gateway="[^"]*"','',m[1])+f' data-gateway="{section}"'+(' data-edition="native"' if section=='blog' and 'data-edition=' not in m[1] else '')+'>',source,count=1)
    title=TITLES[section][int(zh)]+' · Light-year Space'
    source=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',source,count=1)
    source=re.sub(r'(<button[^>]*id="(?:blog-)?language"[^>]*>)[^<]+',lambda m:re.sub(r'aria-label="[^"]*"', 'aria-label="'+('Switch to English' if zh else '切换为中文')+'"',m[1])+('EN' if zh else '中'),source,count=1)
    # Local assets remain available at the same absolute origin path in either language.
    source=re.sub(r'(href|src)="\./((?:portal|career)\.(?:css|js))"',rf'\1="/{section}/\2"',source)
    source=re.sub(r'<link rel="alternate" hreflang="[^"]+"[^>]*>','',source)
    base=f'https://{HOSTS[section]}.light-year.space/'
    source=re.sub(r'<link rel="canonical"[^>]*>','',source)
    source=re.sub(r'<meta property="og:url" content="[^"]*">',f'<meta property="og:url" content="{base+("zh/" if zh else "")}">',source)
    metadata=f'<link rel="canonical" href="{base+("zh/" if zh else "")}"><link rel="alternate" hreflang="en" href="{base}"><link rel="alternate" hreflang="zh-Hans" href="{base}zh/">'
    source=source.replace('<script defer src="/home/secondary-gateway.js"></script>','')
    source=source.replace('</head>',metadata+'</head>',1)
    script='<script defer src="/home/secondary-gateway.js"></script>'
    if script not in source:source=source.replace('</head>',script+'</head>',1)
    if section=='blog':
        def link(m):
            tag=m[0]
            target=re.search(r'data-'+('zh' if zh else 'en')+r'-href="([^"]*)"',tag)
            return re.sub(r'\bhref="[^"]*"',f'href="{target[1]}"',tag,count=1) if target else tag
        source=re.sub(r'<a\s[^<>]*data-en-href="[^"]+"[^<>]*>',link,source)
        if not zh:source=source.replace('placeholder="标题、正文、日期…"','placeholder="Title, text, date…"')
    source=re.sub(r'href="(https://(?:www\.)?light-year\.space/)(?:zh/)?"',lambda m:'href="'+m[1]+('zh/' if zh else '')+'"',source)
    source=exhibit(source)
    if section=='blog':
        # The two native reading-room editions must use the same palette as
        # their markup, even if an older shared stylesheet remains cached.
        css=(ROOT/'blog/journal-room.css').read_text(encoding='utf-8').rstrip()
        if '</style' in css.lower():
            raise ValueError('Unsafe closing style tag in Journal source')
        source=source.replace('</head>','<style id="journal-room-style">\n'+css+'\n</style></head>',1)
    if section=='universe':
        # Native observatory entrance only; generated inner science pages
        # retain their existing styles, data, controls and route behavior.
        css=(ROOT/'universe/observatory-home.css').read_text(encoding='utf-8').rstrip()
        if '</style' in css.lower():
            raise ValueError('Unsafe closing style tag in Solar Atlas source')
        source=source.replace('<meta name="theme-color" content="#080e1d">','<meta name="theme-color" content="#091a37">',1)
        source=source.replace('</head>','<style id="solar-observatory-style">\n'+css+'\n</style></head>',1)
    if section=='epoch':
        # Only the historical register entrance, not chronicle or dossier readers.
        css=(ROOT/'epoch/illuminated-home.css').read_text(encoding='utf-8').rstrip()
        if '</style' in css.lower():
            raise ValueError('Unsafe closing style tag in Epoch source')
        source=source.replace('<meta name="theme-color" content="#080e1d">','<meta name="theme-color" content="#1e1d31">',1)
        source=source.replace('<meta name="description" content="Victoria Epoch · Victoria Epoch | Victoria Epoch">','<meta name="description" content="Victoria Epoch · Light-year Space">',1)
        source=source.replace('</head>','<style id="epoch-illuminated-style">\n'+css+'\n</style></head>',1)
    if section=='learn':
        # The editable English Learn index is also a generated edition;
        # replace its own style rather than accumulating duplicated copies.
        source=re.sub(r'<style id="learn-library-style">[\s\S]*?</style>','',source,count=1)
        css=(ROOT/'learn/lamplit-library.css').read_text(encoding='utf-8').rstrip()
        if '</style' in css.lower():
            raise ValueError('Unsafe closing style tag in Learning Library source')
        source=source.replace('<meta name="theme-color" content="#080e1d">','<meta name="theme-color" content="#101a34">',1)
        source=source.replace('</head>','<style id="learn-library-style">\n'+css+'\n</style></head>',1)
    if section=='career':
        source=re.sub(r'<style id="career-compass-style">[\s\S]*?</style>','',source,count=1)
        css=(ROOT/'career/compass-home.css').read_text(encoding='utf-8').rstrip()
        if '</style' in css.lower():
            raise ValueError('Unsafe closing style tag in Career Compass source')
        source=source.replace('<meta name="theme-color" content="#080e1d">','<meta name="theme-color" content="#101c38">',1)
        source=source.replace('</head>','<style id="career-compass-style">\n'+css+'\n</style></head>',1)
    return source
if __name__=='__main__':
    for section in ('learn','career'):
        p=ROOT/section/'index.html'
        s=p.read_text()
        for zh in (False,True):
            target=ROOT/section/('zh' if zh else '')/'index.html'
            content=edition(s,section,zh)
            if '--check' in sys.argv:assert target.read_text()==content,target
            else:target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content)
