"""Build executable SQLite practice and bilingual lessons from the PM course inputs."""
from __future__ import annotations
import argparse,csv,html,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'sql-src'; PM=ROOT/'pm-src'; OUT=ROOT/'learn/sql'; BASE='/learn/sql/'
sys.path.insert(0,str(SRC))
from queries import LESSONS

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
def result(id):
    columns,rows=RESULTS[id]
    head=''.join(f'<th scope="col">{h(c)}</th>' for c in columns)
    items=''.join('<tr>'+''.join('<td>'+h('NULL' if v is None else v)+'</td>' for v in row)+'</tr>' for row in rows)
    if not rows:items=f'<tr><td colspan="{len(columns)}">'+b('span','没有符合条件的记录','No matching rows')+'</td></tr>'
    return '<p class="result-count">'+b('span',f'实际 SQLite 结果 · {len(rows)} 行',f'Actual SQLite result · {len(rows)} row(s)')+'</p>'+b('p','窄屏结果表可横向滑动，保留完整列名。','On narrow screens, scroll the result table horizontally to see every column.',' class="sql-scroll-hint"')+'<div class="table-wrap" role="region" aria-label="SQL result table" tabindex="0"><table><thead><tr>'+head+'</tr></thead><tbody>'+items+'</tbody></table></div>'
def exercise(record):
    id,title,prompt,sql,exp,_=record
    return '<section class="sheet query-sheet" id="'+h(id)+'">'+b('h2',*title)+p(*prompt)+'<details>'+b('summary','查看逐步解答与真实查询结果','Reveal worked query and verified results')+'<div class="query-toolbar">'+b('button','复制 SQL','Copy SQL',' class="secondary copy-sql" type="button"')+'<span class="copy-feedback" role="status"></span></div>'+code(sql)+result(id)+p(*exp)+'</details></section>'
def title(k,z,e,lead):return '<div class="excel-title"><p class="kicker">BUSINESS SQL / '+k+'</p>'+b('h1',z,e)+p(*lead)+'</div>'
def file(name,z,e): return a(BASE+'files/'+name,z,e,' class="secondary" download')
def downloads(include_answers=False):
    return '<div class="download-pair">'+file('rollout.sql','项目数据库 SQL · 建表与样本','Project database SQL · schema and data')+file('run_sql.py','本地练习器 · Python','Local runner · Python')+(file('answers.sql','已验证的16条查询 · SQL','16 verified queries · SQL') if include_answers else '')+'</div>'
