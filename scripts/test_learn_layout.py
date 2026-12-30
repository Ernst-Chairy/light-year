from learn_layout import commercial_shell
from sync_portal_assets import render,PORTAL,ASSETS
from html.parser import HTMLParser
from pathlib import Path
from hashlib import sha256

args=dict(section='example',zh='A & B',en='An "example"',canonical="https://learn.light-year.space/example/",main_classes='shell excel-main',nav=[('/a?x=1&y=2','一','A & B')],footer=[('#main','顶','Top')],body='<p>Authored content</p>',styles=('/learn/example/course.css',),scripts=('/learn/example/course.js',))
text=commercial_shell(**args)
assert '<title>A &amp; B · Light-Year Learn</title>' in text
assert 'data-title-en="An &quot;example&quot;"' in text
assert 'href="/a?x=1&amp;y=2"' in text
assert text.count('id="language"')==1 and text.count('id="main"')==1
assert '<p>Authored content</p>' in text
assert text.index('/learn/portal.css')<text.index('/learn/excel/course.css')<text.index('/learn/example/course.css')<text.index('/home/design.css')
assert text.index('/learn/excel/course.js')<text.index('/learn/example/course.js')
assert render(PORTAL.read_text())==PORTAL.read_text()
for file in ASSETS:assert '?v='+sha256((PORTAL.parent/file).read_bytes()).hexdigest()[:12] in PORTAL.read_text()
print('Shared commercial shell escaping, fixed asset order, accessible controls and deterministic portal cache keys passed.')
