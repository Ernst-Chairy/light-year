"""Generate bilingual Python lessons and deterministic practice archive."""
from __future__ import annotations
import argparse, html, io, sys, tempfile, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'python-src'; OUT=ROOT/'learn/python'; BASE='/learn/python/'
sys.path.insert(0,str(SRC))
from solution import analyse,reconcile,load
import pandas as pd

def h(s): return html.escape(str(s),quote=True)
def b(tag,z,e,attr=''):return f'<{tag} data-en="{h(e)}"{attr}>{h(z)}</{tag}>'
def p(z,e):return b('p',z,e)
def a(url,z,e,attr=''):return f'<a href="{h(url)}" data-en="{h(e)}"{attr}>{h(z)}</a>'
def section(z,e,body,id=''):return '<section class="sheet"'+(f' id="{h(id)}"' if id else '')+'>'+b('h2',z,e)+body+'</section>'
def code(s):return '<pre class="formula" tabindex="0"><code>'+h(s.strip())+'</code></pre>'
def table(df):
    values=df.astype(object).where(pd.notna(df),'NA')
    return b('p','窄屏表格可横向滑动。','Scroll wide tables on narrow screens.',' class="sql-scroll-hint"')+'<div class="table-wrap" tabindex="0" role="region" aria-label="Data table"><table><thead><tr>'+''.join('<th scope="col">'+h(c)+'</th>' for c in values.columns)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+h(v)+'</td>' for v in row)+'</tr>' for row in values.itertuples(index=False,name=None))+'</tbody></table></div>'
def title(num,z,e,lead):return '<div class="excel-title"><p class="kicker">BUSINESS PYTHON / '+num+'</p>'+b('h1',z,e)+p(*lead)+'</div>'
def exercise(id,z,e,prompt,steps,source,result,explanation):
    return section(z,e,p(*prompt)+'<details>'+b('summary','展开思路、代码与结果','Reveal method, code and results')+p(*steps)+'<div class="query-toolbar">'+b('button','复制 Python','Copy Python',' type="button" class="secondary copy-sql"')+'<span class="copy-feedback" role="status"></span></div>'+code(source)+result+p(*explanation)+'</details>',id)
