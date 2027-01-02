"""Generate English communication reading rooms from canonical lesson fragments."""
from pathlib import Path
from html import escape as e
import argparse,re
from hashlib import sha256
from learn_navigation import with_navigation
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'english-src'; OUT=ROOT/'learn/english';BASE='/learn/english/';HOST='https://learn.light-year.space/english/'
LESSONS=[
 ('introduction','让自我介绍值得继续聊','Make an introduction worth hearing','兴趣、时态与接续问题','Interests, tenses and follow-up questions'),
 ('opinion','表达观点，再让观点更精确','Make a claim, then make it precise','理由、证据与限制','Reasons, evidence and limits'),
 ('project-update','清楚地汇报项目进度','Give a clear project update','已经完成、待核实、下一步','Completed work, uncertainty and next steps'),
 ('data-brief','把数据讲成听得懂的故事','Tell the story behind the numbers','增长率、百分点和证据边界','Growth rates, percentage points and evidence'),
 ('listen-retell','先听懂，再用自己的话复述','Listen for meaning, then retell','三段商务场景，听一遍、60秒复述、自检','Three workplace scenarios: listen once, retell, self-check'),
 ('interview','让面试回答经得起追问','Answer the question behind the question','三个面试情境：真实证据、市场决策、跨团队协调','Three interview scenarios: evidence, market decisions and coordination')]
def tr(tag,z,n,attrs=''):return f'<{tag} {attrs} data-en="{e(n,quote=True)}">{e(z)}</{tag}>'
def link(path,z,n,cls=''):return tr('a',z,n,f'href="{BASE+path}" class="{cls}"')
def fragment(name):return (SRC/(name+'.html')).read_text()
def lesson_fragment(name):return re.sub(r'<h3([^>]*)>(.*?)</h3>',r'<h1\1>\2</h1>',fragment(name),count=1,flags=re.S)
def heading(z,n,dz='',dn='',kicker='ENGLISH IN PRACTICE'):
 return '<section class="en-page-head"><p class="kicker">'+kicker+'</p>'+tr('h1',z,n)+(tr('p',dz,dn,'class="intro"') if dz else '')+'</section>'
def card(path,num,z,n,dz,dn):return f'<a class="en-directory-card" href="{BASE+path}"><span class="card-num">{num}</span>'+tr('h3',z,n)+tr('p',dz,dn)+tr('span','进入 →','Open →','class="card-cta"')+'</a>'
def crumb(z,n,lesson=False):return '<nav class="en-crumb" aria-label="Breadcrumb">'+link('','自然英语','English in practice')+' <span aria-hidden="true">/</span> '+(link('lessons/','小课','Lessons')+' <span aria-hidden="true">/</span> ' if lesson else '')+tr('span',z,n)+'</nav>'
def shell(slug,z,n,body):
 canonical=HOST+(slug+'/' if slug else '')
 nav=''.join(link(p,zh,en) for p,zh,en in [('','总览','Overview'),('lessons/','小课','Lessons'),('practice/','练习','Practice'),('roadmap/','路线','Roadmap')])
 extras=''
 if slug=='lessons/listen-retell':
  assets={ext:sha256((OUT/slug/('listen-retell.'+ext)).read_bytes()).hexdigest()[:12] for ext in ('css','js')}
  extras=f'<link rel="stylesheet" href="{BASE}{slug}/listen-retell.css?v={assets["css"]}"><script defer src="{BASE}{slug}/listen-retell.js?v={assets["js"]}"></script>'

 if slug=='lessons/interview':
  digest=sha256((ROOT/'home/learn-reading.js').read_bytes()).hexdigest()[:12]
  extras=f'<script defer src="/home/learn-reading.js?v={digest}"></script>'+'''<style>body[data-section=english] .interview-lesson .interview-case{margin:2.2rem 0;padding:1rem clamp(.9rem,3vw,1.35rem);background:linear-gradient(106deg,#55473932,#263c5b48,transparent)}.interview-lesson h2{font:400 clamp(1.45rem,3vw,2rem)/1.3 var(--ly-display),Georgia,"Noto Serif CJK SC",serif;color:#e8d8bd;margin:.3rem 0 .8rem}.interview-lesson .interview-question{font:400 clamp(1.15rem,2.5vw,1.45rem)/1.6 var(--ly-display),Georgia,serif;color:#efe2cb}.interview-lesson .interview-checks{list-style:none;padding:0;margin:.8rem 0}.interview-checks label{display:flex;align-items:center;gap:.6rem;min-height:44px;color:#cbd6e7}.interview-checks input{flex:0 0 auto;accent-color:#e1c39b;width:1.15rem;height:1.15rem}.interview-lesson summary:focus-visible,.interview-checks input:focus-visible{outline:2px solid #e1c39b;outline-offset:3px}</style>'''

 return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#080e1d"><title>{e(z)} · Light-Year Learn</title><meta name="description" content="{e(z+' · '+n)}"><link rel="canonical" href="{canonical}"><link rel="icon" href="/home/star.svg" type="image/svg+xml"><link rel="stylesheet" href="/learn/portal.css"><link rel="stylesheet" href="/home/learn-sky.css"><link rel="stylesheet" href="/learn/english/course.css?v=library-2"><link rel="stylesheet" href="/home/design.css"><script defer src="/learn/english/course.js?v=library-2"></script>{extras}</head>
