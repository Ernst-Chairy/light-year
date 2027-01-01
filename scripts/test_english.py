"""Check English generation, authored content and precise hierarchy."""
from html.parser import HTMLParser
from html import unescape
from hashlib import sha256
import re
from build_english import pages,OUT,LESSONS,lesson_fragment,fragment
class Inspect(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.h1=0;self.href=[];self.lang=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id'in a:self.ids.append(a['id'])
  if tag=='h1':self.h1+=1
  if 'href'in a:self.href.append(a['href'])
  if a.get('lang')=='en':self.lang.append(tag)
assert len(pages)==9 and len(LESSONS)==5
for slug,(z,n,body) in pages.items():
 t=(OUT/slug/'index.html').read_text();i=Inspect();i.feed(t)
 assert i.h1==1 and len(i.ids)==len(set(i.ids)),slug
 assert body in t
 assert '<script defer src="/learn/english/course.js?v=library-2">' in t
 assert '<link rel="stylesheet" href="/learn/english/course.css?v=library-2">' in t
 assert '<link rel="stylesheet" href="/home/learn-sky.css">' in t
 assert 'https://learn.light-year.space/english/'+(slug+'/' if slug else '') in i.href
 assert ('quiz-progress' in i.ids)==(slug=='practice'),slug
 if slug.startswith('lessons/'):assert lesson_fragment(slug.split('/')[1]) in t and i.lang
root=(OUT/'index.html').read_text();assert root.count('class="en-directory-card"')==3 and 'class="lesson"' not in root and 'quiz-progress' not in root
assert (OUT/'lessons/index.html').read_text().count('class="en-directory-card"')==5
data=(OUT/'lessons/data-brief/index.html').read_text()
assert data.count('<details>')==4 and 'five percentage points' in data and '16.7%' in data
r=Inspect();r.feed(fragment('roadmap'));assert all(h in (OUT/'roadmap/index.html').read_text() for h in r.href)
js=(OUT/'course.js').read_text();assert "'light-year.english.v1'" in js and "location.replace(prefix+target[0]+target[1])" in js
retell=(OUT/'lessons/listen-retell/index.html').read_text()
passages=re.findall(r'<p lang="en" class="retell-transcript">(.*?)</p>',retell)
assert len(passages)==3
for passage in passages:
 assert 80<=len(re.findall(r"\b[a-zA-Z]+(?:[-’'][a-zA-Z]+)*\b",unescape(passage)))<=120
assert retell.count('class="retell-case"')==3 and retell.count('class="retell-review"')==3
assert retell.count('class="retell-choice"')==3 and retell.count('type="checkbox"')==12
assert 'No microphone, recording, upload, automatic assessment or official exam questions.' in retell
for ext in ['css','js']:
 asset=OUT/'lessons/listen-retell'/f'listen-retell.{ext}'
 assert f'/learn/english/lessons/listen-retell/listen-retell.{ext}?v={sha256(asset.read_bytes()).hexdigest()[:12]}' in retell
source=(OUT/'lessons/listen-retell/listen-retell.js').read_text()
assert 'localService === true' in source and 'pending.voice = voice;' in source
assert all(x not in source for x in ('getUserMedia','SpeechRecognition','localStorage','sessionStorage','fetch('))
print('Nine English pages, five original lessons, 12 original questions, on-device-only listening fallback, resource and bookmark compatibility passed.')