rooms=[('basics/','基础与读取','Foundations and import'),('quality/','数据质量与关联','Cleaning and joins'),('report/','指标、图表与导出','Metrics and reporting')]
def shell(path,z,e,body):
    nav=a(BASE,'总览','Overview')+''.join(a(BASE+k,z,e) for k,z,e in [('basics/','读取','Import'),('quality/','清洗关联','Clean & join'),('report/','指标导出','Report')])
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#080e1d"><title>{h(z)} · Light-Year Learn</title><meta name="description" content="{h(z+' / '+e)}"><link rel="canonical" href="https://learn.light-year.space/python/{path}"><link rel="icon" href="/home/star.svg" type="image/svg+xml"><style id="python-critical">body[data-section=python]{{overflow-wrap:anywhere}}.python-main .formula,.python-main .table-wrap{{box-sizing:border-box;min-width:0;max-width:100%;overflow-x:auto}}.python-main .formula,.python-main .formula code{{white-space:pre-wrap;overflow-wrap:anywhere}}.python-main .cost-chart svg{{max-width:100%;height:auto}}</style><link rel="stylesheet" href="/learn/portal.css"><link rel="stylesheet" href="/learn/excel/course.css"><link rel="stylesheet" href="/learn/python/course.css"><link rel="stylesheet" href="/home/design.css"><script defer src="/learn/excel/course.js"></script><script defer src="/learn/python/course.js"></script></head>
<body data-section="python" data-title-zh="{h(z)}" data-title-en="{h(e)}"><a class="skip" href="#main" data-en="Skip to content">跳到内容</a><header class="header shell ly-mast"><a class="brand ly-brand" href="https://learn.light-year.space/"><img src="/home/star.svg" width="35" height="35" alt="">Light-Year <small> / LEARN</small></a><nav aria-label="Course navigation">{nav}</nav><button type="button" id="language" aria-label="Switch to English">EN</button></header><main class="shell excel-main sql-main python-main" id="main">{body}</main><footer class="shell footer">{a('https://learn.light-year.space/','学习空间','Learning library')}{a('https://learn.light-year.space/career-roadmap/week-3/','第三周学习路线','Week 3 pathway')}{a('https://learn.light-year.space/sql/','SQL 经营实战','SQL practice')}</footer></body></html>'''
def pager(path,z,e):
    return '<nav class="excel-pager" aria-label="Lesson navigation">'+a(BASE,'← 课程总览','← Overview',' class="secondary"')+a(path,z,e,' class="primary"')+'</nav>'
def downloads():
    return '<div class="download-pair">'+a(BASE+'files/python-practice.zip','下载完整实践包（ZIP）','Download the complete practice pack (ZIP)',' class="primary" download')+a('https://learn.light-year.space/sql/','返回 SQL 对照课 →','Compare with the SQL course →',' class="secondary"')+'</div>'
def facts(items):
    return '<div class="sql-facts">'+''.join('<div><strong>'+h(n)+'</strong>'+b('span',z,e)+'</div>' for n,z,e in items)+'</div>'
def chart(cost):
    # SVG uses the calculated whole-CNY values. Baseline marker coincides with forecast here.
    rects=[]
    for i,row in enumerate(cost.itertuples(index=False)):
        x=84+i*110
        actual=int(row.actual_cny);remaining=int(row.remaining_base_cny);base=int(row.baseline_cny)
        scale=192/30000
        aheight=actual*scale; rheight=remaining*scale
        rects += [f'<rect x="{x}" y="{220-aheight:.2f}" width="49" height="{aheight:.2f}" rx="2" fill="#54b8a9"/>',
                  f'<rect x="{x}" y="{220-aheight-rheight:.2f}" width="49" height="{rheight:.2f}" rx="2" fill="#7593b4"/>',
                  f'<line x1="{x-5}" x2="{x+54}" y1="{220-base*scale:.2f}" y2="{220-base*scale:.2f}" stroke="#e0e8f0" stroke-width="3"/>',
                  f'<text x="{x+24.5}" y="{210-aheight-rheight:.2f}" text-anchor="middle" fill="#e9edf4" font-size="17">{(actual+remaining)/1000:g}</text>',
                  f'<text x="{x+24.5}" y="251" text-anchor="middle" fill="#b9cce1" font-size="18">{h(row.task_id)}</text>']
    grid=''.join(f'<line x1="47" x2="600" y1="{220-v*192/30:.0f}" y2="{220-v*192/30:.0f}" stroke="#adc6df24"/><text x="38" y="{224-v*192/30:.0f}" text-anchor="end" fill="#b6c9dd" font-size="13">{v}</text>' for v in [0,10,20,30])
    return '<figure class="cost-chart"><svg viewBox="0 0 640 265" role="img" aria-label="Calculated incurred and remaining cost by task, CNY thousands">'+grid+''.join(rects)+'</svg><figcaption>'+b('span','● 已发生费用','● Incurred',' class="legend actual"')+b('span','● 预计剩余','● Remaining',' class="legend remaining"')+b('span','— 原预算','— Baseline',' class="legend baseline"')+p('单位：千元人民币；柱高为完工预计成本。本案例各任务预计成本恰与原预算相同。','CNY thousands; bar height is forecast completion cost. In this case each forecast equals its budget.')+'</figcaption></figure>'

def build():
    raw=(ROOT/'pm-src/expenses.csv').read_text(encoding='utf-8')
    packet={'data/tasks.csv':(ROOT/'pm-src/tasks.csv').read_bytes(),'data/budget.csv':(ROOT/'pm-src/budget.csv').read_bytes(),
            'data/expenses_raw.csv':(raw+raw.splitlines()[1]+'\n').encode(),'data/snapshot.csv':(ROOT/'sql-src/snapshot.csv').read_bytes(),
            'data/rollout.sql':(ROOT/'learn/sql/files/rollout.sql').read_bytes()}
    for name in ('README.md','requirements.txt','starter.py','solution.py'):packet[name]=(SRC/name).read_bytes()
    with tempfile.TemporaryDirectory() as t:
        base=Path(t)
        for name,content in packet.items():
            target=base/name;target.parent.mkdir(exist_ok=True);target.write_bytes(content)
        cost,daily,totals=analyse(base/'data');reconcile(base/'data',cost,totals)
        tasks,budget,expenses_raw,expenses,snapshot=load(base/'data')
    assert list(totals.values())==[6,5,3,48000,31000,17000,48000,7000,12,2,8000]
    archive=io.BytesIO()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for name,content in sorted(packet.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,12,30,0,0,0));info.external_attr=0o100644<<16
            z.writestr(info,content)
    home=title('FIELD GUIDE','Python 经营分析实战','Python for business analysis',('数据接手、清洗、关联、核对和汇报。延续项目管理与 SQL 的设备交付案例，写出可重新执行的分析脚本，并用 Excel 复核结果。','Take ownership of data: import, clean, join, reconcile and report. Build a reproducible pipeline on the project-delivery and SQL case, then cross-check the results in Excel.'))
    home+='<div class="scope-note">'+p('所有项目数据为原创合成样本。代码实际运行、结果经 pandas 和 SQLite 对账；网页只展示教学结果和可复制代码，不在浏览器执行用户输入。完整练习包可离线分析（首次安装依赖需要联网）。','All project data are fictional. The reference code is executed and reconciled with SQLite. The web lesson displays results and copyable code, not a remote Python execution service. The downloaded exercises run offline after dependencies are installed.')+'</div>'
    home+=facts([(3,'独立实战课','Practical lessons'),(5,'任务成本对账','Reconciled tasks'),(4,'可复现导出成果','Exported results')])
    desc=[('01 / 45–60 MIN','列表、字典、函数、路径、DataFrame与读取。','Lists, dictionaries, functions, paths, DataFrames and import.'),('02 / 60–90 MIN','重复记录、缺失、转换、分组、合并和重复预算。','Duplicates, missing values, conversion, grouping, joins and double-counting.'),('03 / 60–90 MIN','累计费用、透视、预算与预计成本、导出和SQL对账。','Running costs, pivot tables, forecasts, export and SQL reconciliation.')]
    home+='<div class="sql-lessons">'+''.join('<article class="sheet route-card"><p class="kicker">'+num+'</p>'+b('h2',z,e)+p(dz,de)+a(BASE+path,'进入本课 →','Open lesson →',' class="primary"')+'</article>' for (path,z,e),(num,dz,de) in zip(rooms,desc))+'</div>'
    home+=section('先建立本地练习环境','Set up your local environment',downloads()+p('把 ZIP 解压到一个新文件夹。在 Windows PowerShell 打开该文件夹，Python 3.10–3.13；第一步创建隔离环境，第二步安装本课实际测试过的依赖，然后运行 starter.py。无需修改系统执行策略，也不需要管理员权限。','Extract the ZIP into a new folder and open PowerShell there. Use Python 3.10–3.13. Create an isolated environment, install the tested dependencies, then run starter.py. No PowerShell execution-policy change or administrator access is needed.')+code(r'python --version'+'\n'+r'python -m venv .venv'+'\n'+r'.\.venv\Scripts\python.exe -m pip install -r requirements.txt'+'\n'+r'.\.venv\Scripts\python.exe starter.py')+p('若 python 命令不存在而 py 可用，第一步改用 py -m venv .venv。macOS/Linux 后两步使用 .venv/bin/python。解题完成后，再运行 solution.py；默认创建 output 文件夹。再次运行时通过 --out output-2 保留旧结果。','If python is unavailable but py works, create the environment with py -m venv .venv. On macOS/Linux use .venv/bin/python for the last two commands. Work through the exercises before running solution.py; it creates an output folder. Use --out output-2 for another run, preserving earlier results.'))
    home+=section('同一份案例，不同分析工具','Same project, different analytical tools',p('原项目5项任务、预算表、第5日检查点和 SQL 数据库保持不变。只在 Python 原始费用表末尾添入一条已知重复 X01，模拟导入故障。去重后恢复原5条费用；不是把未知费用任意删去。','The same five tasks, budgets, day-5 snapshot and SQL reference are unchanged. A known duplicate of X01 is appended only to the Python raw expense ledger to simulate an ingest fault. Cleaning restores the original five expenses; it does not arbitrarily delete financial records.')+facts([(6,'原始费用行','Raw expense rows'),(5,'去重后费用','Unique expenses'),(3,'实际完成日缺失','Missing actual finish')])+p('实际完成日缺失就是尚未完成。费用台账已知完整至第5日，所以没有费用的任务可将聚合金额记为0；不能把真实数据的缺失金额默认为0。','A missing actual finish means unfinished. The day-5 ledger is stipulated complete, so tasks with no expense rows can have zero incurred cost. Do not assume missing monetary values in real data are zero.')+a('https://learn.light-year.space/project-management/','查看交付项目背景','Review the delivery project',' class="step-link"'))
    home+=section('下一步：四国市场研究','Next: a four-market study',p('这三课先建立可复现技能，第三周的第二项目另选越南、印度尼西亚、泰国、马来西亚的同产品进口指标。真实贸易数据须固定HS版本、报告国、伙伴（世界合计与双边不能重复）、流向、年份及币种；未知和不完整数据要列出，不以虚构金额填充。','These lessons establish reusable skills. The second week-3 project then selects comparable product-import indicators for Viet Nam, Indonesia, Thailand and Malaysia. Keep the HS revision, reporter, partner (world totals and bilateral figures must not be double-counted), flow, year and currency consistent. Record missing or incomplete data rather than inventing values.')+a('https://learn.light-year.space/career-roadmap/week-3/','返回第三周具体学习安排 →','Return to the six week-3 sessions →',' class="primary"'))
    home+=section('官方资料与视频','Official documentation and video','<ul class="references">'+''.join('<li>'+a(u,z,e)+'</li>' for u,z,e in [('https://docs.python.org/3/tutorial/','Python 官方教程','Python tutorial'),('https://pandas.pydata.org/docs/getting_started/intro_tutorials/','pandas 官方实战入门','pandas introductory tutorials'),('https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html','pandas merge 与验证参数','pandas merge and cardinality validation'),('https://pandas.pydata.org/docs/user_guide/missing_data.html','pandas 缺失值','pandas missing data'),('https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.bar.html','Matplotlib 柱图','Matplotlib bar charts'),('https://www.bilibili.com/video/BV1UJ411A7Fs/','B站：pandas 入门到实战','Bilibili: pandas course (Chinese)')])+'</ul>')
    basics=title('01','基础与读取','Foundations and import',('先从三种容器理解数据，再读入一张能检验的项目费用表。','Start with three basic containers, then import a project expense ledger you can verify.'))
    basics+=section('列表、字典与函数','Lists, dictionaries and functions',p('列表适合有序记录，字典适合以名称访问值；函数把逻辑变成可重复调用的步骤。Python 从0开始索引，return 返回结果而不是打印结果。','A list keeps ordered records; a dictionary lets you look up named values. A function turns logic into a repeatable operation. Python indexes from zero; return passes a value back rather than printing it.')+code('costs = [3000, 2000, 20000, 4000, 2000]\nproject = {"deadline": 10, "finish": 12}\ndef late_days(finish, deadline):\n    return max(0, finish - deadline)\nprint(sum(costs))\nprint(late_days(project["finish"], project["deadline"]))')+p('输出 31000 和 2：一笔笔费用累计，预测完工日与合同截止日之差不可能小于0。这里尚未读取文件。','This prints 31000 and 2: total individual expenses, and forecast lateness floored at zero. No file has been read yet.'))
    basics+=exercise('import','练习 1：读取并观察粒度','Exercise 1: read and inspect the grain',('在练习包文件夹运行 Python。读取原始费用表，观察行列、字段和类型：6行是否意味着6笔真实费用？','Run Python in the extracted practice folder. Inspect rows, columns and types: do six rows necessarily mean six different expenses?'),('先 import pandas as pd，Path 连接文件路径。shape 是属性而非函数；head() 只预览，不改变原表。','Import pandas as pd and construct paths with Path. shape is a property, not a function; head() previews without modifying the table.'),'from pathlib import Path\nimport pandas as pd\ndata = Path("data")\nraw = pd.read_csv(data / "expenses_raw.csv")\nprint(raw.shape)\nprint(raw.head(6))',facts([(6,'行','Rows'),(5,'列','Columns'),(5,'唯一费用编号','Unique expense IDs')])+table(expenses_raw),('6行中 X01 完全重复，编号唯一值只有5个。先查看再决定清洗。','X01 is an exact duplicate, leaving five unique IDs. Inspect before deciding what to clean.'))
    basics+=exercise('missing','练习 2：实际完成日','Exercise 2: actual completion dates',('读取快照，找出实际完成日还没有记录的任务。这里的空白不是“第0天完成”。','Read the checkpoint and find tasks without actual completion dates. A blank does not mean finished on day zero.'),('用 read_csv 的 dtype 保存可空整数，isna() 返回逐行布尔值，loc 用布尔条件筛行并选择列。','Use read_csv with a nullable integer dtype, isna() for a Boolean mask, and loc for row filtering and column selection.'),'snap = pd.read_csv(data / "snapshot.csv",\n                   dtype={"actual_finish_day": "Int64"})\nprint(snap.loc[snap["actual_finish_day"].isna(),\n               ["task_id", "status", "forecast_finish_day"]])',table(snapshot.loc[snapshot.actual_finish_day.isna(),["task_id","status","forecast_finish_day"]]),('B、D、E尚无实际完工日；B预测第9天完成，另外两任务第11、12天完成。不能把预测写成实际。','B, D and E have no actual finish. Forecasts are days 9, 11 and 12 respectively. Never present the forecasts as observations.'))
    basics+=section('不看答案的独立小题','Try independently',p('用同一个 snap 筛选 forecast_finish_day 大于 baseline_finish_day 的任务，再按 forecast_finish_day 倒序输出任务编号。写在自己的 starter.py 中。','Filter rows whose forecast finish exceeds their baseline finish, then output IDs ordered by descending forecast finish. Add your work to starter.py.')+'<details>'+b('summary','核对结果与解释','Check result and explanation')+code('late = snap.loc[snap["forecast_finish_day"] > snap["baseline_finish_day"]]\nprint(late.sort_values("forecast_finish_day", ascending=False)["task_id"])')+p('E、D、B。它们的完工日依次为12、11、9；相邻任务的延误不能直接相加。','E, D, B, with forecast finish days 12, 11 and 9. Individual task delays are not additive.')+'</details>')
    basics+=pager(BASE+'quality/','下一课：数据质量与关联 →','Next: cleaning and joins →')
    quality=title('02','数据质量与关联','Cleaning and joins',('从原始6行恢复5笔费用，然后在不重复预算的前提下与任务汇总。','Recover five unique expenses from six observations, then join them without multiplying the budget.'))
    quality+=section('先清洗，再聚合','Clean before aggregating',p('不能用 drop_duplicates(subset="expense_id", keep="first") 随意丢掉差异记录：同编号但不同金额属于冲突。先去完全相同的行，再验证键唯一；金额使用严格数值转换，遇到坏数据停止。','Do not use drop_duplicates on expense_id alone to discard conflicting values silently. Remove only identical rows first, verify unique keys and convert amounts strictly, stopping on bad input.')+p('本练习沿用上一课的 data、raw、snap；实际运行时也可直接从练习包 solution.py 使用完整的 load 函数。','Continue with data, raw and snap from lesson 1, or use the full load function from the downloadable solution.'))
    quality+=exercise('dedup','练习 3：检测重复和异常','Exercise 3: detect duplicates and conflicts',('删除已知完全重复的一行；验证编号、金额和缺失；比较去重前后的总额，说明差值。','Remove the one known exact duplicate, verify IDs, amounts and missingness, then compare totals.'),('先严格转换金额，再删除整行重复；若剩余编号仍重复或金额缺失，停止并查原因。','Convert amounts strictly, remove full-row duplicates, stop if IDs still conflict or amounts are missing.'),
'''raw["amount_cny"] = pd.to_numeric(raw["amount_cny"], errors="raise").astype("Int64")
assert raw["amount_cny"].notna().all()
assert (raw["amount_cny"] >= 0).all()
clean = raw.drop_duplicates()
assert clean["expense_id"].notna().all()
assert not clean["expense_id"].duplicated().any()
print(len(raw), raw["amount_cny"].sum())
print(len(clean), clean["amount_cny"].sum())''',facts([(34000,'原始合计 CNY','Raw total CNY'),(31000,'清洗后 CNY','Clean total CNY'),(3000,'重复金额 CNY','Duplicate amount CNY')]),('重复不是全表丢掉同金额，而是一笔编号 X01 的完整重复记录。原始文件保留。','Identical amounts on different expense IDs could be legitimate. Only the known exact duplicate of X01 is removed; keep the raw file.'))
    quality+=exercise('fanout','练习 4：找出关联陷阱','Exercise 4: spot the join trap',('如果每条费用直接跟预算表关联，再加总预算，会产生什么错误？','What happens if you join individual expense records to the budget and then sum that budget column?'),('预算一项任务一行，费用每笔一行。LEFT JOIN 左表会被右侧多笔费用展开，先检查行数。','Budget has one row per task; expenses have one row per transaction. A left join expands tasks with multiple transactions. Inspect row count first.'),
'''budget = pd.read_csv(data / "budget.csv")
bad = budget.merge(clean, on="task_id", how="left",
                   validate="one_to_many")
