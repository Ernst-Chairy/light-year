"""Check English generation, authored content and precise hierarchy."""
from html.parser import HTMLParser
from build_english import pages,OUT,LESSONS,lesson_fragment,fragment
class Inspect(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.h1=0;self.href=[];self.lang=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id'in a:self.ids.append(a['id'])
  if tag=='h1':self.h1+=1
  if 'href'in a:self.href.append(a['href'])
  if a.get('lang')=='en':self.lang.append(tag)
assert len(pages)==8 and len(LESSONS)==4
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
assert (OUT/'lessons/index.html').read_text().count('class="en-directory-card"')==4
data=(OUT/'lessons/data-brief/index.html').read_text()
assert data.count('<details>')==4 and 'five percentage points' in data and '16.7%' in data
r=Inspect();r.feed(fragment('roadmap'));assert all(h in (OUT/'roadmap/index.html').read_text() for h in r.href)
js=(OUT/'course.js').read_text();assert "'light-year.english.v1'" in js and "location.replace(prefix+target[0]+target[1])" in js
print('Eight English pages, four authored lessons, original practice, official roadmap and bookmark compatibility passed.')
