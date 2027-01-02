"""Build executable SQLite practice and bilingual lessons from the PM course inputs."""
from __future__ import annotations
import argparse,csv,html,sqlite3,sys,hashlib
from pathlib import Path
from learn_layout import commercial_shell
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'sql-src'; PM=ROOT/'pm-src'; OUT=ROOT/'learn/sql'; BASE='/learn/sql/'
sys.path.insert(0,str(SRC))
from queries import LESSONS
from quarterly import LESSON as QUARTER_LESSON, SCHEMA as QUARTER_SCHEMA, BRIEF_MD, SOURCE_SHA, SOURCE_PATH, LATEST, POINTS, DATA as QUARTER_DATA, KEYS as QUARTER_KEYS, STEPS as QUARTER_STEPS

from market import LESSON as MARKET_LESSON, SCHEMA as MARKET_SCHEMA, SOURCE_SHA as MARKET_SHA

def h(s):return html.escape(str(s),quote=True)
def b(tag,z,e,attr=''):return f'<{tag} data-en="{h(e)}"{attr}>{h(z)}</{tag}>'
def p(z,e):return b('p',z,e)
def a(url,z,e,attr=''):return f'<a href="{h(url)}" data-en="{h(e)}"{attr}>{h(z)}</a>'
def section(z,e,body):return '<section class="sheet">'+b('h2',z,e)+body+'</section>'
def code(s):return '<pre class="formula" tabindex="0"><code>'+h(s)+'</code></pre>'
def read(path):
    with path.open(encoding='utf-8',newline='') as fp:return list(csv.DictReader(fp))

# No file write commands: load the small sample from original PM data plus one explicit snapshot.
SCHEMA="""-- Light-Year fictional overseas rollout; create a NEW SQLite database.
-- Same task, budget, expense and risk rows as the Learn project delivery course.
PRAGMA foreign_keys = ON;
BEGIN;
CREATE TABLE tasks (
  task_id TEXT PRIMARY KEY, baseline_workdays INTEGER NOT NULL CHECK (baseline_workdays > 0),
  owner_role TEXT NOT NULL, deliverable TEXT NOT NULL
);
CREATE TABLE dependencies (
  task_id TEXT NOT NULL REFERENCES tasks(task_id),
  predecessor_id TEXT NOT NULL REFERENCES tasks(task_id),
  PRIMARY KEY (task_id, predecessor_id), CHECK (task_id <> predecessor_id)
);
CREATE TABLE budget (
  task_id TEXT PRIMARY KEY REFERENCES tasks(task_id),
  baseline_cny INTEGER NOT NULL CHECK (baseline_cny >= 0),
  remaining_base_cny INTEGER NOT NULL CHECK (remaining_base_cny >= 0)
);
CREATE TABLE expenses (
  expense_id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES tasks(task_id),
  posted_day INTEGER NOT NULL, description TEXT NOT NULL,
  amount_cny INTEGER NOT NULL CHECK (amount_cny >= 0)
);
CREATE TABLE risks (
  risk_id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES tasks(task_id),
  event TEXT NOT NULL, trigger TEXT NOT NULL, impact TEXT NOT NULL,
  owner TEXT NOT NULL, response TEXT NOT NULL, status TEXT NOT NULL
);
CREATE TABLE task_status (
  task_id TEXT PRIMARY KEY REFERENCES tasks(task_id), as_of_day INTEGER NOT NULL,
  baseline_finish_day INTEGER NOT NULL, forecast_finish_day INTEGER NOT NULL,
  actual_finish_day INTEGER, status TEXT NOT NULL CHECK (status IN ('done','in_progress','pending'))
);
"""
def literal(x):
    if x is None:return 'NULL'
    if isinstance(x,int):return str(x)
    return "'"+str(x).replace("'","''")+"'"
def inserts(table,rows):return ''.join(f"INSERT INTO {table} VALUES ("+', '.join(literal(v) for v in row)+");\n" for row in rows)
tasks=read(PM/'tasks.csv'); budget=read(PM/'budget.csv'); expenses=read(PM/'expenses.csv'); risks=read(PM/'risks.csv'); snap=read(SRC/'snapshot.csv')
SCHEMA+=inserts('tasks',[(t['task'],int(t['baseline_workdays']),t['owner_role'],t['output']) for t in tasks])
SCHEMA+=inserts('dependencies',[(t['task'],v) for t in tasks for v in t['predecessors'].split('|') if v])
SCHEMA+=inserts('budget',[(r['task_id'],int(r['baseline_cny']),int(r['remaining_base_cny'])) for r in budget])
SCHEMA+=inserts('expenses',[(r['expense_id'],r['task_id'],int(r['posted_day']),r['description'],int(r['amount_cny'])) for r in expenses])
SCHEMA+=inserts('risks',[(r['risk_id'],r['task_id'],r['event'],r['trigger'],r['impact'],r['owner'],r['response'],r['status']) for r in risks])
SCHEMA+=inserts('task_status',[(r['task_id'],int(r['as_of_day']),int(r['baseline_finish_day']),int(r['forecast_finish_day']),int(r['actual_finish_day']) if r['actual_finish_day'] else None,r['status']) for r in snap])
SCHEMA+='COMMIT;\n'
def build_db():
    db=sqlite3.connect(':memory:');db.executescript(SCHEMA);return db