print(len(bad), bad["baseline_cny"].sum())''',facts([(5,'预算表行','Budget rows'),(7,'错误关联行','Expanded rows'),(59000,'错误预算 CNY','Wrong budget CNY')]),('A和C分别两笔费用，从5行膨胀为7行。原预算48,000，错误多算A的5,000和C的6,000。','A and C each have two transactions, expanding five budget rows to seven. True budget is 48,000; the duplicated A and C budgets add 11,000.'))
    quality+=exercise('merge','练习 5：先汇总，再精确合并','Exercise 5: aggregate before joining',('按 task_id 汇总已发生费用，再以1:1关系连接预算。','Aggregate incurred costs by task, then join to budget one-to-one.'),('groupby + agg 改变数据粒度。merge 的 validate 阻止重复键导致的扩张；只有本案例完整台账的未匹配费用才填0。','groupby and agg change grain. merge(validate=...) prevents accidental expansion; only unmatched spend in this explicitly complete ledger becomes zero.'),
'''spend = clean.groupby("task_id", as_index=False).agg(
    actual_cny=("amount_cny", "sum"))
result = budget.merge(spend, on="task_id", how="left",
                      validate="one_to_one")
result["actual_cny"] = result["actual_cny"].fillna(0).astype("Int64")
print(result)
print(result["actual_cny"].sum())''',table(cost[["task_id","baseline_cny","actual_cny","remaining_base_cny"]]),('5行、原预算48,000、累计已发生31,000；D/E原台账无费用记录且确认完整，因此为0。此规则不适用于未知真实费用。','Five rows, budget 48,000 and incurred 31,000. In the complete case ledger, D/E have no records, hence zero. This rule is not a blanket missing-value policy.'))
    quality+=section('对账的最低标准','Minimum reconciliation standards',p('在合并前检查主键不空、预算和快照键与任务表一致、费用任务键属于任务表。validate 只能检查基数，不能保证左右表的键完全匹配。完整答案 load 会拒绝缺失金额、无效编号、冲突重复和不同时点数据。','Before joining, verify non-null keys, exact task/budget/snapshot coverage and valid expense foreign keys. validate checks cardinality, not coverage. The reference load rejects missing amounts, conflicting IDs, unknown tasks and mismatched observation dates.')+p('市场数据常用 concat 把同结构年度表堆叠；先确认列定义、币种、HS口径一致，再验证国家—年份—商品键；不同单位不能随意拼接。','Use concat to stack annual files with the same schema. Match columns, currencies and HS definitions first, then validate country-year-product keys. Never stack incompatible units.'))
    quality+=pager(BASE+'report/','下一课：指标、图表与导出 →','Next: metrics, charts and export →')
    report=title('03','指标、图表与导出','Metrics, charts and export',('让数据真正支持项目决策：对账成本、预测迟交、导出可核验证据。不把预测说成实际。','Use the analysis to support decisions: reconcile costs, forecast lateness and export auditable evidence. Never confuse forecasts with observations.'))
    report+=exercise('forecast','练习 6：计算成本与完工预测','Exercise 6: calculate forecast costs and completion',('沿用第2课 result 与 snap，求预计成本、预算差异、上限余量和预计迟交。','Use result and snap from lessons 1–2 to compute forecast costs, budget variance, cap headroom and expected lateness.'),('完工预计成本=已发生+预计剩余；差异=预计−预算。快照基于工作日，合同截止第10天；最晚任务决定交付日。','Forecast cost equals incurred plus remaining. Variance is forecast minus baseline. The deadline is workday 10; the latest forecast finish determines the delivery time in this case.'),
'''report = result.merge(snap, on="task_id", validate="one_to_one")
report["forecast_cny"] = report["actual_cny"] + report["remaining_base_cny"]
report["variance_cny"] = report["forecast_cny"] - report["baseline_cny"]
forecast = report["forecast_cny"].sum()
headroom = 55000 - forecast
late = max(0, report["forecast_finish_day"].max() - 10)
print(forecast, headroom, late, late * 4000)''',facts([(48000,'预计总成本 CNY','Forecast CNY'),(7000,'预算上限余量 CNY','Cap headroom CNY'),(2,'预计迟交工作日','Late workdays')])+table(cost),('预计成本48,000；余量7,000；预计第12日交付，迟交两工作日、另列损失8,000，不混入48,000。没有预测成本超预算不代表项目无风险。','Forecast 48,000, headroom 7,000; delivery on day 12, two workdays late, with separate estimated loss of 8,000. Staying on budget does not mean the delivery is risk-free.'))
    report+=exercise('running','练习 7：累计费用和透视','Exercise 7: running spend and a pivot table',('按入账工作日分组、排序、累计；试用 pivot_table 形成每任务一列的视图。','Group, order and accumulate spend by posting day; use pivot_table for one column per task.'),('先明确行粒度，再排序后 cumsum。透视中缺记录填0仅因已知费用台账完整。第3天无记录，不意味着数据丢失。','Set the row grain, sort before cumsum, and fill absent pivot entries with zero only because this ledger is complete. No day-3 transaction was recorded.'),
'''daily = clean.groupby("posted_day", as_index=False).agg(
    spend_cny=("amount_cny", "sum")).sort_values("posted_day")
