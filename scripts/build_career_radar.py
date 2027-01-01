"""Build public, bilingual recruitment pages from curated, source-backed records."""
from __future__ import annotations
import argparse
import html
import hashlib
import json
import re
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"career-src"
OUT=ROOT/"career/jobs"
CAT={"overseas":("可外派／海外","Overseas pathway"),"international":("国内国际业务","Domestic international business"),"domestic":("国内经营分析","Domestic analysis")}
STATUS={"open":("见投递入口","Apply shown"),"verify":("开放待核","Availability unconfirmed"),"closed":("已关闭","Closed")}
# These are evidence classifications, not hiring odds or posting guarantees.
ASSIGNMENT={
 "long-term":("明确长期驻外","Long-term overseas stated"),
 "overseas-role":("明确境外岗位 · 期限待核","Overseas role · terms to confirm"),
 "training-conditional":("国内培养后 · 有条件外派","China training → possible assignment"),
 "mixed-option":("海外选项／外派未定","Overseas option · allocation unconfirmed"),
 "periodic":("定期外派／出差","Periodic assignment / travel"),
 "international-domestic":("境内国际业务 · 无派驻承诺","Domestic international · no assignment promise"),
 "domestic":("境内其他 · 无派驻承诺","Other domestic · no assignment promise"),
 "local-overseas":("境外当地招聘 · 工作许可待核","Overseas local hire · work authorization unverified"),
 "unknown":("派驻方式待核","Assignment pathway unverified"),
}
# Compact native-select labels; the job badge retains the full evidence distinction.
ASSIGNMENT_OPTIONS={
 "long-term":("明确长期驻外","Long-term overseas"),
 "overseas-role":("境外岗 · 期限待核","Overseas role · terms TBC"),
 "training-conditional":("培养后有条件外派","Training → possible posting"),
 "mixed-option":("海外选项／外派未定","Mixed / optional overseas"),
 "periodic":("定期外派／出差","Periodic assignment / travel"),
 "international-domestic":("境内国际 · 无承诺","Domestic intl · no promise"),
 "domestic":("境内其他","Other domestic"),
 "local-overseas":("境外当地招聘 · 工作许可待核","Overseas local hire · visa TBC"),
 "unknown":("派驻方式待核","Unknown / to verify"),
}
# Retain verified evidence per ID, and drop a stale decision to unknown if the
# underlying public evidence changes. New roles are unknown until reviewed.
def assignment_fingerprint(job, fields):
    return hashlib.sha256(json.dumps({f:job[f] for f in fields},ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def assignment_pathways(jobs):
    raw=json.loads((SRC/"assignment-pathways.json").read_text())
    fields=["location","caveat","work","requirements","url","evidence"]
    assert raw["version"]==1 and raw["evidence_fields"]==fields
    entries=raw["entries"]
    assert all(re.fullmatch(r"[a-z0-9-]+",key) and rec["pathway"] in ASSIGNMENT and re.fullmatch(r"[0-9a-f]{64}",rec["evidence_sha256"]) and isinstance(rec["decision_zh"],str) and rec["decision_zh"].strip() for key,rec in entries.items())
    pathways={}
    for j in jobs:
        review=entries.get(j["id"])
        pathways[j["id"]]=review["pathway"] if review and review["evidence_sha256"]==assignment_fingerprint(j,fields) else "unknown"
    return pathways

def esc(s):
    return html.escape(str(s),quote=True)
def bilingual(pair,tag="span",extra=""):
    assert len(pair)==2 and all(isinstance(v,str) and v.strip() for v in pair)
    return f'<{tag} data-en="{esc(pair[1])}"{extra}>{esc(pair[0])}</{tag}>'
def text(zh,en,tag="span",extra=""):
    return bilingual((zh,en),tag,extra)
def link(url,zh,en,extra=""):
    return f'<a href="{esc(url)}" data-en="{esc(en)}"{extra}>{esc(zh)}</a>'
def shell(title,canonical,main,js=False):
    css_version=hashlib.sha256((OUT/"jobs.css").read_bytes()).hexdigest()[:12] if js else "night-2"
    js_version=hashlib.sha256((OUT/"jobs.js").read_bytes()).hexdigest()[:12] if js else ""
    workspace_script=f'<script defer src="/career/jobs/jobs.js?v={js_version}"></script>' if js else ''
    return f'''<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#080e1d"><title>{esc(title)} · Light-Year</title>
<link rel="canonical" href="https://career.light-year.space{canonical}">
<link rel="icon" href="/home/star.svg" type="image/svg+xml">
<link rel="stylesheet" href="/career/career.css?v=1a6d89ffc414"><link rel="stylesheet" href="/home/design.css?v=44fbb80fb7aa"><link rel="stylesheet" href="/career/jobs/jobs.css?v={css_version}">
<script defer src="/career/career.js"></script>{workspace_script}<script defer src="/career/media/voyage-home.js?v=3c5c221e2c92"></script><link rel="stylesheet" href="/home/poetic-navigation.css?v=f921942f662d"><script defer src="/home/poetic-navigation.js?v=9dde08f969bf"></script></head>
<body data-section="career" data-career-room="radar"><div class="voyage-stage" aria-hidden="true"><div class="voyage-scene"><div class="voyage-water"></div><div class="voyage-wash"></div><div class="voyage-reflection"></div><div class="voyage-beam"></div><div class="voyage-lantern"></div><div class="voyage-stars"></div><div class="voyage-meteor"></div></div><div class="voyage-shade"></div></div><a class="skip" href="#main" data-en="Skip to content">跳到内容</a>
<header class="header ly-mast voyage-mast" id="career-poetic-mast" data-poetic-navigation><div class="voyage-navwrap"><a class="brand ly-brand voyage-brand" href="https://www.light-year.space/"><img src="/home/star.svg" width="42" height="42" alt=""><span>Light-year</span></a><nav id="voyage-nav" aria-label="Career navigation" data-label-en="Career navigation" data-label-zh="职业导航"><a href="/career/" data-en="Career" data-zh="远航">远航</a><a href="/career/projects/" data-en="Projects" data-zh="项目">项目</a><a href="/career/paths/" data-en="Paths" data-zh="航线">航线</a><a href="/career/cases/" data-en="Cases" data-zh="案例">案例</a><a href="/career/jobs/" data-en="Radar" data-zh="雷达" aria-current="page">雷达</a></nav><div class="voyage-tools"><button type="button" id="language" aria-label="Switch to English">EN</button><button id="voyage-menu" type="button" aria-controls="voyage-nav" aria-expanded="false" aria-label="导航菜单"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M2.5 6h19m-19 6h19m-19 6h19"/></svg></button></div></div></header>
<div class="shell voyage-room-actions"><button id="voyage-motion" type="button" aria-pressed="false" hidden><svg aria-hidden="true" viewBox="0 0 16 16"><path class="motion-pause" d="M4 2h3v12H4zM9 2h3v12H9z"/><path class="motion-play" d="M4 2l10 6L4 14z"/></svg><span data-en="Pause the night sea">暂停夜海</span></button></div>
{main}
<aside class="shell voyage-utility"><a href="/career/evidence/" data-en="Evidence lab">成果实验室</a><span data-en="Public recruitment summaries; employer rules and availability govern.">公开招聘信息摘要；最终资格与状态以雇主为准。</span></aside>
<footer class="shell voyage-footer"><span>© <span class="voyage-copyright-year">2026</span> Isaac Cheney</span></footer></body></html>
'''
def valid_jobs(jobs):
    seen=set()
    for j in jobs:
        assert re.fullmatch(r"[a-z0-9-]+",j["id"]) and j["id"] not in seen
        seen.add(j["id"])
        assert j["category"] in CAT and j["status"] in STATUS
        assert datetime.fromisoformat(j["checked"]).utcoffset() is not None
        if j["deadline"]:date.fromisoformat(j["deadline"])
        for k in ("company","title","deadline_note","location","degree","work","requirements","caveat","evidence_note"):
            assert len(j[k])==2 and all(isinstance(v,str) and v.strip() for v in j[k]), (j["id"],k)
        for key in ("url","evidence"):
            u=urlsplit(j[key]);assert u.scheme=="https" and u.netloc and not u.username and not u.password
        assert j["skills"] and all(isinstance(x,str) for x in j["skills"])
    return jobs
def card(j, assignment):
    dl=j["deadline"] or ""
    search=" | ".join([*j["company"],*j["title"],*j["location"],*j["requirements"],*j["skills"]])
    checked=datetime.fromisoformat(j["checked"]).strftime("%m-%d %H:%M")
    return f'''<article id="{esc(j["id"])}" class="job-card" data-cat="{esc(j["category"])}" data-assignment="{esc(assignment)}" data-state="{esc(j["status"])}" data-checked="{esc(j["checked"])}" data-deadline="{esc(dl)}" data-search="{esc(search)}">
<div class="job-top">{bilingual(CAT[j["category"]],extra=' class="chip"')}<span class="job-status">{esc(STATUS[j["status"]][0])}</span>{bilingual(ASSIGNMENT[assignment],extra=' class="assignment-badge"')}</div>
<div class="company">{bilingual(j["company"])}</div>{bilingual(j["title"],"h2")}
<div class="job-meta">{bilingual(j["location"])}<span class="divider">·</span>{text("核验 "+checked,"Checked "+checked+" CST")}</div>
<dl><dt>{text("学历／毕业区间","Degree / cohort")}</dt><dd>{bilingual(j["degree"])}</dd>
<dt>{text("工作内容","What you do")}</dt><dd>{bilingual(j["work"])}</dd>
<dt>{text("岗位要求","Requirements")}</dt><dd>{bilingual(j["requirements"])}</dd>
<dt>{text("截止时间","Deadline")}</dt><dd>{(esc(dl)+' · ') if dl else ''}{bilingual(j["deadline_note"])}</dd></dl>
<p class="caveat">{text("注意：","Check: ")}{bilingual(j["caveat"])}</p>
<div class="skills" aria-label="Skills">{''.join(f'<span>{esc(x)}</span>' for x in j["skills"])}</div>
<div class="job-actions">{link(j["url"],"雇主职位／入口 ↗","Employer listing / portal ↗",' class="primary"')}{link(j["evidence"],"来源与批次公告 ↗","Source / campaign notice ↗",' class="step-link"')}</div>
<p class="small">{bilingual(j["evidence_note"])}</p></article>'''
def radar(jobs):
    assignments=assignment_pathways(jobs)
    def options(pairs):
        return "".join(f'<option value="{esc(v)}" data-en="{esc(en)}">{esc(zh)}</option>' for v,zh,en in pairs)
    body=f'''<main class="shell radar" id="main">
<div class="radar-intro"><p class="kicker">CAREER / 2027 GRADUATE RADAR</p>{text("校招岗位雷达","Graduate job radar","h1")}
{ text("优先国内本科可报的驻外、海外培养和经营分析机会。真实公告、独立核验与开放状态分开记录；不是个人投递记录。","Focus on roles open to mainland Chinese bachelor's graduates: overseas pathways, international business and commercial analysis. Sources, checks and availability are kept distinct.","p", ' class="lead"')}
<div class="radar-meta">{link("/career/jobs/briefings/","查看每日要求与面试观察 →","Read daily recruiting briefs →",' class="step-link"')}<span>{text("仅含公开岗位信息","Public vacancies and leads only")}</span></div></div>
<div class="radar-controls" role="search" aria-label="Filter vacancies" data-label-en="Filter vacancies" data-label-zh="筛选招聘">
<label>{text("搜索公司、岗位、技能","Search employer, role, or skill")}<input id="job-search" type="search" autocomplete="off"></label>
<label class="assignment-filter">{text("派驻方式","Assignment pathway")}<select id="job-assignment">{options([("all","全部派驻方式","All assignment pathways"),("target","长期／境外／培养后可派（组合）","Combined: 3 overseas routes"),*[(k,*v) for k,v in ASSIGNMENT_OPTIONS.items()]])}</select></label>
<label>{text("业务方向","Business direction")}<select id="job-cat">{options([("all","全部方向","All directions"),*[(k,*v) for k,v in CAT.items()]])}</select></label>
<label>{text("状态","Status")}<select id="job-state">{options([("current","当前及待核","Current + verify"),("open","见投递入口","Apply shown"),("verify","待核验","Unconfirmed"),("closed","归档／已结束","Archived / ended"),("all","全部","All")])}</select></label>
<label>{text("排序","Sort")}<select id="job-order">{options([("deadline","截止时间近优先","Nearest deadline"),("recent","最近核验优先","Recently checked")])}</select></label>
<button id="reset-jobs" type="button" class="reset" data-en="Reset">重置</button></div>
<p class="small">{text("“见投递入口”只代表核验时页面显示可投，不保证名额；未公布截止日不代表长期开放。","“Apply shown” means the employer displayed an application control when checked, not that a slot is guaranteed. Missing deadlines do not imply indefinite availability.")}</p>
<p class="small assignment-note">{text("派驻方式按已核岗位证据人工分类，不是录用或外派保证；组合筛选仅合并前三种派驻方式。境外当地招聘的工作许可须另核；新增或证据变化未审记录显示待核。","Assignment pathways classify published evidence, not offers or posting guarantees. The combined filter selects the first three routes. Local overseas hires need separate work-authorization checks; unreviewed or changed evidence is marked unverified.")}</p>

<p id="job-count" role="status" aria-live="polite">{len(jobs)} 条线索</p>
<div class="job-list" id="job-list">{''.join(card(x,assignments[x['id']]) for x in sorted(jobs,key=lambda j:(j["deadline"] or "9999",j["id"])))}</div>
<p id="job-empty" hidden>{text("没有符合筛选条件的线索。","No leads match these filters.")}</p>
</main>'''
    return shell("校招岗位雷达","/jobs/",body,True)
def briefing_index(briefs):
    body=f'''<main class="shell reader" id="main"><div class="crumb">{link("/career/jobs/","岗位雷达","Job radar")} / {text("每日观察","Daily briefs")}</div><div class="intro"><p class="kicker">CAREER / DAILY BRIEFS</p>{text("每日招聘观察","Daily recruiting briefs","h1")}{text("来源与样本有限，重点提炼技能要求、简历证据、招聘流程与原创面试练习。","Summaries draw from the verified sample; distinguish skills, résumé evidence, recruiter processes and original practice prompts.","p"," class=\"lead\"")}</div><div class="resource-pair">'''
    for b in sorted(briefs,key=lambda b:b["date"],reverse=True):
        d=b["date"];body+=link(f"/career/jobs/briefings/{d}/",d+" · "+b["title"][0],d+" · "+b["title"][1],' class="step-link"')
    return shell("每日招聘观察","/jobs/briefings/",body+"</div></main>")
def briefing_page(b,jobs):
    d=b["date"]
    body=f'''<main class="shell reader" id="main"><div class="crumb">{link("/career/jobs/","岗位雷达","Job radar")} / {link("/career/jobs/briefings/","每日观察","Daily briefs")}</div><div class="intro"><p class="kicker">{esc(d)} · {esc(b["cutoff"])}</p>{bilingual(b["title"],"h1")}{bilingual(b["intro"],"p",' class="lead"')}</div>'''
    for sec in b["sections"]:body+=f'<section class="lesson">{bilingual(sec["heading"],"h2")}{bilingual(sec["body"],"p")}</section>'
    body+=f'<section class="lesson">{text("证据与来源","Evidence and sources","h2")}<ul>'
    selected=[j for j in jobs if j["id"] in b["ids"]]
    assert len(selected)==len(set(b["ids"]))
    for j in selected:body+=f'<li>{link(j["url"],j["company"][0]+" · "+j["title"][0],j["company"][1]+" · "+j["title"][1])} · {link(j["evidence"],"批次公告／来源","Campaign / source")}</li>'
    return shell(b["title"][0],f"/jobs/briefings/{d}/",body+"</ul></section></main>")
def build(check=False):
    jobs=valid_jobs(json.loads((SRC/"jobs.json").read_text()))
    briefs=[json.loads(p.read_text()) for p in sorted((SRC/"briefings").glob("*.json"))]
    for b in briefs:date.fromisoformat(b["date"])
    files={"index.html":radar(jobs),"briefings/index.html":briefing_index(briefs)}
    for b in briefs:files[f'briefings/{b["date"]}/index.html']=briefing_page(b,jobs)
    for name,content in files.items():
        p=OUT/name
        if check:assert p.exists() and p.read_text()==content,name
        else:p.parent.mkdir(parents=True,exist_ok=True);p.write_text(content)
    print(f"Career radar: {len(jobs)} public leads, {len(briefs)} dated briefing(s), {len(files)} generated pages.")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");build(p.parse_args().check)
