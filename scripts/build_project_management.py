"""Bilingual original project delivery lessons backed by reproducible fictional tables."""
from __future__ import annotations
import argparse,csv,html,json
from pathlib import Path
from learn_layout import commercial_shell
import pm_evidence_data as ev
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'pm-src'
OUT=ROOT/'learn/project-management'
BASE='/learn/project-management/'
PUBLIC='https://learn.light-year.space/project-management/'
FILES=('tasks.csv','budget.csv','expenses.csv','risks.csv')
def h(s): return html.escape(str(s),quote=True)
def b(tag,z,e,attr=''): return f'<{tag} data-en="{h(e)}"{attr}>{h(z)}</{tag}>'
def p(z,e):return b('p',z,e)
def a(url,z,e,attr=''): return f'<a href="{h(url)}" data-en="{h(e)}"{attr}>{h(z)}</a>'
def section(z,e,body):return '<section class="sheet">'+b('h2',z,e)+body+'</section>'
def code(s):return '<pre class="formula" tabindex="0"><code>'+h(s)+'</code></pre>'
def reveal(z,e,az,ae,extra=''):return '<details>'+b('summary',z,e)+p(az,ae)+extra+'</details>'
def table(z,e,heads,rows):
    val=lambda v: b('span',*v) if isinstance(v,tuple) else h(v)
    return '<div class="table-wrap" role="region" aria-label="'+h(z)+'" tabindex="0"><table>'+b('caption',z,e)+'<thead><tr>'+''.join(b('th',*v,' scope="col"') for v in heads)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+val(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def read(f):
    with (SRC/f).open(encoding='utf-8',newline='') as fp:return list(csv.DictReader(fp))
tasks=read('tasks.csv'); budget=read('budget.csv'); expenses=read('expenses.csv'); risks=read('risks.csv')
assert (SRC/'tasks.csv').read_bytes()==(ROOT/'career/files/rollout-tasks.csv').read_bytes()
ids=[t['task'] for t in tasks]
assert ids==list('ABCDE') and len(set(ids))==5
pred={t['task']:t['predecessors'].split('|') if t['predecessors'] else [] for t in tasks}
dur={t['task']:int(t['baseline_workdays']) for t in tasks}
def schedule(d):
    es={};ef={}
    for t in ids:
        es[t]=max((ef[p] for p in pred[t]),default=0);ef[t]=es[t]+d[t]
    finish=max(ef.values());ls={};lf={}
    for t in reversed(ids):
        lf[t]=min((ls[x] for x in ids if t in pred[x]),default=finish);ls[t]=lf[t]-d[t]
    return {t:(es[t],ef[t],ls[t]-es[t]) for t in ids},finish
assert [x['task_id'] for x in budget]==ids
assert len({x['expense_id'] for x in expenses})==len(expenses) and all(x['task_id'] in ids and int(x['posted_day'])<=5 for x in expenses)
base=sum(int(x['baseline_cny']) for x in budget)
actual=sum(int(x['amount_cny']) for x in expenses)
remaining=sum(int(x['remaining_base_cny']) for x in budget)
assert (base,actual,remaining)==(48000,31000,17000)
for x in budget:
    assert int(x['baseline_cny'])==int(x['remaining_base_cny'])+sum(int(y['amount_cny']) for y in expenses if y['task_id']==x['task_id'])
deadline=10;cap=55000;loss_day=4000
SCENARIOS={}
for scenario,ds,extra in [('baseline',dur,0),('hold',{**dur,'B':7},0),('vendor',{**dur,'B':5},6000),('training',{**dur,'B':7,'C':1},2000)]:
    dates,finish=schedule(ds)
    direct=actual+remaining+extra; late=max(0,finish-deadline); loss=late*loss_day
    SCENARIOS[scenario]=dict(rows=dates,finish=finish,direct=direct,headroom=cap-direct,late=late,loss=loss,total=direct+loss)
assert [SCENARIOS[x]['finish'] for x in SCENARIOS]==[9,12,10,12]
assert [SCENARIOS[x]['total'] for x in SCENARIOS]==[48000,56000,54000,58000]
assert SCENARIOS['baseline']['rows']=={'A':(0,2,0),'B':(2,6,0),'C':(2,5,1),'D':(6,8,0),'E':(8,9,0)}
def money(v):return f'{v:,}'
def title(k,z,e,lead):return '<div class="excel-title"><p class="kicker">PROJECT DELIVERY / '+k+'</p>'+b('h1',z,e)+p(*lead)+'</div>'
def file(f,z,e):return a(BASE+'files/'+f,z,e,' class="secondary" download')
def files(names):return '<div class="download-pair">'+''.join(file(f,z,e) for f,z,e in names)+'</div>'
TASK=('tasks.csv','任务原始表 CSV','Baseline tasks CSV')
BUD=('budget.csv','预算与剩余成本 CSV','Budget and remaining cost CSV')
EXP=('expenses.csv','已发生费用 CSV','Incurred expenses CSV')
RISK=('risks.csv','风险与问题登记 CSV','Risk and issue register CSV')
def nav(next_path=None):
    return '<nav class="excel-pager" aria-label="Lesson navigation">'+a(BASE,'← 课程总览','← Course overview',' class="secondary"')+(a(BASE+next_path,'下一课：预算与风险 →','Next: budget and risk →',' class="primary"') if next_path else a(BASE+'planning/','← 范围与进度','← Scope and schedule',' class="secondary"'))+'</nav>'
def shell(path,z,e,body,interactive=False):
    return commercial_shell(section='project-management',zh=z,en=e,canonical=PUBLIC+path,
        main_classes='shell excel-main pm-main',
        nav=[(BASE,'课程总览','Overview'),(BASE+'planning/','范围与进度','Scope & schedule'),(BASE+'control/','预算与风险','Cost & risk'),(BASE+'evidence/','证据与变更','Evidence & change')],
        footer=[('https://learn.light-year.space/','学习空间','Learning library'),('https://learn.light-year.space/career-roadmap/week-1/','返回第一周路线','Return to week 1'),('https://career.light-year.space/cases/rollout/','原设备交付案例','Original rollout case'),('#main','返回顶部 ↑','Back to top ↑')],
        body=body,styles=('/home/learn-sky.css','/learn/project-management/course.css?v=library-2',),
        scripts=('/learn/project-management/course.js?v=library-2',))
home=title('FIELD GUIDE','海外项目管理实战','Managing an overseas rollout',('练习从目标、验收和工作包出发，在进度出现危机后用可核算的数据向负责人提出决策。','Start with the outcome, deliverables and acceptance criteria. When a schedule slips, use audited numbers to recommend a decision.'))
home+='<div class="scope-note">'+p('本课沿用 Career 的虚构设备交付案例，所有费用为人民币，时间为自启动0时刻起算的工作日。数据用于学习，不是真实履历；忽略假日、资源冲突及跨时区沟通。','This fictional exercise extends the Career rollout case. Costs are in CNY; time is elapsed workdays from time zero. It is training, not employment history. Holidays, shared-resource conflicts and time zones are omitted.')+'</div>'
home+='<div class="pm-facts">'+''.join('<div><strong>'+n+'</strong>'+b('span',z,e)+'</div>' for n,z,e in [('10','交付截止 · 工作日','Workday deadline'),('55,000','执行预算上限 · 元','Execution cap · CNY'),('4,000','每日迟交损失 · 元','Loss per late day · CNY')])+'</div>'
home+='<div class="excel-grid">'+''.join('<article class="sheet route-card"><p class="kicker">'+tag+'</p>'+b('h2',z,e)+p(dz,de)+a(BASE+path,az,ae,' class="primary"')+'</article>' for tag,z,e,dz,de,path,az,ae in [('01 / 60–90 MIN','范围、责任与进度','Scope, ownership and schedule','工作分解、验收标准、RACI、依赖关系、关键路径与甘特图。用独立 Excel 工作簿复现。','Define deliverables, RACI and acceptance, calculate dependencies and the critical path, then reproduce the Gantt in your spreadsheet.','planning/','开始第一课 →','Start lesson 1 →'),('02 / 60–90 MIN','预算、风险与决策','Budget, risk and decisions','核对原始费用、计算完工预测，比较三个纠偏方案；完成风险登记与英文周报。','Reconcile source expenses, forecast completion costs, compare three recovery options, and write a risk register and project update.','control/','打开第二课 →','Start lesson 2 →'),('03 / PUBLIC DISCLOSURES','证据与变更控制','Evidence and change control','15条真实里程碑与40行披露，区分目标日期、已报道事实和证据缺口。两份离线工作簿。','Fifteen milestone records and 40 disclosure rows: distinguish target dates, reported events and evidence gaps. Two offline workbooks.','evidence/','开始第三课 →','Start lesson 3 →')])+'</div>'
home+=section('数据工作台','Download your project inputs',p('保留四份 CSV 原件，将其导入同一工作簿；Tasks 的 task 与 Budget/Expenses/Risks 的 task_id 是关联键。预算是计划，费用是已发生支出，两者不能相加当成实际费用。','Keep the four original CSVs and import them into one workbook. Tasks.task identifies a task; task_id links the budget, expenses and risks. A budget is a plan, not an expense.')+files([TASK,BUD,EXP,RISK]))
home+=section('你要真正做出的成果','What to produce yourself',p('第一周交付：Scope（范围、验收）、Tasks（进度、WBS、甘特图）、RACI（职责）、Budget/Expenses（对账）、Risks（登记）、Decision（决策单）。第二周把相同数据放进 SQL，独立复现汇总和延期任务查询。','Week 1: Scope (boundaries and acceptance), Tasks (schedule, WBS and Gantt), RACI (ownership), Budget/Expenses (reconciliation), Risks (register), and Decision (recommendation). In week 2, reproduce the totals and late-task queries in SQL on the same data.')+p('完成后能向别人解释为什么不能只看“已花了多少钱”和“某个任务提早结束”；文件必须由你自己运行、验证和撰写结论。','Be able to explain why spend to date and a single task finishing early are not enough to assess the whole project. Run the workbook and verify the results yourself; write your own conclusions.')+a('https://learn.light-year.space/career-roadmap/week-1/','回到四周路线第一周 →','Return to week 1 →',' class="step-link"'))
planning=title('01 / PLAN','范围、责任与进度','Scope, ownership and schedule',('目标：从空白工作簿建立能交接的基线；掌握为什么五项任务只要九个工作日。','Goal: produce a handover-ready baseline in a blank workbook and explain why five tasks need just nine workdays.'))
planning+=section('第一步：定义交付，而不是堆任务','1. Define deliverables before activities',p('业务目标：第10个工作日结束前将设备交接给本地运营团队，执行支出不超过55,000元。范围：场地确认、设备收货、本地培训、联调测试、移交签字；不包括长期运维、额外设备采购和未经批准的范围变化。项目协调与文档工作含在各工作包中。','Business objective: hand the equipment over to local operations by the end of workday 10, spending no more than CNY 55,000 on execution. Scope: site readiness, receipt, local training, integration tests and signed handover; ongoing maintenance, additional equipment and unapproved changes are out of scope. Coordination and paperwork are included in each work package.')+p('WBS（工作分解结构）按交付物拆层，不等于进度表。以下为本案例三组交付物和五个工作包；任务 A–E 是完成工作包的活动，里程碑是验收时点。','A work breakdown structure decomposes deliverables; it is not a schedule. Here three groups contain five work packages. Activities A–E produce those packages, while milestones are acceptance points.')+'<div class="wbs">'+''.join('<div class="wbs-branch">'+b('h3',z,e)+''.join(b('p',zz,ee) for zz,ee in items)+'</div>' for z,e,items in [('1. 准备','1. Preparation',[('1.1 场地确认单（A）','1.1 Site clearance (A)')]),('2. 部署','2. Deployment',[('2.1 到货收据（B）','2.1 Delivery receipt (B)'),('2.2 培训记录（C）','2.2 Training record (C)'),('2.3 联调签字（D）','2.3 Integration sign-off (D)')]),('3. 移交','3. Handover',[('3.1 最终验收（E）','3.1 Handover acceptance (E)')])])+'</div>'+table('交付物及验收示例','Deliverables and example acceptance criteria',[('ID','ID'),('验证条件','Verification')],[['A',('场地负责人确认到货与安装条件齐备','Site lead signs off availability and installation readiness')],['B',('按约定设备清单核对收货和外观','Receipt and condition checked against equipment list')],['C',('操作员完成必需培训并留有记录','Operators complete required training with records')],['D',('全部约定联调测试通过且签字','All agreed integration tests pass and are signed')],['E',('运营负责人接受移交文件、责任归属及遗留项','Operations lead accepts the handover pack, ownership and outstanding items')]])+p('不要写“搞定部署”作为验收标准。若测试标准或用户培训有变化，记录请求、影响、批准人，再更新基线；不擅自省略验收。','“Deployment done” is not an acceptance criterion. If testing or training requirements change, record the request, impact and approver before changing the baseline; do not quietly omit acceptance.'))
planning+=section('第二步：用 RACI 让每项工作有人负责','2. Ownership through RACI',p('R = 实际执行（Responsible），A = 对结果承担最终责任（Accountable），C = 需咨询（Consulted），I = 需告知（Informed）。此例每项只设一个 A；R 可以多个。A 不是任务代号 A，两者含义不同。','R = responsible for doing the work; A = accountable for the outcome; C = consulted; I = informed. Assign exactly one A per task in this exercise; multiple R roles are possible. The RACI letter A is not task A.')+table('角色矩阵 · 本案例建议','Responsibility matrix · example',[('任务','Task'),('项目负责人','Project lead'),('场地','Site'),('供应商','Supplier'),('培训','Trainer'),('联调','Integrator'),('运营','Operations')],[['A','A','R','C','I','C','I'],['B','A','C','R','I','I','I'],['C','A','I','I','R','C','C'],['D','A','C','C','C','R','I'],['E','R','I','I','I','C','A']])+p('项目负责人协调而不替代供应商；运营负责人是最终移交的 A。若责任矩阵出现两名 A，先明确授权，再讨论进度。','The project lead coordinates rather than taking over the supplier’s work. Operations is accountable for acceptance. If two roles claim final accountability, resolve the delegation before debating dates.'))
planning+=section('第三步：用前置关系计算关键路径','3. Calculate the critical path from dependencies',files([TASK])+p('下面所有依赖为完成后开始（Finish-to-start），各队可并行。把 CSV 导入名为 Tasks 的表，保留原始数据。另建 Schedule 工作表，A列任务ID、B列工期、C列最早开始 ES、D列最早完成 EF、E列最晚完成 LF、F列最晚开始 LS、G列总时差。A–E 分别位于第2–6行。','All dependencies are finish-to-start, with parallel teams. Import the CSV as Tasks and preserve it. On a Schedule sheet, use column A for ID, B for duration, C for earliest start (ES), D for earliest finish (EF), E for latest finish (LF), F for latest start (LS), and G for total float. Place A–E in rows 2–6.')+code('C2 = 0\nC3 = D2\nC4 = D2\nC5 = MAX(D3,D4)\nC6 = D5\nD2 = C2+B2    // fill D2:D6\nE6 = D6\nE5 = F6\nE4 = F5\nE3 = F5\nE2 = MIN(F3,F4)\nF2 = E2-B2    // fill F2:F6\nG2 = F2-C2    // fill G2:G6')+p('在 Excel 中实际输入等号后的公式（例如 C5 输入 =MAX(D3,D4)），正向推算 ES/EF，反向推算 LF/LS；这里以计划最早完工9天作为反推终点，C 有1天总时差。合同截止10天相对于项目基线另外有1天缓冲；不是每项任务都白送1天。','Enter the formulas after each cell reference (for instance, type =MAX(D3,D4) in C5). Work forward for ES/EF and backwards for LF/LS, using the earliest project finish of nine days for the backward pass. C has one day of total float. The contractual deadline provides a separate one-day project buffer; that is not one extra day for every task.')+table('基线结果（从0开始的工作日）','Baseline schedule (elapsed workdays from zero)',[('任务','Task'),('工期','Duration'),('ES','ES'),('EF','EF'),('LF','LF'),('LS','LS'),('时差','Float')],[[t,dur[t],x[0],x[1],x[1]+x[2],x[0]+x[2],x[2]] for t,x in SCENARIOS['baseline']['rows'].items()])+p('A→B→D→E 总长9，A→C→D→E 总长8，D 必须等 B 和 C 都完成，故关键路径是 A–B–D–E。现实项目可能有多条并列关键路径；并行还受资源与工作日历限制。','A→B→D→E takes nine days; A→C→D→E takes eight. D waits for both branches, so A–B–D–E is critical. Real projects may have several critical paths, and calendars or shared resources can constrain parallel work.'))
def gantt(data):
    return b('p','窄屏横向滑动图表；使用键盘可聚焦图表并按方向键。各任务左侧标出起止时刻。','On narrow screens, scroll horizontally; with a keyboard, focus the chart and use the arrow keys. Each task also shows its start and finish.',' class="gantt-scroll-hint"')+'<div class="gantt-wrap" role="region" tabindex="0" aria-label="Gantt chart"><div class="gantt">'+ '<div class="gantt-label">'+b('span','任务','Task')+'</div>'+''.join(f'<div class="gantt-day">{i}</div>' for i in range(1,13))+''.join('<div class="gantt-label"><strong>'+t+'</strong><small data-interval="'+t+'">'+str(x[0])+'–'+str(x[1])+'</small></div>'+''.join(f'<div class="gantt-cell{" critical" if x[2]==0 and x[0]<i<=x[1] else " scheduled" if x[0]<i<=x[1] else ""}{" deadline" if i==10 else ""}" data-task="{t}" data-day="{i}" aria-hidden="true"></div>' for i in range(1,13)) for t,x in data['rows'].items())+'</div></div><div class="gantt-legend"><span class="legend-critical"></span>'+b('span','关键任务','Critical task')+'<span class="legend-other"></span>'+b('span','非关键任务','Non-critical task')+'<span class="legend-deadline"></span>'+b('span','第10日截止','Day 10 deadline')+'</div>'
planning+=section('第四步：甘特图要能解释一天','4. Turn the schedule into a Gantt chart',p('表头填入1至12（每列代表一个工作日区间）。如果用 Excel，在 H1:S1 写1–12，选中 H2:S6，条件格式使用公式，按对应起止着色。示例第1天代表区间(0,1]，所以 A 在第1、2天着色。红色边界表示第10天结束，橙色关键路径，青色非关键任务。','Label columns 1–12, each representing one workday interval. In Excel, enter 1–12 in H1:S1, select H2:S6 and use formula-based conditional formatting. Day 1 denotes (0,1], so A occupies days 1 and 2. The red boundary is end of day 10; amber is critical and mint is non-critical.')+code('=AND(H$1>$C2,H$1<=$D2)')+gantt(SCENARIOS['baseline'])+p('基线在第9天完成，合同在第10天截止；C 的时差为1。进度图不是验收证明：同时保留每个里程碑的签字/记录字段。','The baseline finishes on day 9 against a day-10 deadline; C has one day of float. A schedule chart is not acceptance evidence: include a sign-off or evidence field for each milestone.'))
planning+=section('独立完成再展开','Try it yourself before revealing the answers',reveal('1. 若 C 原工期从3变为4，关键路径是否变化？','1. What if C grows from 3 to 4 days?','总工期仍9天，但两条分支等长，C 的总时差变为0，两条路径都关键。','The finish is still day 9, but both branches have equal length. C’s float falls to zero and both paths are critical.')+reveal('2. B 延迟3天，新完工时点？','2. B is delayed by 3 days. When does the project finish?','B工期由4变为7，EF=2+7=9，D从9到11，E从11到12。与原基线相比推迟3天，与合同截止相比迟2天。','B now takes seven days and finishes at 2+7=9. D runs 9–11 and E 11–12. This is three days after the baseline, but only two days after the contractual deadline.')+reveal('3. 供应商提出免去部分联调来抢进度，如何处理？','3. The supplier proposes dropping some integration tests. What should you do?','先确认是否改变验收范围，记录对质量、操作与风险的影响，取得授权人明确批准。不能自己删掉测试来换进度；没有批准，仍按原验收要求。','Identify whether this changes acceptance scope, record the effects on quality, operations and risk, and obtain explicit approval. Do not unilaterally trade tests for schedule savings.'))
planning+=nav('control/')
control=title('02 / CONTROL','预算、风险与决策','Budget, risk and decisions',('第5个工作日末发现供应商晚到三天。你要同时保护预算、时间与质量，给出可核算的决策。','At the end of workday 5, the supplier reports a three-day delay. Protect cost, schedule and acceptance quality, then provide an auditable recommendation.'))
control+=section('第一步：实际、剩余与完工预测','1. Reconcile incurred cost and forecast',files([BUD,EXP])+p('把 budget.csv 与 expenses.csv 分别导入名为 Budget、Expenses 的 Excel 表。预算 baseline_cny 是所有阶段最初计划支出；remaining_base_cny 是第5天末预计未来还要支出的金额，不含加急和迟交损失。amount_cny 是本例已经发生的直接成本，不等于现金支付余额，也不等于工作完成比例。','Import budget.csv and expenses.csv into Excel tables named Budget and Expenses. baseline_cny is the original full-task budget; remaining_base_cny is the estimated future base cost at the end of day 5, excluding recovery charges and late losses. amount_cny is incurred direct expenditure in this case, not cash unpaid or percentage of work completed.')+p('先核对 Expenses 费用ID唯一、日期不晚于第5天、task_id 均存在。将各任务的累计实际填入 Budget 新列 actual_cny，算 base_eac_cny（预测总支出）和 variance_cny（预测－基线，正数表示超原计划）。','Check for unique expense IDs, posted days no later than day 5 and valid task references. In Budget add actual_cny, base_eac_cny (estimated final execution cost) and variance_cny (forecast minus baseline; positive means overspend).')+code('=SUMIFS(Expenses[amount_cny],Expenses[task_id],[@task_id])\n=[@actual_cny]+[@remaining_base_cny]\n=[@base_eac_cny]-[@baseline_cny]')+table('第5天末成本对账（元）','Cost reconciliation at end of day 5 (CNY)',[('任务','Task'),('基线','Baseline'),('实际','Incurred'),('剩余','Remaining'),('完工预测','Forecast')],[[x['task_id'],money(int(x['baseline_cny'])),money(sum(int(y['amount_cny']) for y in expenses if y['task_id']==x['task_id'])),money(int(x['remaining_base_cny'])),money(int(x['baseline_cny']))] for x in budget]+[['Total',money(base),money(actual),money(remaining),money(actual+remaining)]])+p('31,000 已发生 + 17,000 预计剩余 = 48,000 基础完工预测。55,000 是预算上限，不是已批准的每项支出明细；剩余可用空间为7,000。未获得完整费用数据时不能默认缺项为零；这里 D/E 为0是因为本题明确尚未发生。','CNY 31,000 incurred + 17,000 estimated to complete = base forecast of 48,000. The 55,000 cap is not a line-by-line approval; there is 7,000 of headroom. Never assume a missing expense is zero; D/E are zero here because the case specifies no work has incurred cost yet.'))
labels={'baseline':('原基线（对照）','Original baseline (reference)'),'hold':('延期后不加急','Delay, no recovery'),'vendor':('供应商加急','Expedite supplier'),'training':('缩短培训','Shorten training')}
def select():
    return '<label class="scenario-label" for="pm-scenario">'+b('span','选择方案','Choose a scenario')+'</label><select id="pm-scenario">'+''.join(b('option',*label,f' value="{s}"'+(' selected' if s=='hold' else '')) for s,label in labels.items())+'</select>'
control+=section('第二步：项目决策台','2. The decision desk',p('三个互斥的恢复方案都从 B 延迟3天开始：不加急；支付6,000将 B 新工期从7减到5天；支付2,000将 C 从3减到1天。C 在第5天末培训已完成，因此“缩短培训”在此检查点只是一个对照反事实方案（原 Career 案例中的备选），并不是现在可以回头执行的方案。选项仅作算术比较；批准加急前需确认供应商能实际做到。','Three mutually exclusive comparisons start from a three-day supplier delay: no recovery; pay 6,000 to reduce B from seven to five days; or pay 2,000 to reduce C from three to one. C has already completed by the end-of-day-5 checkpoint, so shortened training is a counterfactual comparison carried over from the original Career case, not an actionable option now. The figures are scenario arithmetic; confirm the supplier can deliver before authorising recovery.')+select()+'<div class="scenario-metrics" aria-live="polite">'+''.join('<div>'+b('span',z,e)+f'<strong id="metric-{key}">{money(SCENARIOS["hold"][key])}</strong></div>' for key,z,e in [('finish','完工 · 工作日','Finish · workday'),('late','迟交 · 工作日','Late · workdays'),('direct','执行预测 · 元','Execution forecast · CNY'),('headroom','预算余量 · 元','Cap headroom · CNY'),('loss','迟交损失 · 元','Service loss · CNY'),('total','比较总成本 · 元','Comparison total · CNY')])+'</div>'+gantt(SCENARIOS['hold'])+table('各方案的固定算术（工作日、元）','Scenario arithmetic (workdays and CNY)',[('方案','Scenario'),('完工','Finish'),('执行成本','Execution'),('迟交损失','Late loss'),('比较总成本','Comparison total')],[[labels[s],x['finish'],money(x['direct']),money(x['loss']),money(x['total'])] for s,x in SCENARIOS.items()])+p('在 Excel 的 Scenario 表设四行计划，按公式重算。迟交损失=MAX(0,完工日−10)×4,000；预算余量=55,000−执行预测；比较总成本=执行预测+迟交损失。损失是外部服务影响，单独列示，不计入执行预算。','Recreate the four rows on a Scenario sheet. Late loss = MAX(0, finish − 10) × 4,000; headroom = 55,000 − execution forecast; comparison total = execution forecast + late loss. The service loss is an external impact, shown separately from the execution cap.')+code('late_days = MAX(0,finish_day-10)\nexecution_forecast = incurred+remaining_base+recovery_cost\nheadroom = 55000-execution_forecast\ncomparison_total = execution_forecast+late_days*4000')+p('只比较执行成本会错选“不加急”：它看起来最便宜48,000，但迟2天，综合56,000。供应商加急执行54,000，综合54,000，预算余1,000，且满足第10天截止。缩短培训不改变 B 的瓶颈，综合58,000。','Comparing execution alone would choose the 48,000 hold option, but it arrives two days late and costs 56,000 in total. Expediting the supplier costs 54,000, leaves 1,000 headroom and meets the day-10 deadline. Shortening training does not relieve the bottleneck and costs 58,000 overall.'))
control+=section('第三步：写风险登记与升级条件','3. Record risks, issues and escalation',files([RISK])+p('风险是尚未确定发生的事件；问题是已经发生的情况。B 的三天延期已经确认，所以 R01 的状态是 issue。不要给已发生的事件虚构概率。R02、R03 仍属 open，先向负责人收集概率/影响信息，每条登记触发条件、影响、责任人、响应和复核时点。','A risk is an uncertain future event; an issue has occurred. The supplier delay is confirmed, so R01 is an issue. Do not fabricate a probability for an event that has already materialised. R02/R03 remain open; obtain probability/impact evidence from owners and record a trigger, effect, owner, response and review point.')+table('风险与问题登记示例','Example risk and issue log',[('事件','Event'),('触发','Trigger'),('负责人','Owner'),('应对','Response')],[[('B 到货延期（问题）','B delivery delay (issue)'),('供应商确认新 ETA','Supplier confirms revised ETA'),('供应商负责人','Supplier lead'),('确认加急报价与书面到货承诺','Confirm expedite quote and written delivery promise')],[('D 联调失败','D integration failure'),('测试不符合标准','Test outside acceptance limits'),('联调负责人','Integration lead'),('保留验收清单与返工预案','Retain acceptance checklist and rework plan')],[('E 无授权签字人','E approver unavailable'),('负责人出差且无代理','Approver away, no delegate'),('项目负责人','Project lead'),('第9天前确认授权代理','Confirm authorised deputy before day 9')]])+p('需要概率影响矩阵时，应先说明分级标准（例如低/中/高及各自对应的影响范围），再由团队依据证据评估。当前没有概率数据，不计算期望损失；先用可观察的最好、最坏情景。','If a probability-impact matrix is needed, define what low, medium and high mean, including impact ranges, then ask owners to assess them from evidence. No probabilities are supplied here, so do not calculate expected loss; state the observable best and worst cases instead.'))
control+=section('独立练习：给决策者一页报告','Independent exercise: a one-page decision brief',reveal('1. 迟交损失只有每工作日2,000元，纯经济比较还应该加急吗？','1. If late loss is only 2,000 per day, does the economic comparison still favour expediting?','不加急48,000+4,000=52,000；加急54,000，单看成本不加急更便宜。经济临界点为6,000÷2=3,000元/天。但合同仍要求第10天交付，需另行处理承诺与客户关系，不能擅自迟交。','Hold costs 48,000+4,000=52,000; expedite costs 54,000, so hold is cheaper on cost alone. Break-even is 6,000÷2=3,000 per day. But the day-10 commitment remains; handle contractual and customer implications independently.')+reveal('2. 如果加急付费后仍迟交2天且费用不可退呢？','2. What if the paid expedite fails, is non-refundable and delivery is still two days late?','执行预测54,000（预算内），服务损失8,000，比较总成本62,000，比不加急56,000多6,000。应核实书面承诺、退款条款及运单，必要时升级批准人；不能凭空设成功概率。','Execution costs 54,000 (within cap), service loss is 8,000, and comparison total is 62,000, or 6,000 above hold. Verify commitments, refund conditions and shipping evidence; escalate if necessary. Do not invent a probability of success.')+reveal('3. 写一段英文周报，明确决策请求和下一次检查。','3. Write an English weekly update with a decision request and a checkpoint.','示范（用于比较，不要照抄自己的作品）：At the end of day 5, direct costs stand at CNY 31,000. Without recovery, handover is forecast for day 12. I recommend conditional approval of CNY 6,000 for supplier expediting, subject to written delivery confirmation by day 7. We retain all acceptance tests and will escalate any missed confirmation.','Model for comparison, not a résumé claim: At the end of day 5, direct costs stand at CNY 31,000. Without recovery, handover is forecast for day 12. I recommend conditional approval of CNY 6,000 for supplier expediting, subject to written confirmation of delivery by day 7. We retain all acceptance tests and will escalate any missed confirmation.')+p('自查：事实及检查点、可复现的进度与预算、三个选项与不可执行反事实、推荐、批准条件、下一次检查、风险和局限。先写中文再独立写自然英文；准确比华丽重要。','Review your brief for the checkpoint facts, reproducible schedule and budget, three comparisons including the counterfactual, recommendation, approval condition, next check, risks and limits. Draft in Chinese and then write your own natural English version. Accuracy matters more than ornament.'))
control+=section('延伸学习','Further reading',p('项目管理研究院（PMI）的公开文章帮助区分工作分解、活动顺序与风险，不必先掌握整套认证术语。','PMI’s public reading explains work breakdown, activity sequencing and risk. You do not need to master an entire certification vocabulary first.')+'<ul class="references"><li>'+a('https://www.pmi.org/learning/library/developing-elaborating-work-breakdown-structures-7241','PMI · 工作分解结构','PMI · Developing effective work breakdown structures')+'</li><li>'+a('https://www.pmi.org/learning/library/2019/04/07/15/30/moving-work-breakdown-structure-critical-path-6978','PMI · 从WBS到关键路径','PMI · From WBS to the critical path')+'</li><li>'+a('https://www.pmi.org/learning/library/mistakes-made-managing-project-risks-6239','PMI · 常见项目风险管理错误','PMI · Common risk management mistakes')+'</li></ul>'+a('https://learn.light-year.space/excel/','补充 Excel 数据整理与分析 →','Practise Excel cleaning and analysis →',' class="step-link"'))
control+=a(BASE+'evidence/','第三课：真实项目证据与变更控制 →','Lesson 3: real project evidence and change control →',' class="step-link"')+nav()

from pm_evidence_lesson import make_evidence
evidence=make_evidence(title,p,a,section,code,reveal,table,files,b,BASE)
JS='''/* Generated from the same schedule and expense inputs as the lesson. */
(() => {
  'use strict';
  const data = '''+json.dumps(SCENARIOS,separators=(',',':'))+''';
  const select = document.getElementById('pm-scenario');
  if (!select) return;
  const fmt = new Intl.NumberFormat('en-US');
  function render(){
    const s=data[select.value]; if(!s)return;
    for(const key of ['finish','late','direct','headroom','loss','total']) document.getElementById('metric-'+key).textContent=fmt.format(s[key]);
    for(const el of document.querySelectorAll('[data-interval]')){ const [start,end]=s.rows[el.dataset.interval]; el.textContent=start+'–'+end; }
    for(const el of document.querySelectorAll('.gantt-cell[data-task]')){
      const [start,end,float]=s.rows[el.dataset.task], day=Number(el.dataset.day);
      el.classList.toggle('critical',start<day&&day<=end&&float===0);
      el.classList.toggle('scheduled',start<day&&day<=end&&float!==0);
    }
  }
  select.addEventListener('change',render);
  render();
})();
'''
JS+=r'''
/* Project management's opt-in study folio. The shared commercial course controller,
   authored lesson content and translated course links remain intact. */
(() => {
  const body=document.body, old=document.querySelector('header.ly-mast'), course=old?.querySelector('nav'), language=document.getElementById('language'),intro=document.querySelector('#main .excel-title');
  if(body.dataset.section!=='project-management'||!old||!course||!language||!intro||body.dataset.learnSky)return;
  body.dataset.learnSky='course';
  const sky=document.createElement('div');sky.className='library-sky';sky.setAttribute('aria-hidden','true');
  sky.innerHTML='<div class="library-nebula"></div><div class="library-cloudlight"></div><div class="library-starlight"></div><div class="library-nearstars"></div>';
  body.prepend(sky);
  const mast=document.createElement('header');mast.className='library-mast';
  mast.innerHTML='<div class="library-navwrap"><a class="brand library-brand" href="https://www.light-year.space/"><img src="/home/star.svg" width="42" height="42" alt=""><span>Light-year</span></a><nav id="library-nav" aria-label="Learning navigation"><a data-library-link="bookmarks"></a><a data-library-link="roadmap"></a><a data-library-link="courses"></a></nav><div class="library-tools"><button id="library-menu" type="button" aria-controls="library-nav" aria-expanded="false" aria-label="导航菜单"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M2.5 6h19m-19 6h19m-19 6h19"/></svg></button></div></div>';
  mast.querySelector('.library-tools').prepend(language);
  const sub=document.createElement('div');sub.className='shell course-subnav';course.classList.add('course-nav');sub.append(course);
  old.replaceWith(mast,sub);
  const publicLearn=location.hostname==='learn.light-year.space',root=publicLearn?'/':'/learn/';
  const norm=p=>p.replace(/^\/learn\//,'/').replace(/index\.html$/,'');
  for(const a of course.querySelectorAll('a[href]'))if(norm(new URL(a.href).pathname)===norm(location.pathname))a.setAttribute('aria-current','page');
  function sync(){
    const zh=document.documentElement.lang.startsWith('zh'),edition=root+(zh?'zh/':'');
    const links=[['bookmarks',zh?'书签':'Bookmarks',edition+'#bookmarks'],['roadmap',zh?'路线':'Roadmap',root+'career-roadmap/'],['courses',zh?'藏书':'Library',edition+'#courses']];
    for(const [id,label,href] of links){const a=mast.querySelector('[data-library-link="'+id+'"]');a.textContent=label;a.href=href}
    mast.querySelector('#library-nav').setAttribute('aria-label',zh?'学习导航':'Learning navigation');
    course.setAttribute('aria-label',zh?'课程导航':'Course navigation');
  }
  new MutationObserver(sync).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  addEventListener('pageshow',sync);sync();
  const footer=document.querySelector('footer.shell');
  if(footer){footer.className='shell library-footer';footer.innerHTML='<span>© <span id="year">'+new Date().getFullYear()+'</span> Isaac Cheney</span>'}
  const actions=document.createElement('div');actions.className='folio-sky-actions';
  actions.innerHTML='<button class="library-sky-toggle" id="library-sky-toggle" type="button" aria-pressed="false" hidden><svg aria-hidden="true" viewBox="0 0 16 16"><path class="sky-pause" d="M4 2h3v12H4zM9 2h3v12H9z"/><path class="sky-play" d="M4 2l10 6L4 14z"/></svg><span>暂停星光</span></button>';
  intro.append(actions);
  const motion=document.createElement('script');motion.src='/home/learn-sky.js?v=course-1';document.head.append(motion);
})();
'''
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    generated={'index.html':shell('','海外项目管理实战','Managing an overseas rollout',home),'planning/index.html':shell('planning/','范围、责任与进度','Scope, ownership and schedule',planning),'control/index.html':shell('control/','预算、风险与决策','Budget, risk and decisions',control,True),'evidence/index.html':shell('evidence/','真实项目：证据与变更','Real projects: evidence and change',evidence),'course.js':JS}
    for name,body in generated.items():
        dest=OUT/name
        if args.check:assert dest.read_text(encoding='utf-8')==body,name
        else:dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(body,encoding='utf-8')
    for filename in FILES:
        path=OUT/'files'/filename
        if args.check:assert path.read_bytes()==(SRC/filename).read_bytes(),filename
        else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((SRC/filename).read_bytes())
    ev.verify_source()
    print('Project delivery: 4 pages, 4 original fictional CSVs, verified baseline + 3 comparisons, real evidence lesson.')
if __name__=='__main__': main()