daily["cumulative_cny"] = daily["spend_cny"].cumsum()
pivot = clean.pivot_table(index="posted_day", columns="task_id",
                          values="amount_cny", aggfunc="sum", fill_value=0)
print(daily)
print(pivot)''',table(daily)+table(expenses.pivot_table(index="posted_day",columns="task_id",values="amount_cny",aggfunc="sum",fill_value=0).reset_index()),('第2日为2,000+20,000=22,000；累计从3,000至31,000。图表若需连续日历轴，可以明确构造第1至5日并将已确认无费用的第3日补0。','Day 2 is 2,000 + 20,000 = 22,000; cumulative spend grows from 3,000 to 31,000. For a continuous day axis, explicitly reindex to days 1–5 and set the confirmed non-spending day 3 to zero.'))
    report+=section('用图表呈现结构，不只是总数','Show structure, not just totals',chart(cost)+p('比较已发生和预计剩余资金。B需重点看供应商到货和6,000剩余费用；D/E合计11,000尚未发生。不用双纵轴混合货币与工作日。','Compare incurred costs with future commitments. B warrants attention to supplier delivery and 6,000 remaining cost; D/E still have 11,000 combined to incur. Do not mix money and days on a dual-axis chart.'))
    report+=section('本地输出与独立 SQL 对账','Export locally and reconcile with SQL',p('在练习包根目录运行参考答案。脚本会用 SQLite 内存数据库载入原SQL文件，逐行比对8个字段；对账通过才生成新文件夹。','Run the reference in the extracted folder. It creates a fresh in-memory SQLite database from the original seed and compares eight fields row by row; files are exported only after reconciliation succeeds.')+code(r'.\.venv\Scripts\python.exe solution.py'+'\n'+r'.\.venv\Scripts\python.exe solution.py --out output-2')+p('四个输出：task_costs.csv、daily_spend.csv、summary.json、task_costs.png。本地 PNG 用 Matplotlib 绘制。CSV 用 UTF-8 BOM 方便 Excel 打开。保留原始数据、自己的代码、来源/口径和输出版本。','Four outputs: task_costs.csv, daily_spend.csv, summary.json and task_costs.png (Matplotlib). UTF-8 BOM helps Excel read the CSV. Retain original data, your own script, definitions and output versions.')+downloads())
    report+=section('独立作业：给管理层的三句话','Independent assignment: a three-sentence briefing',p('不要照抄参考答案的正文。用自己的 Python 文件重跑、对比 SQL 十六条查询中的成本与预测，解释为何预算没超但需要行动；结合项目管理课比较延迟和供应商加急决策。写一个中英文简报、输出图与对账表，明确模拟性质。','Write your own script, rerun it, compare cost and forecast results with the SQL practice, and explain why action is needed despite remaining under budget. Compare delay versus supplier acceleration in the project-management case. Produce a bilingual briefing, chart and reconciliation table, clearly labelled as simulation.')+a('https://learn.light-year.space/english/lessons/data-brief/','练习英文数据汇报 →','Practise an English data briefing →',' class="step-link"'))
    report+=pager('https://learn.light-year.space/career-roadmap/week-3/','回到第三周学习路线 →','Back to week 3 →')
    return {'index.html':shell('','Python 经营分析实战','Python for business analysis',home),'basics/index.html':shell('basics/',*rooms[0][1:],basics),'quality/index.html':shell('quality/',*rooms[1][1:],quality),'report/index.html':shell('report/',*rooms[2][1:],report),'files/python-practice.zip':archive.getvalue()}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    for name,content in build().items():
        target=OUT/name;payload=content if isinstance(content,bytes) else content.encode()
        if args.check:assert target.read_bytes()==payload,name
        else:target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload)
    print('Python course: 4 rooms, 7 worked exercises, 1 deterministic ZIP; pandas/SQLite reconciled.')
if __name__=='__main__':main()