def shell(path,z,e,body):
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#080e1d"><title>{h(z)} · Light-Year Learn</title><meta name="description" content="{h(z+' / '+e)}"><link rel="canonical" href="https://learn.light-year.space/sql/{path}"><link rel="icon" href="/home/star.svg" type="image/svg+xml"><link rel="stylesheet" href="/learn/portal.css"><link rel="stylesheet" href="/learn/excel/course.css"><link rel="stylesheet" href="/learn/sql/course.css"><link rel="stylesheet" href="/home/design.css"><script defer src="/learn/excel/course.js"></script><script defer src="/learn/sql/course.js"></script></head>
<body data-section="sql" data-title-zh="{h(z)}" data-title-en="{h(e)}"><a class="skip" href="#main" data-en="Skip to content">跳到内容</a><header class="header shell ly-mast"><a class="brand ly-brand" href="https://learn.light-year.space/"><img src="/home/star.svg" width="35" height="35" alt="">Light-Year <small> / LEARN</small></a><nav aria-label="Course navigation">{a(BASE,'总览','Overview')}{a(BASE+'basics/','基础查询','Basics')}{a(BASE+'joins/','汇总关联','Joins')}{a(BASE+'analysis/','经营分析','Analysis')}</nav><button type="button" id="language" aria-label="Switch to English">EN</button></header><main class="shell excel-main sql-main" id="main">{body}</main><footer class="shell footer">{a('https://learn.light-year.space/','学习空间','Learning library')}{a('https://learn.light-year.space/career-roadmap/week-2/','第二周学习路线','Week 2 pathway')}{a('https://learn.light-year.space/project-management/','项目管理实战','Project delivery case')}</footer></body></html>'''
home=title('FIELD GUIDE','SQL 经营分析实战','SQL for business analysis',('用之前的海外设备交付案例从表格进入数据库。理解数据粒度、独立写查询，最后核对项目进度、成本与风险。','Move the overseas rollout case from spreadsheets into a database. Understand row grain, write queries independently, and reconcile schedule, costs and risks.'))
home+='<div class="scope-note">'+p('所有数据均为原创模拟。网页展示实际经过 SQLite 执行核对的查询结果，但不会在浏览器执行你输入的 SQL；使用下方可下载的本地练习器运行查询。没有账户、远程服务或个人数据记录。','All data is original and fictional. The page shows results verified by actual SQLite execution; it does not run your own SQL in the browser. Use the downloadable local runner to execute queries. No account, remote service or personal-data recording is required.')+'</div>'
home+='<div class="sql-facts">'+''.join('<div><strong>'+n+'</strong>'+b('span',z,e)+'</div>' for n,z,e in [('6','关系表','Relational tables'),('16','可运行查询','Executable queries'),('3','独立实战课','Lessons')])+'</div>'
home+='<div class="sql-lessons">'+''.join('<article class="sheet route-card"><p class="kicker">'+tag+'</p>'+b('h2',z,e)+p(dz,de)+a(BASE+path,'进入本课 →','Open lesson →',' class="primary"')+'</article>' for tag,z,e,dz,de,path in [('01 / 45–60 MIN','基础查询','Query foundations','SELECT、WHERE、NULL、排序、LIMIT；区分预测延期与实际逾期。','SELECT, WHERE, NULL, sorting and LIMIT; distinguish forecast slip from overdue tasks.','basics/'),('02 / 60–90 MIN','聚合与关联','Aggregation and joins','GROUP BY、HAVING、LEFT JOIN、COUNT、重复预算陷阱。','GROUP BY, HAVING, LEFT JOIN, COUNT and the duplicated-budget trap.','joins/'),('03 / 60–90 MIN','CTE、窗口与报告','CTEs, windows and reporting','子查询、WITH、RANK、ROW_NUMBER、累计费用与项目报告。','Subqueries, WITH, RANK, ROW_NUMBER, running spend and a project brief.','analysis/')])+'</div>'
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
    next_page={'basics':('joins/','下一课：聚合与关联 →','Next: aggregation and joins →'),'joins':('analysis/','下一课：CTE和窗口 →','Next: CTEs and windows →')}.get(key)
    body+='<nav class="excel-pager" aria-label="Lesson navigation">'+a(BASE,'← 课程总览','← Course overview',' class="secondary"')+(a(BASE+next_page[0],next_page[1],next_page[2],' class="primary"') if next_page else a('https://learn.light-year.space/career-roadmap/week-2/','返回第二周学习路线 →','Return to week 2 pathway →',' class="primary"'))+'</nav>'
    return shell(key+'/',z,e,body)
home+=section('官方参考','Official references','<ul class="references">'+''.join('<li>'+a(url,z,e)+'</li>' for url,z,e in [('https://www.sqlite.org/lang_select.html','SQLite · SELECT与关联','SQLite · SELECT and joins'),('https://www.sqlite.org/lang_with.html','SQLite · WITH与CTE','SQLite · WITH and CTEs'),('https://www.sqlite.org/windowfunctions.html','SQLite · 窗口函数','SQLite · Window functions'),('https://www.sqlite.org/cli.html','SQLite · 命令行','SQLite · Command-line shell'),('https://docs.python.org/3.12/library/sqlite3.html','Python · sqlite3 文档','Python · sqlite3 documentation')])+'</ul>')
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    files={'index.html':shell('','SQL 经营分析实战','SQL for business analysis',home),**{f'{key}/index.html':lesson_page(key) for key in LESSONS},'files/rollout.sql':SCHEMA,'files/answers.sql':QUERIES,'files/run_sql.py':(SRC/'run_sql.py').read_text(encoding='utf-8')}
    for name,content in files.items():
        path=OUT/name
        if args.check:assert path.read_text(encoding='utf-8')==content,name
        else:path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content,encoding='utf-8')
    print('SQL delivery course: 4 independent pages, 6 tables, 16 executed query results; 3 downloadable files.')
if __name__=='__main__':main()
