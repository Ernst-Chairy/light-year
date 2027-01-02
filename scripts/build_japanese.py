"""Build independent Japanese study pages from canonical fragments."""
from pathlib import Path
from html import escape as e
import argparse
import re
from hashlib import sha256
from learn_navigation import with_navigation
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'japanese-src'
OUT=ROOT/'learn/japanese'
BASE='/learn/japanese/'
HOST='https://learn.light-year.space/japanese/'
LESSONS=[
 ('greetings','问候与礼貌表达','Greetings and politeness','おはようございます。','见面、致谢','Meeting and thanking people'),
 ('introductions','介绍自己','Introduce yourself','本が好きです。','名字、兴趣、も','Names, interests, も'),
 ('clarification','听不懂时请求帮助','Ask for clarification','もう一度、お願いします。','重复、放慢语速','Repeat or speak slowly'),
 ('particles','助词与句子的骨架','Particles and sentence roles','図書館で本を読みます。','は・を・で・に','Topic, object, place, destination'),
 ('verbs','动词礼貌形与时间','Polite verb forms and time','昨日、本を読みました。','ます・ません・ました','Habit, future, past, negative'),
 ('daily-schedule','用日语安排一天','Making plans in Japanese','午後四時半から授業です。','钟点、时间段、听读','Clock time, intervals and listening'),
 ('directions','城市里的第一段路','Ask and follow directions','駅でバスに乗ります。','上车、下车、方向与路线图','Boarding, alighting, directions and a route map'),
 ('appointments','约时间与改约','Make and change an appointment','水曜日の午後2時はいかがですか。','礼貌约见、改约与确认','Suggest a time, reschedule and confirm'),
]
def tr(tag, zh,en,attrs=''):
 return f'<{tag} {attrs} data-en="{e(en,quote=True)}">{e(zh)}</{tag}>'
def link(path,zh,en,cls=''):
 return tr('a',zh,en,f'href="{BASE+path}" class="{cls}"')
def fragment(name):return (SRC/(name+'.html')).read_text()
def lesson_fragment(name):
 # The original lesson title becomes this standalone page's h1.
 return re.sub(r'<h([23])([^>]*)>(.*?)</h\1>',r'<h1\2>\3</h1>',fragment(name),count=1,flags=re.S)

def heading(zh,en,subzh=None,suben=None,kicker='JAPANESE FOUNDATIONS'):
 return f'<section class="jp-page-head"><p class="kicker">{e(kicker)}</p>{tr("h1",zh,en)}'+(tr('p',subzh,suben,'class="intro"') if subzh else '')+'</section>'
def card(path,num,zh,en,desc_zh,desc_en,jp=''):
 return f'<a class="jp-directory-card" href="{BASE+path}"><span class="card-num">{e(num)}</span>{tr("h3",zh,en)}'+(f'<span class="card-ja" lang="ja">{e(jp)}</span>' if jp else '')+tr("p",desc_zh,desc_en)+tr("span","进入 →","Open →",'class="card-cta"')+'</a>'
def cards(lessons=True):
 return '<div class="jp-directory">'+''.join(card('lessons/'+slug+'/',f'{i:02d}',zh,en,dz,de,jp) for i,(slug,zh,en,jp,dz,de) in enumerate(LESSONS,1))+'</div>'
def crumb(section,zh,en):
 return f'<nav class="jp-crumb" aria-label="Breadcrumb">{link("","日语入门","Japanese foundations")} <span aria-hidden="true">/</span> '+(link('lessons/','课程目录','Lessons')+' <span aria-hidden="true">/</span> ' if section=='lesson' else '')+tr('span',zh,en)+'</nav>'