db=build_db()
assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
assert db.execute("SELECT COUNT(*) FROM tasks").fetchone()==(5,)
assert db.execute("SELECT COUNT(*) FROM dependencies").fetchone()==(5,)
assert db.execute('SELECT SUM(amount_cny) FROM expenses').fetchone()==(31000,)
assert db.execute("SELECT SUM(baseline_cny), SUM(remaining_base_cny) FROM budget").fetchone()==(48000,17000)
# Independent forward pass verifies the new checkpoint rather than asserting a copied result.
for forecast in (False, True):
    end={}
    for task in tasks:
        pred=[x for x in task['predecessors'].split('|') if x]
        end[task['task']]=max([end[x] for x in pred],default=0)+int(task['baseline_workdays'])+(3 if forecast and task['task']=='B' else 0)
    key='forecast_finish_day' if forecast else 'baseline_finish_day'
    assert all(int(row[key])==end[row['task_id']] for row in snap)
assert all((r['status']=='done')==(r['actual_finish_day']!='') and int(r['as_of_day'])==5 for r in snap)
assert all(int(r['actual_finish_day'])<=5 for r in snap if r['actual_finish_day'])
RESULTS={}; QUERIES='-- Original worked queries and solutions. Run against the fresh rollout.sql database.\n\n'
for lesson, exercises in LESSONS.items():
    for id,title,prompt,sql,explain,expected in exercises:
        cur=db.execute(sql);cols=[x[0] for x in cur.description];rows=cur.fetchall()
        assert rows==expected,(id,rows,expected)
        RESULTS[id]=(cols,rows)
        QUERIES+=f'-- {title[1]} ({id})\n{sql}\n\n'
assert len(RESULTS)==16
QUERIES=QUERIES.rstrip()+'\n'
db.close()
# The real-data room uses a separate in-memory database. Its six expected
# outputs are independently calculated in quarterly.py, not the query engine.
quarter_db=sqlite3.connect(':memory:');quarter_db.executescript(QUARTER_SCHEMA)
QUARTER_QUERIES='-- Actual public quarterly-report practice. Run against quarterly.sql.\n-- Amounts USD thousands; no private data or synthetic transactions.\n\n'
for record in QUARTER_LESSON:
    id,t,prompt,sql,exp,expected=record
    cur=quarter_db.execute(sql);cols=[x[0] for x in cur.description];rows=cur.fetchall()
    assert rows==expected,(id,rows,expected)
    assert id not in RESULTS
    RESULTS[id]=(cols,rows)
    QUARTER_QUERIES+=f'-- {t[1]} ({id})\n{sql}\n\n'
assert len(RESULTS)==22
QUARTER_QUERIES=QUARTER_QUERIES.rstrip()+'\n';quarter_db.close()
market_db=sqlite3.connect(':memory:');market_db.executescript(MARKET_SCHEMA)
assert market_db.execute('PRAGMA foreign_key_check').fetchall()==[]
MARKET_QUERIES='-- Public WDI practice; run on market.sql (not the other databases).\n\n'
for id,t,prompt,sql,exp,expected in MARKET_LESSON:
    cur=market_db.execute(sql);rows=cur.fetchall()
    assert rows==expected,(id,rows,expected)
    assert id not in RESULTS
    RESULTS[id]=([c[0] for c in cur.description],rows)
    MARKET_QUERIES+=f'-- {t[1]} ({id})\n{sql}\n\n'
MARKET_QUERIES=MARKET_QUERIES.rstrip()+'\n';market_db.close()
assert len(RESULTS)==27
def result(id):
    columns,rows=RESULTS[id]
    head=''.join(f'<th scope="col">{h(c)}</th>' for c in columns)
    items=''.join('<tr>'+''.join('<td>'+h('NULL' if v is None else v)+'</td>' for v in row)+'</tr>' for row in rows)
    if not rows:items=f'<tr><td colspan="{len(columns)}">'+b('span','没有符合条件的记录','No matching rows')+'</td></tr>'
    return '<p class="result-count">'+b('span',f'实际 SQLite 结果 · {len(rows)} 行',f'Actual SQLite result · {len(rows)} row(s)')+'</p>'+b('p','窄屏结果表可横向滑动，保留完整列名。','On narrow screens, scroll the result table horizontally to see every column.',' class="sql-scroll-hint"')+'<div class="table-wrap" role="region" aria-label="SQL result table" tabindex="0"><table><thead><tr>'+head+'</tr></thead><tbody>'+items+'</tbody></table></div>'
