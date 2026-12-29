"""Static independent-page, authored content and route checks (standard library only)."""
from pathlib import Path
from html.parser import HTMLParser
from build_japanese import pages,fragment,lesson_fragment,ROOT,OUT,LESSONS

class Inspect(HTMLParser):
 def __init__(self):
  super().__init__(); self.ids=[];self.h1=0;self.hrefs=[];self.lang=[];self.quiz=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag=='h1':self.h1+=1
  if 'href' in a:self.hrefs.append(a['href'])
  if a.get('lang')=='ja':self.lang.append(tag)
  if a.get('id')=='quiz':self.quiz.append(a.get('data-quiz','starter'))

assert len(pages)==11 and len(LESSONS)==5
for slug,(zh,en,body) in pages.items():
 path=OUT/slug/'index.html';t=path.read_text()
 i=Inspect();i.feed(t)
 assert i.h1==1,(slug,'h1')
 assert len(i.ids)==len(set(i.ids)),(slug,'duplicate id')
 assert body in t,slug
 assert '<script defer src="/learn/japanese/course.js">' in t
 assert 'https://learn.light-year.space/japanese/'+(slug+'/' if slug else '') in i.hrefs
 assert ('id="kana-grid"' in t)==(slug=='kana')
 assert (i.quiz==['starter'])==(slug=='practice')
 assert (i.quiz==['grammar'])==(slug=='practice/grammar')
 if slug.startswith('lessons/'):
  assert i.lang,slug
  assert lesson_fragment(slug.split('/')[1]) in t,slug
 assert '<meta name="viewport"' in t
root=(OUT/'index.html').read_text()
assert 'id="kana-grid"' not in root and 'id="quiz"' not in root and 'class="lesson"' not in root
assert root.count('class="jp-directory-card"')==4
assert (OUT/'lessons/index.html').read_text().count('class="jp-directory-card"')==5
js=(OUT/'course.js').read_text()
assert "'light-year.japanese.v1'" in js and "'light-year.japanese.grammar.v1'" in js
assert "const q=grammar?grammarQuestions:starterQuestions" in js
assert "location.replace(prefix+target[0]+target[1])" in js
assert 'max="12"' in (OUT/'practice/index.html').read_text()
assert 'max="8"' in (OUT/'practice/grammar/index.html').read_text()
print('11 Japanese pages, 5 lessons, separate 12+8 quizzes, kana, source fragments and bookmark compatibility passed.')
