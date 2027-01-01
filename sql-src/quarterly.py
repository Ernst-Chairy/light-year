"""Public Global-e quarter facts, independent expectations and original SQL practice.

Source: the existing career/business-performance CSV; this module performs no
network requests and does not manufacture transactions or missing quarters.
"""
from __future__ import annotations
import csv,hashlib,re
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'career/cases/business-performance/company-quarter.csv'
SOURCE_SHA=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
SOURCE_PATH=SOURCE.relative_to(ROOT).as_posix()
with SOURCE.open(encoding='utf-8',newline='') as f: RAW=list(csv.DictReader(f))

def period_key(period):
    assert re.fullmatch(r'[0-9]{4}Q[1-4]',period),period
    return int(period[:4])*4+int(period[-1])-1

def value(row,name):
    raw=row[name]
    return int(raw) if raw!='' else None

DATA={}
for row in RAW:
    key=period_key(row['period'])
    assert key not in DATA
    assert row['comparative'] in ('yes','no')
    assert row['source_url'].startswith('https://investors.global-e.com/news-releases/')
    assert period_key(row['release_period'])>=key
    rev,cogs,gp=(value(row,n) for n in ('revenue','cogs','gross_profit'))
    # These selected columns are complete in this particular published vintage.
    # Never cast blank to zero: changing the vintage requires independent review.
    assert None not in (rev,cogs,gp) and rev>0 and cogs>=0 and gp>=0 and rev-cogs==gp
    DATA[key]=(row['period'],rev,cogs,gp,row['release_period'],row['comparative'],row['source_url'])
KEYS=sorted(DATA)
assert len(RAW)==len(DATA)==19 and KEYS==list(range(period_key('2022Q1'),period_key('2026Q3')+1))
def fmt(value):return 'NULL' if value is None else str(int(value)) if isinstance(value,int) else "'"+value.replace("'","''")+"'"
SCHEMA="""-- Light-Year / Global-e Online Ltd. actual public quarterly disclosures.
-- Amounts USD thousands; source provenance is retained for every row.
-- Rebuild from the existing company-quarter.csv; no customer transactions or private data.
PRAGMA foreign_keys = ON;
BEGIN;
CREATE TABLE quarterly_reports (
  period TEXT PRIMARY KEY CHECK (period GLOB '[0-9][0-9][0-9][0-9]Q[1-4]'),
  revenue_usd_k INTEGER, cogs_usd_k INTEGER, gross_profit_usd_k INTEGER,
  release_period TEXT NOT NULL,
  comparative TEXT NOT NULL CHECK (comparative IN ('yes','no')),
  source_url TEXT NOT NULL
);
"""
SCHEMA+=f'-- Source: {SOURCE_PATH}\n-- Source SHA-256: {SOURCE_SHA}\n'
SCHEMA+=''.join('INSERT INTO quarterly_reports VALUES ('+', '.join(fmt(v) for v in DATA[key])+');\n' for key in KEYS)
SCHEMA+='COMMIT;\n'

# An independent Python result engine, not SQL itself, provides every expected
# row. Decimal HALF_UP matches SQLite ROUND for these actual finite values.
def rounded(value):return float(Decimal(value).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))
def percent(n,d):
    return None if n is None or d in (None,0) else rounded(Decimal(n)*100/Decimal(d))
def growth(cur,previous):
    return None if previous is None else percent(cur-previous,previous)
def previous(k,lag):return DATA.get(k-lag)
def rolling(k):
    window=[DATA[i] for i in range(k-3,k+1) if i in DATA]
    if len(window)!=4 or any(r[1] is None or r[3] is None for r in window):return len(window),None,None,None
    revenue=sum(r[1] for r in window);profit=sum(r[3] for r in window)
    # The fourth result is diagnostic only, intentionally not the portfolio ratio.
    average=rounded(sum(Decimal(r[3])*100/Decimal(r[1]) for r in window)/4)
    return 4,revenue,percent(profit,revenue),average