def exercise(record,steps=()):
    id,title,prompt,sql,exp,_=record
    walk=('<ol class="quarter-steps">'+''.join(b("li",z,e) for z,e in steps)+'</ol>') if steps else ''
    return '<section class="sheet query-sheet" id="'+h(id)+'">'+b('h2',*title)+p(*prompt)+'<details>'+b('summary','查看逐步解答与真实查询结果','Reveal worked query and verified results')+walk+'<div class="query-toolbar">'+b('button','复制 SQL','Copy SQL',' class="secondary copy-sql" type="button"')+'<span class="copy-feedback" role="status"></span></div>'+code(sql)+result(id)+p(*exp)+'</details></section>'
def title(k,z,e,lead):return '<div class="excel-title"><p class="kicker">BUSINESS SQL / '+k+'</p>'+b('h1',z,e)+p(*lead)+'</div>'
def file(name,z,e): return a(BASE+'files/'+name,z,e,' class="secondary" download')
def downloads(include_answers=False):
    return '<div class="download-pair">'+file('rollout.sql','项目数据库 SQL · 建表与样本','Project database SQL · schema and data')+file('run_sql.py','本地练习器 · Python','Local runner · Python')+(file('answers.sql','已验证的16条查询 · SQL','16 verified queries · SQL') if include_answers else '')+'</div>'
def shell(path,z,e,body):
    return commercial_shell(section='sql',zh=z,en=e,canonical='https://learn.light-year.space/sql/'+path,
        main_classes='shell excel-main sql-main',
        nav=[(BASE,'总览','Overview'),(BASE+'basics/','基础查询','Basics'),(BASE+'joins/','汇总关联','Joins'),(BASE+'analysis/','经营分析','Analysis'),(BASE+'quarterly/','季度','Quarters'),(BASE+'market/','市场','Markets')],
        footer=[('https://learn.light-year.space/','学习空间','Learning library'),('https://learn.light-year.space/career-roadmap/week-2/','第二周学习路线','Week 2 pathway'),('https://learn.light-year.space/project-management/','项目管理实战','Project delivery case')],
        body=body,styles=('/home/learn-sky.css','/learn/sql/course.css?v=library-2'),scripts=('/learn/sql/course.js?v=library-2',)+(('/home/learn-reading.js?v='+hashlib.sha256((ROOT/'home/learn-reading.js').read_bytes()).hexdigest()[:12],) if path=='market/' else ()))