def shell(slug,zh,en,content):
 canonical=HOST+(slug+'/' if slug else '')
 nav=''.join([link('','总览','Overview'),link('kana/','假名','Kana'),link('lessons/','课程','Lessons'),link('practice/','练习','Practice'),link('roadmap/','路线','Roadmap')])
 title=f'{zh} · Light-Year Learn'
 extras=''
 if slug=='lessons/appointments':
  extras=f'<script defer src="/home/learn-reading.js?v={sha256((ROOT/'home/learn-reading.js').read_bytes()).hexdigest()[:12]}"></script>'
 if slug=='lessons/directions':
  assets={ext:sha256((OUT/slug/('directions.'+ext)).read_bytes()).hexdigest()[:12] for ext in ('css','js')}
  extras=f'<link rel="stylesheet" href="{BASE}{slug}/directions.css?v={assets["css"]}"><script defer src="{BASE}{slug}/directions.js?v={assets["js"]}"></script>'
 return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#080e1d"><title>{e(title)}</title><meta name="description" content="{e(zh+' · '+en)}"><link rel="canonical" href="{canonical}">
<link rel="icon" href="/home/star.svg" type="image/svg+xml"><link rel="stylesheet" href="/learn/portal.css"><link rel="stylesheet" href="/home/learn-sky.css"><link rel="stylesheet" href="/learn/japanese/course.css?v=library-2"><link rel="stylesheet" href="/home/design.css"><script defer src="/learn/japanese/course.js?v=library-2"></script>{extras}
</head><body data-section="japanese" data-jp-page="{e(slug or 'home')}" data-title-zh="{e(zh,quote=True)}" data-title-en="{e(en,quote=True)}">
<a class="skip" href="#main" data-en="Skip to content">跳到内容</a>
<header class="header shell ly-mast"><a class="brand ly-brand" href="https://learn.light-year.space/"><img src="/home/star.svg" width="35" height="35" alt="">Light-Year <small> / LEARN</small></a><nav aria-label="Course navigation">{nav}</nav><button id="language" aria-label="Switch to English" type="button">EN</button></header>
<main class="shell jp-main" id="main">{content}</main><footer class="shell footer">{link("","← 日语入门","← Japanese foundations")}<a href="https://learn.light-year.space/" data-en="Course catalogue">学习空间</a><a href="#main" data-en="Back to top ↑">返回顶部 ↑</a></footer>
</body></html>
'''
pages={}
home='''<section class="jp-hero jp-home-hero"><div><p class="kicker">02 / JAPANESE FOUNDATIONS</p><h1 lang="ja">はじめの一歩。</h1><p class="lead" data-en="A little Japanese, every day.">每天一点，走向真正的日语表达。</p><p class="intro" data-en="Review kana, then try eight short lessons and two quizzes. A growing beginner course, not the full JLPT N5 syllabus.">先巩固假名，再选八节小课和两个练习室之一。这是入门课程，不等同于完整 JLPT N5 大纲。</p>'''+link('lessons/','查看课程 →','Browse lessons →','primary')+' '+link('practice/','先做练习','Try a quiz','secondary')+'''</div><div class="jp-art" aria-hidden="true"><span>あ</span><i>ア</i><b>一歩 · IPPO</b><small>LISTEN / NOTICE / SPEAK</small></div></section>'''
home+='<section class="section jp-home-directory" id="study"><p class="kicker">YOUR READING ROOM</p>'+tr('h2','从哪里开始？','Choose your next step')+'<div class="jp-directory jp-home-cards">'+card('kana/','01','假名与音拍','Kana and sound patterns','46基础假名、浊音、拗音、促音与长音','46 basic kana, sound marks and timing','あ・ア・きゃ')+card('lessons/','02','八节独立小课','Eight short lessons','从生活句型到问路与约见','From conversation to directions and appointments','日本語を勉強します。')+card('practice/','03','练习室','Practice rooms','原12题小测；另有8题语法训练','12 original review questions plus eight grammar questions')+card('roadmap/','04','从入门到 N1','Road to N1','逐步积累；官方听力与每日节奏','Staged goals and official listening')+'</div></section>'
pages['']=('日语入门','Japanese foundations',home)
pages['kana']=('假名与音拍','Kana and sound patterns',crumb('','假名与音拍','Kana and sound patterns')+heading('假名与音拍','Kana and sound patterns')+fragment('kana')+fragment('kana-sounds')+'<div class="jp-pager">'+link('lessons/greetings/','开始第一课 →','Start lesson 1 →','primary')+'</div>')
pages['lessons']=('小课目录','Lesson catalogue',crumb('','小课目录','Lesson catalogue')+heading('一次学好一句话','One small lesson at a time','从问候到完整动作句。每节约10–15分钟；一节不需要一次学完。','From greetings to everyday actions. Allow 10–15 minutes per lesson, or take it at your own pace.')+cards())
for i,(slug,zh,en,jp,dz,de) in enumerate(LESSONS):
 content=crumb('lesson',zh,en)+lesson_fragment(slug)
 content+='<nav class="jp-pager" aria-label="Lesson navigation">'
 if i:content+=link('lessons/'+LESSONS[i-1][0]+'/','← 上一课','← Previous lesson','secondary')
 content+=link('lessons/','课程目录','All lessons','secondary')
 if slug=='verbs':content+=link('practice/grammar/','语法小测','Grammar quiz','secondary')
 if i+1<len(LESSONS):content+=link('lessons/'+LESSONS[i+1][0]+'/','下一课 →','Next lesson →','primary')
 else:content+=link('practice/grammar/','语法小测 →','Grammar quiz →','primary')
 content+='</nav>'
 pages['lessons/'+slug]=(zh,en,content)
def quiz_fragment(grammar=False):
 # Keep the original instructions in the standalone heading, not a second hero.
 source=fragment('practice')
 start=source.index('<div class="section-head">')
 end=source.index('<div class="quiz"')
 source=source[:start]+source[end:]
 if grammar:
  source=source.replace('max="12"','max="8"').replace('id="quiz"','id="quiz" data-quiz="grammar"')
 return source
quizZh='作答后看解析。两个小测各自保存本机进度，不是官方 JLPT 测试。'
quizEn='Answer, then review. Each quiz saves its own local progress. Not an official JLPT test.'
pages['practice']=('入门复习','Starter review',crumb('','练习室','Practice rooms')+heading('入门复习 · 12题','Starter review · 12 questions',quizZh,quizEn)+'<nav class="jp-pager jp-quiz-nav" aria-label="Practice rooms">'+link('practice/grammar/','语法训练 · 8题 →','Grammar · 8 questions →','secondary')+'</nav>'+quiz_fragment())
pages['practice/grammar']=('语法训练','Grammar practice',crumb('','语法训练','Grammar practice')+heading('语法训练 · 8题','Grammar · 8 questions',quizZh,quizEn)+'<nav class="jp-pager jp-quiz-nav" aria-label="Prerequisites">'+link('lessons/particles/','回顾助词','Review particles','secondary')+link('lessons/verbs/','回顾动词','Review verbs','secondary')+link('practice/','原12题小测','Starter quiz','secondary')+'</nav>'+quiz_fragment(True))
pages['roadmap']=('学习路线','Learning roadmap',crumb('','学习路线','Learning roadmap')+heading('循序走向 N1','A steady road to N1','不以考试替代语言，更不要求一天学完。','Build a language, not just examination habits.')+fragment('roadmap'))
def write(check=False):
 bad=[]
 for slug,(zh,en,content) in pages.items():
  path=OUT/slug/'index.html'
  rendered=with_navigation(shell(slug,zh,en,content))
  if not path.exists() or path.read_text()!=rendered:
   bad.append(str(path.relative_to(ROOT)))
   if not check:path.parent.mkdir(parents=True,exist_ok=True);path.write_text(rendered)
 if check and bad:raise SystemExit('Missing or stale Japanese pages: '+', '.join(bad))
 print(f'{len(pages)} Japanese pages; {len(bad)} changed')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');write(p.parse_args().check)
