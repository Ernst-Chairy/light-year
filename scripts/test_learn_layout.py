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
critical='main {overflow-wrap:anywhere}'
custom=commercial_shell(**args,nav_label='Project & lessons',critical_style=('code-critical',critical))
assert '<nav aria-label="Project &amp; lessons">' in custom
assert '<style id="code-critical">'+critical+'</style>' in custom
assert custom.index('id="code-critical"')<custom.index('/learn/portal.css')
# All six related courses share the document shell while keeping their
# own exact routes, CSS/JS, bilingual navigation and authored main content.
root=Path(__file__).resolve().parents[1]
for course,section,count in [('excel','excel',5),('project-management','project-management',4),('sql','sql',5),('python','python',5),('power-bi','powerbi',5),('market-entry','market-entry',5)]:
    pages=sorted((root/'learn'/course).glob('**/index.html'))
    assert len(pages)==count,(course,len(pages))
    for page in pages:
        markup=page.read_text()
        assert f'data-section="{section}"' in markup and markup.count('id="language"')==1 and markup.count('id="main"')==1,page
        route=page.relative_to(root/'learn').parent.as_posix()+'/'
        assert f'<link rel="canonical" href="https://learn.light-year.space/{route}">' in markup,page
        assert '<meta name="description" content="' in markup,page
        assert markup.index('/learn/portal.css')<markup.index('/learn/excel/course.css')<markup.index('/home/design.css'),page
        assert 'href="#main" data-en="Skip to content"' in markup,page
        assert '<nav aria-label="'+('Project navigation' if course=='market-entry' else 'Course navigation')+'">' in markup,page
        if course=='python':
            assert markup.index('id="python-critical"')<markup.index('/learn/portal.css'),page
        if course=='power-bi':
            assert markup.index('/learn/python/course.css')<markup.index('/learn/power-bi/course.css'),page
assert render(PORTAL.read_text())==PORTAL.read_text()
for file in ASSETS:assert '?v='+sha256((PORTAL.parent/file).read_bytes()).hexdigest()[:12] in PORTAL.read_text()
print('Shared commercial shell escaping, fixed asset order, accessible controls and deterministic portal cache keys passed.')