home=title('FIELD GUIDE','SQL 经营分析实战','SQL for business analysis',('从原创海外项目台账入门，再进入实际公开公司财报。理解数据粒度、独立写查询，最后输出可复核的经营分析。','Start with the fictional overseas rollout, then move into actual public company disclosures. Understand row grain, write queries independently and produce auditable operating analysis.'))
home+='<div class="scope-note">'+p('前三课使用原创模拟项目，第四课使用Global-e公开实际季度财报，第五课使用世界银行公开数据；三套数据库分开。结果经过 SQLite 执行核对；浏览器不执行你输入的 SQL。下载本地练习器独立运行，无账户、远程服务或个人数据记录。','The first three lessons use an original fictional project, the fourth actual public Global-e quarterly disclosures and the fifth public World Bank data, in three separate databases. Results are verified by SQLite. The browser does not execute your SQL. Use the downloadable local runner independently, without an account, remote service or personal records.')+'</div>'
home+='<div class="sql-facts">'+''.join('<div><strong>'+n+'</strong>'+b('span',z,e)+'</div>' for n,z,e in [('10','项目 / 财报 / 市场表','Project / quarterly / market tables'),('16 + 11','合成与真实查询','Fictional + real-data queries'),('5','独立实战课','Lessons')])+'</div>'
home+='<div class="sql-lessons">'+''.join('<article class="sheet route-card"><p class="kicker">'+tag+'</p>'+b('h2',z,e)+p(dz,de)+a(BASE+path,'进入本课 →','Open lesson →',' class="primary"')+'</article>' for tag,z,e,dz,de,path in [('01 / 45–60 MIN','基础查询','Query foundations','SELECT、WHERE、NULL、排序、LIMIT；区分预测延期与实际逾期。','SELECT, WHERE, NULL, sorting and LIMIT; distinguish forecast slip from overdue tasks.','basics/'),('02 / 60–90 MIN','聚合与关联','Aggregation and joins','GROUP BY、HAVING、LEFT JOIN、COUNT、重复预算陷阱。','GROUP BY, HAVING, LEFT JOIN, COUNT and the duplicated-budget trap.','joins/'),('03 / 60–90 MIN','CTE、窗口与报告','CTEs, windows and reporting','子查询、WITH、RANK、ROW_NUMBER、累计费用与项目报告。','Subqueries, WITH, RANK, ROW_NUMBER, running spend and a project brief.','analysis/'),('04 / PUBLIC DATA · 60–90 MIN','真实季度财报','Quarterly financials in SQL','19真实季度，环比、同比、连续滚动四季与管理简报。','19 actual quarters, calendar joins, rolling four-quarter windows and a management brief.','quarterly/'),('05 / PUBLIC DATA · 60 MIN','东南亚市场数据','Market data in SQL','真实WDI：缺失值审计、共同年份与产业增速。','Actual WDI: missing-data audit, common-year comparison and industry growth.','market/')])+'</div>'
home+=section('先准备一个真的可运行环境','Set up a real runnable environment',downloads()+p('办法一（推荐）：下载 rollout.sql 与 run_sql.py 到同一新文件夹。在 Windows PowerShell 打开该文件夹，确认 Python 3.8+ 且 SQLite 3.25+；运行以下命令。若系统使用 py 而非 python，替换命令即可。无需 pip 安装。','Option 1 (recommended): download rollout.sql and run_sql.py into the same new folder. Open that folder in PowerShell on Windows, with Python 3.8+ and SQLite 3.25+. Run the following commands. Use py instead of python if that is your launcher. No pip install is needed.')+code('python --version\npython -c "import sqlite3; print(sqlite3.sqlite_version)"\npython run_sql.py')+p('输入 SELECT 语句，以分号结束，可以多行粘贴；输入 quit 退出。练习器只在内存加载合成数据库，随后限制为 SELECT/WITH 查询；退出不保存数据库。将自己的查询文本另存 .sql 文件即可。','Enter a SELECT statement ending in a semicolon; multiline input is supported. Type quit to exit. The runner creates an in-memory fictional database and then allows read-only SELECT/WITH queries; the database is discarded on exit. Save your own query text to a .sql file independently.')+code('SELECT task_id, baseline_workdays\nFROM tasks\nORDER BY task_id;')+p('办法二：已有 SQLite 命令行时，进入同一文件夹并创建新的数据库（不要使用已有业务数据库）。执行 .read 装载，然后 .headers on 和 .mode column 方便阅读。','Option 2: with the SQLite CLI installed, navigate to the folder and create a new database (never use an existing business database). Load the seed and turn on headers and columns for readability.')+code('sqlite3 rollout-practice.db\n.read rollout.sql\n.headers on\n.mode column')+p('若再次执行建表语句出现 table already exists，并不代表SQL有问题；新建另一空数据库，原文件保留。第三方图形化客户端也可在新空数据库执行整份 rollout.sql，再逐条运行查询。','A “table already exists” error on rerunning the seed does not mean the query is faulty; create another empty database and preserve the existing file. A graphical SQLite client can also run the full seed in a fresh database before executing the practice queries.'))
home+=section('表和键的结构','Tables, keys and grain',p('沿用项目管理课四张源表：tasks、budget、expenses、risks；把前置依赖正规化为 dependencies 独立关系表，新增 task_status（第5天末假设快照）。所有任务以 task_id 为关联键，费用用 expense_id 标识一笔费用。','Reuse the four project-management inputs: tasks, budget, expenses and risks. Normalise predecessor relationships into dependencies; add task_status for the explicitly assumed end-of-day-5 checkpoint. task_id links tasks; expense_id identifies one transaction.')+'<div class="sql-schema">'+''.join('<div><strong>'+h(k)+'</strong>'+b('span',z,e)+'</div>' for k,z,e in [('tasks · 5','一项任务一行 · 主键 task_id','One row per task · task_id primary key'),('budget · 5','每任务预算与剩余金额 · 1对1','One-to-one task budget and remaining cost'),('expenses · 5','每笔费用一行 · 1对多','One-to-many · one row per expense'),('risks · 3','每项风险／问题一行 · 1对多','One-to-many · one row per risk or issue'),('task_status · 5','每任务一个检查点快照 · 1对1','One-to-one snapshot at the checkpoint'),('dependencies · 5','每条前置关系一行 · 1对多','One row per dependency')])+'</div>'+p('与已有案例一致的检查点：A和C已完成，B正在执行且预计延迟至第9天，D/E待开始。实际完工日为空是未完成，费用表在该假设下完整，D/E尚未发生费用。全套数据与解释不含真实客户、项目或个人履历。','The checkpoint matches the case: A and C are complete; B is in progress and forecast to slip to day 9; D and E are pending. An empty actual finish means unfinished; the expense ledger is complete within the stated assumptions, so D/E have incurred no costs. No real customers, projects or private records are included.')+a('https://learn.light-year.space/project-management/','打开项目管理案例 →','Review the project delivery case →',' class="step-link"'))
home+=section('你应交付什么','What you should deliver',p('第二周完成自己的 queries.sql、数据字典、5任务成本表、一行项目预测、12日预计交付与迟交损失说明；与 Excel 对账，保留原资料。先观看对应B站课程，再独立复制并实际运行这些查询。','Deliver your own queries.sql, data dictionary, five-task cost table, one-row forecast and explanation of the day-12 finish and late loss. Reconcile to Excel and retain the source inputs. Watch the selected Bilibili lessons, then run the queries yourself.')+a('https://learn.light-year.space/career-roadmap/week-2/','返回第二周的六次实战 →','Return to week 2’s six sessions →',' class="step-link"'))
intros={
'basics':('基础查询','Query foundations',('在同一项目中，区分表、列、行、主键与检查点，再用条件筛选和排序。','Distinguish tables, columns, rows, primary keys and snapshots, then use filtering and sorting.'),('查询的顺序','A useful mental model'),('SQL 是描述要什么数据的语言：先理解 FROM 的行粒度，再针对条件筛行，最后 SELECT 所需列和 ORDER BY。不要把程序执行顺序和书写顺序混淆；这里是便于理解的逻辑视角。','SQL describes the data you want. Understand the FROM row grain, filter rows, choose columns and explicitly sort. This is a logical reading aid, not a claim about physical execution order.')),
'joins':('聚合与关联','Aggregation and joins',('让每笔费用与其任务匹配，再辨认汇总口径中的重复、空值和错误分母。','Match expenses with their tasks, then detect duplicates, nulls and denominator errors.'),('粒度先于公式','Grain before arithmetic'),('连接前问：每表一行代表什么？tasks与budget都是一任务一行，expenses一笔费用一行。LEFT JOIN能保留未发生费用的任务，却会将一任务的多笔费用展开成多行。先预测结果行数。','Ask what one row represents before joining. Tasks and budget have one row per task; expenses has one row per transaction. LEFT JOIN retains tasks without expenses but can fan out multiple transactions. Predict the output grain and count first.')),
'analysis':('CTE、窗口与经营报告','CTEs, windows and reporting',('用命名子查询分步完成经营指标，再用窗口函数计算排名与累计支出；最终回到项目决策。','Build operating metrics in named intermediate queries, use windows for ranks and cumulative spend, and bring the results back to project decisions.'),('一份可复核分析的结构','Structure an auditable analysis'),('子查询可以在WHERE中返回单一比较值；WITH让你把长查询拆成临时命名结果；窗口函数在保留行的情况下跨行计算。每个中间结果先用SELECT检查行数，再拼接复杂语句。','A scalar subquery can provide a comparison value in WHERE. WITH breaks a long statement into named temporary results. Windows calculate across rows without collapsing them. Inspect each intermediate result and its row count before assembling the full query.'))
}
def lesson_page(key):
    z,e,lead,heading,intro=intros[key]
    body=title({'basics':'01 / QUERY','joins':'02 / RELATIONS','analysis':'03 / REPORT'}[key],z,e,lead)+section(*heading,p(*intro)+p('每条题目先预测结果。独立写 SQL，运行后展开解答，对照列名、结果行数和金额。金额均为元，天数为自0开始的经过工作日。','Predict every result. Write SQL independently, run it, then reveal the answer and compare column names, row count and amounts. Money is CNY; days are elapsed workdays from zero.')+a(BASE,'需要数据库及本地练习器？返回总览 →','Need the database and local runner? Return to overview →',' class="step-link"'))
    if key=='joins':
        body+=section('关联前后行数','Before and after joining','<div class="sql-fanout"><div><strong>5</strong>'+b('span','任务预算行','Task budget rows')+'</div><div><strong>7</strong>'+b('span','连接后展开行','Expanded joined rows')+'</div><div><strong>5</strong>'+b('span','先汇总费用后再连接','Rows after pre-aggregation')+'</div></div>'+p('A、C各有两笔费用。如果直接对展开后的预算求和，会把预算重复两次；练习08故意展示错误，再在第09题修正。','A and C each have two expense rows. Summing budget after fan-out repeats those budgets; exercise 08 intentionally demonstrates the error, then exercise 09 corrects it.'))
    for record in LESSONS[key]:body+=exercise(record)
    if key=='analysis':
        body+=section('把数字放在一起','Reconcile your decision brief','<div class="sql-facts">'+''.join('<div><strong>'+n+'</strong>'+b('span',z,e)+'</div>' for n,z,e in [('31,000','截至第5日已发生','Incurred through day 5'),('17,000','预计剩余基础费用','Estimated remaining base'),('48,000','基础完工预测','Base completion forecast')])+'</div>'+p('完成 SQL 后在项目管理课比较不加急与加急供应商方案。用图表展示预算与实际、预测迟交（工作日），并说明不是所有任务延误都能加总。若本数据库未来有新记录，需更新检查点和假设，而不是直接复用固定报告。','After completing the SQL, compare hold and supplier-expedite scenarios in the project management lesson. Chart incurred and forecast expenditure and forecast lateness in workdays, and explain why individual task slips are not additive. New observations require a refreshed checkpoint and assumptions rather than blind reuse.')+downloads(True)+p('上面已验证查询文件既是答案也是复习材料。先完成三道独立练习再下载，对自己的数据字典、查询、输出和报告留存版本。','The verified query file is both an answer key and review material. Do the three independent practice tasks before downloading. Keep versions of your dictionary, SQL, outputs and report.'))
    if key=='analysis':
        body+=section('下一步：从模拟到真实','Next: from practice data to actual disclosures',p('前三课已完成项目台账核对。现在可用相同的 CTE 和窗口思路，练习真实季度财报的连续时间键与滚动口径。','You have reconciled the fictional project. Apply the same CTE and window techniques to actual quarterly reports and calendar-aligned measures.')+a(BASE+'quarterly/','进入第四课：真实季度财报 →','Open lesson 4: quarterly financials →',' class="primary"'))
    next_page={'basics':('joins/','下一课：聚合与关联 →','Next: aggregation and joins →'),'joins':('analysis/','下一课：CTE和窗口 →','Next: CTEs and windows →')}.get(key)
    body+='<nav class="excel-pager" aria-label="Lesson navigation">'+a(BASE,'← 课程总览','← Course overview',' class="secondary"')+(a(BASE+next_page[0],next_page[1],next_page[2],' class="primary"') if next_page else a('https://learn.light-year.space/career-roadmap/week-2/','返回第二周学习路线 →','Return to week 2 pathway →',' class="primary"'))+'</nav>'
    return shell(key+'/',z,e,body)