BASE="""WITH q AS (
  SELECT period, revenue_usd_k, cogs_usd_k, gross_profit_usd_k,
         4 * CAST(substr(period, 1, 4) AS INTEGER)
           + CAST(substr(period, 6, 1) AS INTEGER) - 1 AS qkey
  FROM quarterly_reports
)"""
WINDOW="""w AS (
  SELECT *,
         COUNT(*) OVER last4 AS n,
         COUNT(revenue_usd_k) OVER last4 AS nr,
         COUNT(gross_profit_usd_k) OVER last4 AS ng,
         MAX(qkey) OVER last4 - MIN(qkey) OVER last4 AS span,
         SUM(revenue_usd_k) OVER last4 AS rev4,
         SUM(gross_profit_usd_k) OVER last4 AS gp4,
         AVG(100.0 * gross_profit_usd_k
             / NULLIF(revenue_usd_k, 0)) OVER last4 AS avg_pct
  FROM q
  WINDOW last4 AS (
    ORDER BY qkey ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
  )
)"""
COMPLETE='n = 4 AND nr = 4 AND ng = 4 AND span = 3'
PAIR_PERIODS=('2022Q4','2023Q1','2023Q4','2024Q1')
ROLL_PERIODS=('2022Q1','2022Q2','2022Q3','2022Q4','2023Q1','2025Q4','2026Q1','2026Q2','2026Q3')
BRIEF_KEYS=KEYS[-4:]
Q1=BASE+"""
SELECT COUNT(*) AS rows,
       COUNT(DISTINCT period) AS unique_periods,
       MIN(period) AS first_period, MAX(period) AS last_period,
       MAX(qkey) - MIN(qkey) + 1 AS expected_quarters,
       SUM(CASE WHEN revenue_usd_k IS NULL
                  OR gross_profit_usd_k IS NULL THEN 1 ELSE 0 END)
         AS incomplete_amount_rows
FROM q;"""
Q2=BASE+"""
SELECT period, qkey, revenue_usd_k, gross_profit_usd_k
FROM q
WHERE period IN ('2022Q4', '2023Q1', '2023Q4', '2024Q1')
ORDER BY qkey;"""
Q3=BASE+"""
SELECT c.period, c.revenue_usd_k,
       p.period AS prior_quarter,
       p.revenue_usd_k AS prior_revenue_k,
       ROUND(100.0 * (c.revenue_usd_k - p.revenue_usd_k)
             / NULLIF(p.revenue_usd_k, 0), 2) AS qoq_pct,
       y.period AS prior_year_quarter,
       ROUND(100.0 * (c.revenue_usd_k - y.revenue_usd_k)
             / NULLIF(y.revenue_usd_k, 0), 2) AS yoy_pct
FROM q AS c
LEFT JOIN q AS p ON p.qkey = c.qkey - 1
LEFT JOIN q AS y ON y.qkey = c.qkey - 4
ORDER BY c.qkey;"""
Q4=BASE+""", filtered AS (
  SELECT * FROM q WHERE period <> '2025Q2'
), lagged AS (
  SELECT *, LAG(period) OVER (ORDER BY qkey) AS lag_period,
         LAG(qkey) OVER (ORDER BY qkey) AS lag_key,
         LAG(revenue_usd_k) OVER (ORDER BY qkey) AS lag_rev
  FROM filtered
)
SELECT period, lag_period, qkey - lag_key AS distance,
       ROUND(100.0 * (revenue_usd_k - lag_rev)
             / NULLIF(lag_rev, 0), 2) AS naive_qoq_pct,
       CASE WHEN qkey - lag_key = 1 THEN
         ROUND(100.0 * (revenue_usd_k - lag_rev)
               / NULLIF(lag_rev, 0), 2)
       END AS guarded_qoq_pct
FROM lagged
WHERE period IN ('2025Q1', '2025Q3', '2025Q4')
ORDER BY qkey;"""
Q5=BASE+', '+WINDOW+f"""
SELECT period, n AS rows_in_frame,
       CASE WHEN {COMPLETE}
            THEN rev4 END AS rolling_revenue_k,
       CASE WHEN {COMPLETE}
            THEN ROUND(100.0 * gp4 / NULLIF(rev4, 0), 2)
       END AS rolling_margin_pct,
       CASE WHEN {COMPLETE}
            THEN ROUND(avg_pct, 2) END AS unweighted_pct
FROM w
WHERE period IN ('2022Q1', '2022Q2', '2022Q3', '2022Q4',
                 '2023Q1', '2025Q4', '2026Q1', '2026Q2', '2026Q3')
ORDER BY qkey;"""
Q6=BASE+', '+WINDOW+f"""
SELECT c.period, c.revenue_usd_k,
       ROUND(100.0 * (c.revenue_usd_k - p.revenue_usd_k)
             / NULLIF(p.revenue_usd_k, 0), 2) AS qoq_pct,
       ROUND(100.0 * (c.revenue_usd_k - y.revenue_usd_k)
             / NULLIF(y.revenue_usd_k, 0), 2) AS yoy_pct,
       ROUND(100.0 * c.gross_profit_usd_k
             / NULLIF(c.revenue_usd_k, 0), 2) AS gross_margin_pct,
       CASE WHEN c.n=4 AND c.nr=4 AND c.ng=4 AND c.span=3
            THEN c.rev4 END AS rolling_revenue_k,
       CASE WHEN c.n=4 AND c.nr=4 AND c.ng=4 AND c.span=3
            THEN ROUND(100.0 * c.gp4 / NULLIF(c.rev4, 0), 2)
       END AS rolling_margin_pct
FROM w AS c
LEFT JOIN q AS p ON p.qkey = c.qkey - 1
LEFT JOIN q AS y ON y.qkey = c.qkey - 4
ORDER BY c.qkey DESC
LIMIT 4;"""
# Independently expected results.
E1=[(19,19,'2022Q1','2026Q3',19,0)]
E2=[(DATA[k][0],k,DATA[k][1],DATA[k][3]) for k in KEYS if DATA[k][0] in PAIR_PERIODS]
E3=[]
for k in KEYS:
    cur=DATA[k];p=previous(k,1);y=previous(k,4)
    E3.append((cur[0],cur[1],p[0] if p else None,p[1] if p else None,growth(cur[1],p[1] if p else None),y[0] if y else None,growth(cur[1],y[1] if y else None)))
