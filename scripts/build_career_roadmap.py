"""Build five original bilingual career preparation learning pages."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse, html, runpy
from learn_navigation import with_navigation
ROOT=Path(__file__).resolve().parents[1]
WEEKS=runpy.run_path(str(ROOT/'roadmap-src/career.py'))['WEEKS']
BASE='/learn/career-roadmap/'
PUBLIC='https://learn.light-year.space/career-roadmap/'
OUT=ROOT/'learn/career-roadmap'
def e(s):return html.escape(str(s),quote=True)
def b(tag,pair,attrs=''):return f'<{tag}{attrs} data-en="{e(pair[1])}">{e(pair[0])}</{tag}>'
def txt(z,en,tag='p',attrs=''):return b(tag,(z,en),attrs)
def link(url,z,en,attrs=''):return b('a',(z,en),f' href="{e(url)}"'+attrs)
def section(z,en,body):return '<section class="road-sheet">'+txt(z,en,'h2')+body+'</section>'
def shell(path,z,en,content):
    extra_head="<link rel=\"stylesheet\" href=\"/home/learn-sky.css\"><script defer src=\"/home/learn-sky.js?v=library-3\"></script>"
    sky_attr=' data-learn-sky="'+('roadmap-week' if path else 'roadmap')+'"'
    sky="<div class=\"library-sky\" aria-hidden=\"true\"><div class=\"library-nebula\"></div><div class=\"library-cloudlight\"></div><div class=\"library-starlight\"></div><div class=\"library-nearstars\"></div></div>"
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#101a34"><title>{e(z)} · Light-Year Learn</title><link rel="canonical" href="{PUBLIC+path}"><meta name="description" content="{e(z+' / '+en)}"><link rel="icon" href="/home/star.svg" type="image/svg+xml"><link rel="stylesheet" href="/learn/portal.css"><link rel="stylesheet" href="/learn/career-roadmap/roadmap.css?v=library-3"><link rel="stylesheet" href="/home/design.css"><script defer src="/learn/career-roadmap/roadmap.js"></script>{extra_head}</head>
<body data-section="career-roadmap" data-title-zh="{e(z)}" data-title-en="{e(en)}"{sky_attr}>{sky}<a class="skip" href="#main" data-en="Skip to content">跳到内容</a><header class="header library-mast"><div class="library-navwrap"><a class="brand library-brand" href="https://learn.light-year.space/"><img src="/home/star.svg" width="42" height="42" alt=""><span>Light-year</span></a><nav id="library-nav" aria-label="Learning pathway">{link(BASE,'总览','Overview')}{''.join(link(BASE+f'week-{i}/',f'第{i}周',f'Week {i}') for i in range(1,5))}</nav><div class="library-tools"><button id="language" aria-label="Switch to English" type="button">EN</button><button id="library-menu" type="button" aria-controls="library-nav" aria-expanded="false" aria-label="导航菜单"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M2.5 6h19m-19 6h19m-19 6h19"/></svg></button></div></div></header><main class="shell roadmap-main" id="main">{content}</main><footer class="shell library-footer"><span>© <span id="year">2026</span> Isaac Cheney</span></footer></body></html>'''
def hero(kicker,z,en,desc):
    return '<div class="road-hero"><p class="kicker">'+e(kicker)+'</p>'+txt(z,en,'h1')+txt(*desc)+"<div class=\"road-sky-actions\"><button class=\"library-sky-toggle\" id=\"library-sky-toggle\" type=\"button\" aria-pressed=\"false\" hidden><svg aria-hidden=\"true\" viewBox=\"0 0 16 16\"><path class=\"sky-pause\" d=\"M4 2h3v12H4zM9 2h3v12H9z\"/><path class=\"sky-play\" d=\"M4 2l10 6L4 14z\"/></svg><span data-en=\"Pause starlight\">暂停星光</span></button></div>"+'</div>'
def progress():
    return '<div class="road-progress" aria-label="Local progress"><div>'+txt("本机学习记录","Progress on this device","strong")+'<span id="road-count" role="status" aria-live="polite">0 / 24</span></div><progress id="road-meter" max="24" value="0"></progress>'+txt("仅保存在当前浏览器；完成实际成果再勾选，可随时取消。","Stored only in this browser. Check a session after making its deliverable; you can uncheck it anytime.","p")+'</div>'
def resources(w):
    return '<div class="road-resources">'+''.join('<article>'+link(u,z,en)+txt(dz,de)+'</article>' for u,z,en,dz,de in w['resources'])+'</div>'
def week(n,w):
    z,en=w['title']
    content=hero(f'CAREER STUDY / WEEK 0{n}',z,en,w['summary'])+progress()
    content+=section('本周掌握标准','Readiness checkpoint',txt(*w['target'])+txt(*w['business']))
    content+='<section class="road-sheet">'+txt('六次学习与实战','Six study and practice sessions','h2')+txt('每周第三天留作休息或补缺口。不要求连续满勤，也不要一个下午补齐所有任务。','Keep the third day of each week for rest or review. There is no attendance target; do not cram all unfinished work into one afternoon.')+'<div class="day-list">'
    for day,t,learn,project,out in w['days']:
        content+=f'<article class="road-day" id="day-{day}"><div class="day-head"><span class="day-number">DAY {day:02}</span>'+b('h3',t)+'</div><dl><dt>'+txt('学习','Learn','span')+'</dt><dd>'+txt(*learn)+'</dd><dt>'+txt('实战','Practise','span')+'</dt><dd>'+txt(*project)+'</dd><dt>'+txt('验收','Evidence','span')+'</dt><dd>'+txt(*out)+'</dd></dl><label class="day-check"><input type="checkbox" data-day="'+str(day)+'">'+txt('已独立完成成果','I completed the deliverable independently','span')+'</label></article>'
    content+='</div></section>'
    content+=section('本周交付物','Weekly deliverable',txt(*w['deliver']))
    content+=section('学习资源与实战入口','Resources and practice',txt('中文视频选重点章节，英语官方文档用于核对。站内目前开放的课程与外部资料明确区分；其余教材将逐步加入。','Use selected Chinese video lessons and official references. Published Light-Year lessons are labelled separately from external guides; additional original courses will be added gradually.')+resources(w))
    content+='<nav class="road-pager" aria-label="Week links">'+link(BASE,'← 四周总览','← Overview',' class="secondary"')+(link(BASE+f'week-{n+1}/',f'下一周：{WEEKS[n]["title"][0]} →',f'Next: {WEEKS[n]["title"][1]} →',' class="primary"') if n<4 else link('https://career.light-year.space/jobs/','查看岗位雷达 →','Review job radar →',' class="primary"'))+'</nav>'
    return shell(f'week-{n}/',f'第{n}周 · {z}',f'Week {n} · {en}',content)
def home():
    z,en='四周求职技能路线','Four weeks towards commercial competence'
    content=hero('LIGHT-YEAR / CAREER STUDY',z,en,('面向海外项目管理、经营与商业分析的入门实战。Excel、SQL、Python 和 BI 是工具；业务判断、项目执行与表达才是目标。','An applied starting point for overseas project management and commercial analysis. Excel, SQL, Python and BI are tools; judgement, delivery and communication are the goal.'))+progress()
    content=content.replace('</h1>','</h1>'+txt('从理解走向创造','From understanding to creation','p',' class="road-motto"'),1)
    content+='<div class="week-grid">'+''.join('<article class="road-sheet week-card"><p class="kicker">WEEK '+str(i).zfill(2)+' / 6 SESSIONS</p>'+b('h2',w['title'])+b('p',w['summary'])+'<div class="week-count" data-week="'+str(i)+'">0 / 6</div>'+link(BASE+f'week-{i}/','打开本周学习 →','Open this week →',' class="primary"')+'</article>' for i,w in enumerate(WEEKS,1))+'</div>'
    content+=section('两条能力线，不是两套专业','Two complementary lines of skill',txt('技术层：Excel 处理业务表格、SQL 抽取和连接数据、Python 复现分析、Power BI 展示结果。业务层：商业分析判断原因和行动，经营分析关注指标、预算和差异，项目管理安排范围、责任、进度、成本与风险。','Technical layer: use Excel for operational spreadsheets, SQL for extracting and joining data, Python for reproducible analysis, and Power BI for reporting. Business layer: commercial analysis turns evidence into decisions, performance analysis tracks metrics and budgets, and project management coordinates scope, ownership, schedule, cost and risk.')+txt('每天可加20–30分钟商务英语：用英文解释一张图、写一段项目周报或完成一分钟自我介绍。日语按自己的课程持续学习。优先能完成实际任务，不把算法、机器学习或复杂量化当作入门门槛。','Add 20–30 minutes of business English each day: explain a chart, draft a project update or give a one-minute introduction. Continue Japanese at your own pace. Prioritise work you can perform; algorithms, machine learning and advanced quant finance are not prerequisites.')+'<div class="road-links">'+link('https://learn.light-year.space/english/','自然英语','English in practice',' class="secondary"')+link('https://learn.light-year.space/japanese/','日语入门','Japanese foundations',' class="secondary"')+'</div>')
    content+=section('两份可以亲手做出的作品','Two projects to build yourself','<div class="project-pair"><article><p class="kicker">PROJECT 01 / WEEKS 1–2</p>'+txt('海外设备交付与安装管理','Overseas equipment delivery and installation','h3')+txt('模拟设备交付的范围、预算、验收标准、WBS/甘特图、里程碑、RACI 和风险。用 Excel+SQL 做可复核的经营监控和约六页报告，再写英文周报。','Simulate the scope, budget, acceptance criteria, WBS/Gantt, milestones, ownership and risks. Build auditable Excel/SQL monitoring, about six slides and an English status report.')+link('https://career.light-year.space/cases/rollout/','从设备交付案例开始 →','Start with the rollout case →')+'</article><article><p class="kicker">PROJECT 02 / WEEKS 3–4</p>'+txt('东南亚市场进入与投资可行性','Southeast Asian market entry and feasibility','h3')+txt('比较越南、印度尼西亚、泰国和马来西亚。使用公开贸易、宏观和物流数据，记录来源、版本、缺项；用SQL/Python处理，以Power BI呈现，Excel做情景模型和英文摘要。真实外部数据与模拟经营假设分开。','Compare Viet Nam, Indonesia, Thailand and Malaysia with public trade, economic and logistics statistics. Record provenance, vintages and gaps; process with SQL/Python, present with Power BI, and build an Excel scenario model and English summary. Separate actual statistics from illustrative assumptions.')+'</article></div>'+txt('成果标准：原始数据、数据字典、可复现公式/代码、假设与局限、图表、报告、README。代码可以得到帮助，但作者必须亲自运行、解释并验证；不可将模拟案例描述成真实工作业绩。','Evidence standard: source data, data dictionary, reproducible formulas/code, assumptions and limitations, charts, report and README. Assistance is fine, but the author must run, explain and verify their work. Never describe a simulated project as real employment experience.'))
    content+=section('把学习和投递接起来','Connect learning to applications',txt('建议每天先学习一个核心技能，再独立完成一个小成果，最后用公开岗位要求检验是否相关。不要等完成整个月才投递；岗位合适时可以边学边申请。每周第三天缓冲。没有合适岗位不做数量指标。','Study a core concept, produce a small independent deliverable, then test whether it addresses an actual vacancy. Apply when a suitable opportunity appears rather than waiting to finish the month. Keep one buffer day each week; do not chase application counts without suitable roles.')+'<div class="road-links">'+link('https://career.light-year.space/jobs/','校招岗位雷达','Graduate job radar',' class="primary"')+link('https://career.light-year.space/jobs/briefings/','每日招聘观察','Daily recruiting briefs',' class="secondary"')+'</div>')
    content+=(ROOT/'roadmap-src/learning-appendix.html').read_text(encoding='utf-8')
    return shell('',z,en,content)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    assert len(WEEKS)==4 and [x[0] for w in WEEKS for x in w['days']]==[i for i in range(1,29) if i%7!=3]
    for w in WEEKS:
        assert len(w['days'])==6
        for d in w['days']:
            assert all(len(x)==2 and all(x) for x in d[1:])
        assert all(urlsplit(r[0]).scheme=='https' for r in w['resources'])
    pages={'index.html':home(),**{f'week-{i}/index.html':week(i,w) for i,w in enumerate(WEEKS,1)}}
    for path,content in pages.items():
        content=with_navigation(content)
        dest=OUT/path
        if args.check:assert dest.read_text(encoding='utf-8')==content,path
        else:dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(content,encoding='utf-8')
    print('Career study roadmap: 5 independent bilingual pages, 24 active days, 4 buffer days, 2 project outcomes.')
if __name__=='__main__':main()