def quarter_page():
    body=title('04 / PUBLIC DATA','真实季度财报：连续时间与经营报告','Quarterly financials: calendar keys and operating reports',
        ('Global-e Online Ltd.公开实际财报，2022Q1—2026Q3。把项目数据库技能迁移到真实经营时间序列，先核对粒度，再求环比、同比和滚动毛利率。','Work with the actual public quarterly disclosures of Global-e Online Ltd., 2022Q1–2026Q3. Transfer your project SQL skills to a real operating time series: validate the grain, compare like periods and calculate rolling margins.'))
    body+='<div class="scope-note">'+p('这不是客户交易、企业实习或投资建议；第四课仅使用既有公开财报源的19条真实公司季度数据，金额为千美元（USD k）。2026Q4尚未披露。第20题暂时过滤真实2025Q2以演示窗口陷阱，不代表原始数据缺期。','This is not a customer-transaction dataset, employer engagement or investment advice. The 19 actual company-quarter observations come from the existing public-report research, in USD thousands. 2026Q4 is not reported. Exercise 20 deliberately filters the real 2025Q2 row; this is a query demonstration, not a gap in the source.')+'</div>'
    body+='<div class="sql-facts">'+''.join('<div><strong>'+n+'</strong>'+b('span',z,e)+'</div>' for n,z,e in [('19','真实观测季度','Actual quarters'),('6','SQLite实战查询','SQLite challenges'),('1','每公司季度1行','One row per company-quarter')])+'</div>'
    body+=section('认识这张表','Read the reporting grain',p('quarterly_reports：period（被报告季度，唯一键），revenue_usd_k（收入），cogs_usd_k（收入成本），gross_profit_usd_k（毛利）；release_period、comparative、source_url保存原始披露出处。财报报告的货币金额不是GMV。源中所选金额无缺值，19行均验证收入减成本等于毛利。','quarterly_reports: period (the observed quarter, a unique key), revenue_usd_k, cogs_usd_k and gross_profit_usd_k. Release_period, comparative and source_url retain disclosure provenance. Reported revenue is not GMV. The selected amounts are complete, and revenue less cost equals gross profit for all 19 rows.')+
        '<ul class="references"><li>'+a('https://career.light-year.space/cases/business-performance/company-quarter.csv','完整原始季度CSV（含每行官方来源）','Complete original quarterly CSV (official source per row)')+'</li><li>'+a('https://investors.global-e.com/financials-filings/quarterly-results/','Global-e 官方季度财报','Global-e official quarterly disclosures')+'</li><li>'+a('https://career.light-year.space/cases/business-performance/','完整经营分析研究','Full business-performance study')+'</li><li>'+a(QUARTER_DATA[QUARTER_KEYS[-1]][6],'2026Q3官方财报（最新样本）','Official 2026Q3 release (latest observation)')+'</li></ul>'+p('2022Q1使用2023Q1财报的比较列，2026Q3使用当季直接披露；比较列只是来源版本的标记，不能把发布日期误作被观察季度。','2022Q1 uses the comparative column of the 2023Q1 release; 2026Q3 uses its own release. The comparative flag records the source vintage, not a different observation quarter.'))
    body+=section('独立运行：不污染原项目数据库','Run the separate local database',
        '<div class="download-pair">'+file('quarterly.sql','真实季度数据库 SQL','Actual quarterly database SQL')+file('run_sql.py','共享本地练习器 Python','Shared local Python runner')+'</div>'+
        p('下载这两个文件到同一新文件夹，使用 Python 3.8+、SQLite 3.25+。命令中的 quarterly 只选择固定公开样本；未传参数仍加载原项目 rollout.sql。读入内存后只允许查询，无网络、无需安装第三方包、不保存数据库。','Place both files in a new folder and use Python 3.8+ with SQLite 3.25+. The quarterly argument selects this fixed public sample; no argument still loads the original rollout.sql. The database is in memory and restricted to read-only queries, with no network, extra packages or saved database.')+
        code('python run_sql.py quarterly')+p('先独立写查询并运行，按分号结束。答案折叠可展开，复制到练习器验证。输入 quit 退出。','Write and run each query independently, ending it with a semicolon. Reveal the worked answer afterwards and copy it to the runner to verify. Type quit to exit.')+
        code('SELECT period, revenue_usd_k\nFROM quarterly_reports\nORDER BY period;'))
    body+=section('先画出时间关系','Sketch the time relationship','<div class="sql-fanout"><div><strong>k</strong>'+b('span','当期季度键','Current quarter key')+'</div><div><strong>k − 1</strong>'+b('span','上一自然季度','Previous calendar quarter')+'</div><div><strong>k − 4</strong>'+b('span','去年同期','Same quarter last year')+'</div></div>'+p('连续行号与自然季度并非同一概念：只有核对时间键才能决定比较口径。先在纸上画出该关系，再运行下面六题。','A consecutive row number is not a calendar period. The time key establishes the comparison. Sketch these relationships before running the six exercises.'))
    for record in QUARTER_LESSON:body+=exercise(record,QUARTER_STEPS[record[0]])
    body+=section('把结果变成经营简报','Turn results into an operating brief',
        p(f'2026Q3收入{LATEST[1]:,}千美元，环比{LATEST[2]:.2f}%，同比{LATEST[3]:.2f}%；单季毛利率{LATEST[4]:.2f}%，较Q2变化{POINTS:+.2f}个百分点；滚动四季毛利率{LATEST[6]:.2f}%。解释这些事实，提出需要财报附注支持的问题，而非给出因果或投资结论。',f'2026Q3 revenue was USD {LATEST[1]:,}k, {LATEST[2]:.2f}% above the prior quarter and {LATEST[3]:.2f}% above the prior year. Gross margin was {LATEST[4]:.2f}%, a {POINTS:+.2f} percentage-point change from Q2; the full rolling-four-quarter margin was {LATEST[6]:.2f}%. Explain the observations and identify questions to check in the financial notes, not causal or investment conclusions.')+
        '<div class="download-pair">'+file('quarterly-answers.sql','六条已验证查询 SQL','Six verified answers SQL')+file('quarterly-brief.md','实际经营简报 Markdown','Actual management brief Markdown')+'</div>'+
        p('交付自己的SQL脚本、四季管理表和三句话简报。上一课的模拟项目和本课实际公司数据是两个不同数据库；不要混用业务含义或金额单位。','Deliver your own SQL script, four-quarter management table and a three-sentence brief. The fictional project and the actual company disclosures are separate databases; never mix their business meanings or monetary units.'))
    body+='<nav class="excel-pager" aria-label="Lesson navigation">'+a(BASE,'← 课程总览','← Course overview',' class="secondary"')+a(BASE+'analysis/','← CTE与窗口基础','← CTE and window foundations',' class="secondary"')+a('https://career.light-year.space/cases/business-performance/','深入阅读经营分析研究 →','Read the business-performance study →',' class="secondary"')+a(BASE+'market/','下一课：东南亚市场 →','Next: Southeast Asian markets →',' class="primary"')+'</nav>'
    return shell('quarterly/','真实季度财报：连续时间与经营报告','Quarterly financials: calendar keys and operating reports',body)