<body data-section="english" data-en-page="{e(slug or 'home')}" data-title-zh="{e(z,quote=True)}" data-title-en="{e(n,quote=True)}"><a class="skip" href="#main" data-en="Skip to content">跳到内容</a>
<header class="header shell ly-mast"><a class="brand ly-brand" href="https://learn.light-year.space/"><img src="/home/star.svg" width="35" height="35" alt="">Light-Year <small> / LEARN</small></a><nav aria-label="Course navigation">{nav}</nav><button id="language" type="button" aria-label="Switch to English">EN</button></header><main class="shell en-main" id="main">{body}</main><footer class="shell footer">{link('','← 自然英语','← English in practice')}<a href="https://learn.light-year.space/" data-en="Course catalogue">学习空间</a><a href="#main" data-en="Back to top ↑">返回顶部 ↑</a></footer></body></html>
'''
pages={}
home='''<section class="english-hero en-home-hero"><div><p class="kicker">03 / ENGLISH IN PRACTICE</p><h1 lang="en">Make your<br>meaning heard.</h1><p class="lead" data-en="Turn what you know into something you can say.">把认识的英语变成说得出来的英语。</p><p class="intro" data-en="Six original lessons for learners with a reading foundation: conversation, reasoning, project updates, interpreting figures, listening and interview follow-ups.">面向已有阅读基础的学习者：六节原创小课，从对话、观点、项目汇报、解释数据到听力复述与面试追问。</p>'''+link('lessons/','浏览小课 →','Browse lessons →','primary')+' '+link('practice/','做个小测','Try the quiz','secondary')+'''</div><div class="hero-notes" aria-label="Learning rhythm"><span lang="en" class="note-mark">Aa</span><span class="note-number">05 <small data-en="min · Listen">分钟 · 听</small></span><span class="note-number">15 <small data-en="min · Speak">分钟 · 说</small></span><span class="note-number">10 <small data-en="min · Reflect">分钟 · 复盘</small></span><span class="quiet" data-en="A 30-minute session, not a race.">30分钟，不必赶进度。</span></div></section>'''
home+='<section class="section en-home-directory" id="study"><p class="kicker">YOUR READING ROOM</p>'+tr('h2','从这里开始','Choose your next step')+'<div class="en-directory">'+card('lessons/','01','六节独立小课','Six short lessons','从对话、分析汇报到听力与面试','From conversation and analysis to listening and interviews')+card('practice/','02','十二道互动练习','12-question practice','原练习与进度完整保留，逐题解析','Original quiz, saved progress and bilingual feedback')+card('roadmap/','03','语言与考试路线','Language and exam paths','30分钟节奏与 TOEIC、IELTS、TOEFL','Daily routine and paths to TOEIC, IELTS, TOEFL')+'</div></section>'
pages['']=('自然英语','English in practice',home)
pages['lessons']=('小课目录','Lesson catalogue',crumb('小课目录','Lesson catalogue')+heading('一次练好一个表达','One communication task at a time','先学习表达，再不看示范完成口语任务。第五课先听一遍再复述，第六课先作答再看追问。','Study the expressions, then speak without the sample. Listen first in lesson five; answer before revealing follow-ups in lesson six.')+'<div class="en-directory">'+''.join(card('lessons/'+slug+'/',f'{i:02}',z,n,dz,dn) for i,(slug,z,n,dz,dn) in enumerate(LESSONS,1))+'</div>')
for i,(slug,z,n,dz,dn) in enumerate(LESSONS):
 body=crumb(z,n,True)+lesson_fragment(slug)+'<nav class="en-pager" aria-label="Lesson navigation">'
 if i:body+=link('lessons/'+LESSONS[i-1][0]+'/','← 上一课','← Previous lesson','secondary')
 body+=link('lessons/','课程目录','All lessons','secondary')
 if i<len(LESSONS)-1:body+=link('lessons/'+LESSONS[i+1][0]+'/','下一课 →','Next lesson →','primary')
 else:body+=link('practice/','互动练习 →','Practice →','primary')
 pages['lessons/'+slug]=(z,n,body+'</nav>')
p=fragment('practice')
p='<section id="practice">'+p[p.index('<div class="practice-box">'):]
pages['practice']=('互动练习','Practice',crumb('互动练习','Practice')+heading('12道应用练习','12 contextual questions','先作答，再看解析。进度保存在本机浏览器，不是口语或考试评分。','Answer first, then review. Progress stays in your browser; this is not a speaking or exam score.')+p)
r=fragment('roadmap')
r='<section id="path">'+r[r.index('<div class="route-grid">'):]
pages['roadmap']=('考试路线','Exam paths',crumb('语言与考试路线','Language and exam paths')+heading('去更广阔的世界','A language for the wider world','先建立听说习惯，再根据实际目标选择考试。报名之前核对目标机构与官网的最新要求。','Build a listening and speaking habit first. Choose a test for an actual goal and check current official requirements before registering.')+r)
def write(check=False):
 bad=[]
 for slug,(z,n,body) in pages.items():
  p=OUT/slug/'index.html';t=with_navigation(shell(slug,z,n,body))
  if not p.exists() or p.read_text()!=t:
   bad.append(str(p.relative_to(ROOT)))
   if not check:p.parent.mkdir(parents=True,exist_ok=True);p.write_text(t)
 if check and bad:raise SystemExit('Missing or stale generated pages: '+', '.join(bad))
 print(f'{len(pages)} English pages; {len(bad)} changed')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');write(p.parse_args().check)
