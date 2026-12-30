"""Viewport audit of the public reading and navigation layouts.
No external assets; no stored progress or account state. Set DESIGN_BASE for optional before captures.
"""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PAGES={
 'portal':('/', '#explore'), 'about':('/about/', '.about-copy'),
 'explore':('/explore/', '.destination'), 'projects':('/projects/', '.landing-section'),
 'journal':('/blog/', '.journal-listing'), 'chronicle':('/blog/fusheng/', '.volume-shelf'),
 'observations':('/blog/observations/', '.journal-listing'),
 'catalogue':('/learn/', '.available-courses .featured, #courses .featured'),
 'japanese':('/learn/japanese/', '.jp-directory-card'), 'english':('/learn/english/', '.en-directory-card'),
 'nonlife':('/learn/non-life/', '.unit-card'), 'space':('/universe/', '.atlas-tile'),
 'history':('/epoch/', '.epoch-era-tile'), 'career':('/career/', '.path'),
 'orrery':('/orrery/', '.sky-panel'), 'harbor':('/harbor/', '.port-scene'), 'postcards':('/postcards/', 'main')
}
FOCUS={'catalogue','japanese','english','history','space','career'}
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
@contextmanager
def serve(folder):
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(folder)))
 server.daemon_threads=True
 Thread(target=server.serve_forever,daemon=True).start()
 try:yield 'http://127.0.0.1:'+str(server.server_port)
 finally:server.shutdown();server.server_close()
def inspect(browser,folder,kind,out):
 rows={}
 with serve(folder) as origin:
  for width,height in ((390,844),(820,900),(1440,900)):
   page=browser.new_page(locale='zh-CN',viewport={'width':width,'height':height},reduced_motion='reduce')
   for name,(path,selector) in PAGES.items():
    if kind=='before' and name not in FOCUS:continue
    response=page.goto(origin+path,wait_until='load');assert response.ok,(kind,name,response.status)
    page.evaluate('document.fonts.ready')
    if kind=='before' and name=='space' and page.locator(selector).count()==0:selector='.stats'
    if kind=='before' and name=='history' and page.locator(selector).count()==0:selector='.filters'
    if kind=='before' and name=='japanese' and page.locator(selector).count()==0:selector='.kana-controls'
    if kind=='before' and name=='english' and page.locator(selector).count()==0:selector='.lesson'
    y=round(page.locator(selector).first.bounding_box()['y'])
    rows[f'{width}/{name}']=y
    if kind=='after':
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,width,'horizontal overflow')
     if name in FOCUS:
      assert page.locator('.site-header .brand' if name=='space' else '.ly-brand').is_visible()
      assert page.locator('body').evaluate("e=>getComputedStyle(e).getPropertyValue('--ly-night').trim()")=='#080e1d'
      assert page.locator('header button').bounding_box()['height']>=43,(name,width,'touch target')
      assert y<height,(name,width,'first useful content below viewport',y)
    if out and name in FOCUS:
     page.screenshot(path=str(out/f'{kind}-{name}-{width}.png'),animations='disabled')
   page.close()
 return rows
if __name__=='__main__':
 out=Path(os.environ['DESIGN_SHOTS']) if os.environ.get('DESIGN_SHOTS') else None
 if out:out.mkdir(parents=True,exist_ok=True)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('DESIGN_CHROME') or None)
  results={}
  if os.environ.get('DESIGN_BASE'):results['before']=inspect(browser,Path(os.environ['DESIGN_BASE']),'before',out)
  results['after']=inspect(browser,ROOT,'after',out);browser.close()
 print(json.dumps(results,indent=1))
 if out:(out/'measurements.json').write_text(json.dumps(results,indent=1)+'\n')