def market_page():
    body=title('05 / PUBLIC DATA','东南亚市场：先核证据，再比较','Southeast Asia: evidence before comparison',('一次真实市场筛选的 SQL 调查。用五国16年公开数据回答业务问题，不把缺值变成零，也不把指标排名当成投资建议。','A market-screening investigation using 16 years of public data across five countries. Keep missing values distinct from zero and avoid treating ranks as investment advice.'))
    body+='<div class="scope-note">'+p('数据源为世界银行WDI，2010–2025，既有研究于2027-01-01提取的公开快照。720个预期键中713个有实际观测，7个缺值；无虚构企业、成本、收益或项目记录。','The World Bank WDI 2010–2025 snapshot was retrieved on 2027-01-01 for the existing published study. Of 720 expected keys, 713 have observations and seven are missing. No invented company, costs, returns or project records.')+'</div>'
    body+='<div class="sql-facts">'+''.join('<div><strong>'+n+'</strong>'+b('span',z,e)+'</div>' for n,z,e in [('720','国家—年—指标键','Country–year–indicator keys'),('713','实际观测','Observed values'),('7','真实缺值','Missing values')])+'</div>'
    body+=section('三张表，一套可查证的数据','Three tables, one auditable dataset',p('countries（5国）和 indicators（9项）是查询维度；observations（720行）以 iso3、year、indicator 为联合主键。各项独立单位不能直接相加，来源链接与提取日期保留。','The countries (5) and indicators (9) dimensions describe the 720 observations. Their compound key is iso3, year, indicator. Do not add different units; the source URL and retrieval date remain with every row.')+'<ul class="references"><li>'+a('https://career.light-year.space/cases/market-entry-project/market-data.csv','既有公开原始CSV与每行来源','Existing public source CSV and row provenance')+'</li><li>'+a('https://data.worldbank.org/','世界银行公开数据','World Bank Open Data')+'</li><li>'+a('https://career.light-year.space/cases/market-entry-project/','完整市场进入研究','Full market-entry study')+'</li></ul>')
    body+=section('在本地运行','Run locally', '<div class="download-pair">'+file('market.sql','真实市场数据库 SQL','Actual market database SQL')+file('run_sql.py','共享本地练习器 Python','Shared local Python runner')+'</div>'+p('将两个文件放入同一新文件夹，用 Python 3.8+ 和 SQLite 3.25+ 运行。数据库独立在内存中，仅查询。输入分号提交，quit退出。','Place both files in a fresh folder. Use Python 3.8+ and SQLite 3.25+. This is a separate read-only in-memory database; end each query with a semicolon or type quit.')+code('python run_sql.py market')+code('SELECT indicator, unit FROM indicators ORDER BY indicator;'))
    for record in MARKET_LESSON:body+=exercise(record)
    body+=section('交付：两句话与下一步','Deliverable: two sentences and a next step',p('同年证据显示2024马来西亚港口吞吐高于越南；2025越南实际制造业增加值同比增长9.97%，但不等于项目收益。需求、成本和客户验证仍需要独立证据。写下限制，再去完整研究找资料。','Comparable evidence shows Malaysia ahead of Vietnam in 2024 port traffic and Vietnam reporting 9.97% real manufacturing value-added growth in 2025. Neither establishes project returns. Demand, costs and customer validation still require independent evidence. State the limits, then consult the full study.')+'<div class="download-pair">'+file('market-answers.sql','五条已验证查询 SQL','Five verified SQL answers')+'</div>'+a('https://learn.light-year.space/python/market/','用 Python 复核同一数据 →','Reconcile this dataset in Python →',' class="step-link"'))
    body+='<nav class="excel-pager" aria-label="Lesson navigation">'+a(BASE,'← 课程总览','← Course overview',' class="secondary"')+a(BASE+'quarterly/','← 真实季度财报','← Quarterly financials',' class="secondary"')+a('https://career.light-year.space/cases/market-entry-project/','完整市场进入研究 →','Full market-entry study →',' class="primary"')+'</nav>'
    return shell('market/','东南亚市场：先核证据，再比较','Southeast Asia: evidence before comparison',body)
