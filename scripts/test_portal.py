from pathlib import Path
Path("/tmp/portal-views").mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
from pathlib import Path
from PIL import Image
import mimetypes
errors=set()
def serve(r):
 u=urlparse(r.request.url)
 f=u.path
 if u.hostname.split('.')[0] in ('projects','explore') and f in ('/','/zh/'):f='/'+u.hostname.split('.')[0]+f
 if f.endswith('/'):f+='index.html'
 p=Path(f.lstrip('/'))
 if not p.is_file():
  errors.add(str(p));return r.abort()
 r.fulfill(path=str(p),content_type='application/atom+xml' if f=='/atom.xml' else mimetypes.guess_type(f)[0])
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 t=b.new_page(locale='zh-CN',reduced_motion='reduce')
 t.route('**/*',serve)
 t.on('pageerror',lambda e:errors.add(str(e)))
 for key in ['www','projects','explore','about']:
  url='https://'+('www' if key=='about' else key)+'.light-year.space/'
  for lang in ('','zh/'):
   t.goto(url+lang+('about/' if key=='about' else ''))
   t.evaluate('document.fonts.ready')
   print(t.url,t.evaluate('document.documentElement.lang'),t.locator('h1').inner_text(),flush=True)
   for w in [390,1440,360,430,768,1024,1920]:
    t.set_viewport_size(dict(width=w,height=850))
    if t.evaluate('document.documentElement.scrollWidth>innerWidth'):errors.add((key,lang,w))
    if w in (390,1440):
     p='/tmp/portal-views/'+key+str(w)+lang.strip('/')+'.png'
     t.screenshot(path=p,full_page=True)
     i=Image.open(p);i.thumbnail((670 if w>500 else 260,1720));i.save(p)
   if key=='www':
    t.set_viewport_size(dict(width=390,height=850))
    t.locator('#open-search').click(timeout=1500)
    for q in ['万国图志','Lost Land','浮生录']:
     t.fill('#query',q);print(q,t.locator('#matches a').count(),end=' ')
     assert t.locator("#matches a").count()>0,q
    t.keyboard.press('Escape')
    t.locator('#menu-toggle').click()
    print('menu',t.locator('#navigation').is_visible())
    assert t.locator('#navigation').is_visible()
    t.locator('#menu-toggle').click()
   t.locator('#language,#blog-language').click(timeout=2000)
   print('switch',t.url,flush=True)
 print('errors',errors)
 assert not errors,errors