E4=[];filtered=[k for k in KEYS if DATA[k][0]!='2025Q2']
for i,k in enumerate(filtered):
    if DATA[k][0] not in ('2025Q1','2025Q3','2025Q4'):continue
    prior=filtered[i-1];distance=k-prior
    naive=growth(DATA[k][1],DATA[prior][1])
    E4.append((DATA[k][0],DATA[prior][0],distance,naive,naive if distance==1 else None))
E5=[(DATA[k][0],*rolling(k)) for k in KEYS if DATA[k][0] in ROLL_PERIODS]
E6=[]
for k in reversed(BRIEF_KEYS):
    cur=DATA[k];p=previous(k,1);y=previous(k,4);_,rev4,margin4,_=rolling(k)
    E6.append((cur[0],cur[1],growth(cur[1],p[1] if p else None),growth(cur[1],y[1] if y else None),percent(cur[3],cur[1]),rev4,margin4))

# Every answer is shown only in a native details disclosure, with original
# bilingual reasoning and independently calculated expected output.
LESSON=[
('quarter-grain',('17｜确认数据粒度与完整性','17 | Audit the grain and coverage'),
 ('在计算增长率之前，核实一行代表一个公司季度。输出总行数、唯一季度数、首末季度、应有季度数、收入或毛利缺值行数。先预测：为什么不能把财报发布日期当作数据主键？','Before calculating growth, prove that each row is one company quarter. Return row count, distinct periods, first and last periods, expected consecutive quarters and the count missing revenue or gross profit. Why is the release date not the observation key?'),Q1,
 ('先以 period 表示被报告季度而非发布日期；同一季度可能在次年财报比较列再次披露，本样本已选择一个来源。期序差加1=19，结合唯一键确认无缺期。缺值统计为0只适用于此快照，不代表任何财报都会完整。','Period is the observed quarter, not its publication date. A prior-year figure can appear in a later release’s comparative column; this snapshot chooses one observation per period. The key span plus one equals 19; with unique keys, this proves consecutive coverage. Zero missing values describes this snapshot only.'),E1),
('quarter-keys',('18｜跨年不间断的季度键','18 | Build a continuous quarter key'),
 ('为2022Q4、2023Q1、2023Q4、2024Q1输出整数季度键、收入和毛利。说明为什么用年份乘4再加季度号减1，而不是把2022Q4转成20224后机械减1。','Construct an integer key for 2022Q4, 2023Q1, 2023Q4 and 2024Q1, alongside revenue and gross profit. Explain why year × 4 + quarter − 1 is safer than subtracting one from 20224.'),Q2,
 ('substr提取年份和季度，CAST显式转换为整数。2022Q4键8091，下一季2023Q1键8092，差恰为1；同比差4。不要将季度时间序列视为普通编号20224、20231。金额维持千美元原始精度，不提前四舍五入。','SUBSTR extracts the year and quarter; CAST makes both numeric. 2022Q4 is 8091 and 2023Q1 is 8092, exactly one apart. The same quarter a year earlier is four keys back. A label such as 20224 is not a continuous time index. Keep monetary inputs at their reported USD-thousand precision.'),E2),
('quarter-join',('19｜正确连接上季度与去年同期','19 | Join the right comparison periods'),
 ('逐季计算收入环比和同比，保留所有19季度及实际比较期。首季及首年没有足够历史数据，结果应是NULL，不是0。计算之前先预测2022Q1和2023Q1分别能否求同比。','Calculate revenue quarter-on-quarter and year-on-year for all 19 quarters, returning the actual comparison periods. Keep unavailable comparisons as NULL, not zero. Predict whether 2022Q1 and 2023Q1 can yield a year-on-year rate.'),Q3,
 ('LEFT JOIN从当期表出发：qkey−1取连续上季，qkey−4取去年同期。缺前期时连接列为NULL，算术自然仍为NULL；NULLIF避免零分母。环比差额除以上季度收入，同比除以去年同期收入。100.0触发浮点比例，最后才保留两位。这里没有用2026Q4，因为尚未披露。','Begin with every current quarter using LEFT JOIN. Key minus one is the previous calendar quarter; minus four is the same quarter last year. A missing match yields NULL, and NULLIF protects a zero denominator. Divide each change by the corresponding comparison revenue. The literal 100.0 enables fractional arithmetic; only the final displayed rate is rounded. 2026Q4 is not reported.'),E3),
('quarter-gap',('20｜LAG并不自动理解日历','20 | LAG does not know the calendar'),
 ('这是刻意过滤练习：在查询中暂时去掉真实2025Q2记录（源文件没有缺失），比较无保护LAG和检查季度键差的环比。观察2025Q3，计算结果为什么不是实际环比？','Controlled omission exercise: temporarily filter out the real 2025Q2 observation in the query; the source file is complete. Compare an unguarded LAG calculation with one that checks the quarter-key distance. Why is the resulting 2025Q3 rate not a true quarter-on-quarter rate?'),Q4,
 ('LAG获得排序后的上一行，而非上一自然季度。2025Q3在过滤后向前跳至2025Q1，键差为2；无保护计算是两个季度间变化。CASE只在差为1时计算，其他情况保留NULL。窗口运算之后才筛出展示的3行，避免先筛小范围改变LAG。','LAG returns the previous row in sort order, not the previous calendar quarter. After the deliberate omission, 2025Q3 points to 2025Q1, two keys back. The unguarded rate spans two quarters. CASE computes only when the distance is one; otherwise it stays NULL. Select the three display rows after calculating windows, so the display filter does not corrupt LAG.'),E4),
('quarter-roll',('21｜滚动四季：总毛利÷总收入','21 | Rolling four quarters: total profit ÷ total revenue'),
 ('用窗口计算滚动四季收入、毛利率，并与季度毛利率简单平均比较。首三个窗口不完整，显示NULL；同时验证4行、完整金额和季度跨度为3。为什么较大收入季度应该获得更高权重？','Use a trailing-four-quarter window to calculate revenue and gross margin, and compare it with the unweighted mean of quarterly margins. The first three incomplete windows must remain NULL. Verify four rows, complete amounts and a key span of three. Why should higher-revenue quarters receive greater weight?'),Q5,
 ('ROWS按行数取当前及前三行，不保证自然季度连续，所以同时核对COUNT(*)、非空金额个数和MAX−MIN=3。只有完整窗口才显示合计和毛利率；累计毛利除以累计收入是收入加权毛利率，不能把四个季度百分数直接平均。窗口内用原始金额和未取整比例。','ROWS selects the current plus three preceding rows; that does not guarantee calendar continuity. Check row count, non-null money columns and max-minus-min key equal to three. Publish the rolling result only for a complete frame. Total gross profit divided by total revenue is revenue-weighted; an arithmetic average of quarterly percentages is a different measure. Keep unrounded inputs inside the frame.'),E5),
('quarter-brief',('22｜向经营经理提交一张表','22 | Deliver a management-ready table'),
 ('组合前面两类方法，从末四季度返回收入、环比、同比、单季毛利率、完整滚动四季收入和毛利率。写3句话：一项收入观察、一项毛利率观察、一个需要核实的解释。只报告已披露事实，不把收购或季节性当成已证明原因。','Combine calendar joins and full-frame windows. For the last four quarters, return revenue, quarter-on-quarter growth, year-on-year growth, current margin, rolling four-quarter revenue and rolling margin. Write three sentences: one revenue observation, one margin observation and one explanation requiring evidence. Do not claim acquisitions or seasonality caused the changes.'),Q6,
 ('先完成所有季度的窗口计算，再关联比较季度、按最新排序取4行，否则提前LIMIT会使首几个窗口缺历史。比较毛利率时用百分点之差，不能说成同样的百分比增长。2026Q3 Passport收购及业务范围变化需查原财报；本表只是管理问题的起点，不能识别因果或有机增长率。','Calculate windows over the full series first, then join comparison quarters and limit to the latest four. An early LIMIT silently truncates historical frames. Changes in margin are percentage-point differences, not the same thing as relative percentage growth. The 2026Q3 Passport acquisition and changes in business scope warrant reading the disclosures. This table starts the management discussion; it does not identify causality or organic growth.'),E6)
]
STEPS={
 'quarter-grain':[
   ('先把季度期序构造成连续整数，再查原始记录。','Build a continuous integer quarter key from the observed period.'),
   ('对比行数、唯一季度数及期序跨度加1，判断是否重复或断档。','Compare row count, distinct periods and key span plus one to detect duplicates or gaps.'),
   ('单独检查金额NULL；不要把缺失当零，也不要把发布日期当观察期。','Audit missing amounts separately; never equate missing with zero or release date with observation period.')],
 'quarter-keys':[
   ('substr(period,1,4)提取年份，substr(period,6,1)提取季度。','Extract the year with substr(period,1,4) and quarter with substr(period,6,1).'),
   ('转成整数后用4×年份+季度−1，跨年仍连续。','Cast to integers and use 4 × year + quarter − 1; the sequence crosses years continuously.'),
   ('排序后对照跨年的两个相邻键，金额仍为源表单位。','Sort and inspect adjacent keys across year-end; keep the original amount unit.')],
 'quarter-join':[
   ('同一季度表分别命名c、p、y；当期每行最多匹配一个上季和一个去年同期。','Alias the same table c, p and y; each current row matches at most one prior quarter and one prior-year quarter.'),
   ('使用LEFT JOIN；找不到比较期时p或y为空，而非删除当期行。','Use LEFT JOIN so unavailable comparisons yield NULL without dropping the current row.'),
   ('差额除以相应比较期收入，用100.0计算百分比，NULLIF防止零分母。','Divide the change by the relevant comparison revenue, use 100.0 for percentages and NULLIF for a zero denominator.')],
 'quarter-gap':[
   ('在filtered CTE中刻意省略一条真实记录，保持源表不变。','Deliberately omit one real row in the filtered CTE, leaving the original table unchanged.'),
   ('lagged CTE同时取上一行的期序和收入，不只取金额。','In the lagged CTE, retain both the prior row’s key and revenue, not the amount alone.'),
   ('只有期序差1才称环比；外层再筛出展示行。','Call the result quarter-on-quarter only when the key distance is one, then filter display rows in the outer query.')],
 'quarter-roll':[
   ('定义当前行及前三行的last4窗口，计算行数、跨度和两项金额的非空计数。','Define last4 as the current plus three preceding rows; calculate frame size, span and non-null counts for both money columns.'),
   ('完整窗口内分别SUM收入与毛利，毛利合计除以收入合计。','Within a complete frame, sum revenue and gross profit separately, then divide total gross profit by total revenue.'),
   ('同时输出四季毛利率的简单平均作对照；它不是滚动实际毛利率。','Show the simple average of quarterly margins for contrast; it is not the actual rolling gross margin.')],
 'quarter-brief':[
   ('先从19季完整资料计算全部滚动窗口，再按季度键关联上季和去年同期。','Calculate rolling frames over all 19 observations before joining previous-quarter and prior-year keys.'),
   ('输出统一列与单位后，按最新季度排序取4行。','Return consistent columns and units first, then sort newest-first and limit to four quarters.'),
   ('收入增长率和毛利率百分点分开表述；留出原报表查证的问题。','Distinguish revenue growth from percentage-point changes in margin; leave a question that needs a source-disclosure check.')]
}
LATEST=E6[0]
PRIOR=E6[1]
# Percentage-point difference computed from full-precision ratios independently.
POINTS=rounded(Decimal(DATA[KEYS[-1]][3])*100/Decimal(DATA[KEYS[-1]][1])-Decimal(DATA[KEYS[-2]][3])*100/Decimal(DATA[KEYS[-2]][1]))
def show_num(v):return 'NULL' if v is None else f'{v:,}' if isinstance(v,int) else f'{v:.2f}'
BRIEF_MD="""# Global-e | Quarter-end management brief / 季度经营简报

Source / 来源: existing public Global-e company-quarter.csv (2022Q1–2026Q3), USD thousands / 千美元. 2026Q4 not reported / 未披露. The figures are actual publicly reported company data, not investment advice or a customer-transaction dataset. 本文仅为实际公开财报的教育练习，不构成投资建议，也不是客户交易数据。

| Quarter 季度 | Revenue 收入 USD k | QoQ 环比 % | YoY 同比 % | Gross margin 毛利率 % | Rolling 4Q revenue 滚动收入 USD k | Rolling 4Q margin 滚动毛利率 % |
|---|---:|---:|---:|---:|---:|---:|
"""+''.join('| '+' | '.join(show_num(x) if isinstance(x,(int,float)) or x is None else x for x in row)+' |\n' for row in E6)+f"""
- Revenue in {LATEST[0]} was USD {LATEST[1]:,}k, up {LATEST[2]:.2f}% quarter-on-quarter and {LATEST[3]:.2f}% year-on-year. / {LATEST[0]}收入为{LATEST[1]:,}千美元，环比增长{LATEST[2]:.2f}%，同比增长{LATEST[3]:.2f}%。
- Gross margin was {LATEST[4]:.2f}%, a {POINTS:+.2f} percentage-point change from {PRIOR[0]}. The complete rolling four-quarter margin was {LATEST[6]:.2f}%, calculated from summed gross profit and revenue. / 单季毛利率为{LATEST[4]:.2f}%，较{PRIOR[0]}变化{POINTS:+.2f}个百分点；滚动四季毛利率为{LATEST[6]:.2f}%，按四季毛利合计除以收入合计计算。
- Check whether acquisition scope, holiday seasonality and other factors influenced the reported changes. The Passport acquisition in 2026Q3 is a reason to examine the original disclosures, not proof of a quantified causal effect or organic growth. / 核实收购口径、季节性等因素是否影响披露变动。2026Q3 Passport收购是进一步查证的线索，不是已量化的因果关系或有机增长结论。

Sources / 来源:
- https://investors.global-e.com/financials-filings/quarterly-results/
- https://career.light-year.space/cases/business-performance/company-quarter.csv
- Latest release / 最新财报: {DATA[KEYS[-1]][6]}
"""