home+=section('官方参考','Official references','<ul class="references">'+''.join('<li>'+a(url,z,e)+'</li>' for url,z,e in [('https://www.sqlite.org/lang_select.html','SQLite · SELECT与关联','SQLite · SELECT and joins'),('https://www.sqlite.org/lang_with.html','SQLite · WITH与CTE','SQLite · WITH and CTEs'),('https://www.sqlite.org/windowfunctions.html','SQLite · 窗口函数','SQLite · Window functions'),('https://www.sqlite.org/cli.html','SQLite · 命令行','SQLite · Command-line shell'),('https://docs.python.org/3.12/library/sqlite3.html','Python · sqlite3 文档','Python · sqlite3 documentation')])+'</ul>')
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    files={'index.html':shell('','SQL 经营分析实战','SQL for business analysis',home),**{f'{key}/index.html':lesson_page(key) for key in LESSONS},'quarterly/index.html':quarter_page(),'market/index.html':market_page(),'files/market.sql':MARKET_SCHEMA,'files/market-answers.sql':MARKET_QUERIES,'files/rollout.sql':SCHEMA,'files/answers.sql':QUERIES,'files/run_sql.py':(SRC/'run_sql.py').read_text(encoding='utf-8'),'files/quarterly.sql':QUARTER_SCHEMA,'files/quarterly-answers.sql':QUARTER_QUERIES,'files/quarterly-brief.md':BRIEF_MD}
    for name,content in files.items():
        path=OUT/name
        if args.check:assert path.read_text(encoding='utf-8')==content,name
        else:path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content,encoding='utf-8')
    print(f'SQL course: 6 independent pages, 16 fictional + 6 actual-quarter + 5 market queries, 8 downloads; source sha256 {SOURCE_SHA}.')
if __name__=='__main__':main()
