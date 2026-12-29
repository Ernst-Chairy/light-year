"""Original exercises: query, bilingual prompt/explanation and independently expected rows."""
LESSONS={
"basics":[
("read",("01 · 先看表","01 · Read the table"),("项目原始任务表有几行？选出任务ID、工期和目标交付物，按ID升序。","How many tasks are in the original table? Select the ID, duration and deliverable, ordered by ID."),"""SELECT task_id, baseline_workdays, deliverable
FROM tasks
ORDER BY task_id;""",("SELECT 选择列；FROM 指定表；ORDER BY 保证顺序。每行是一项任务，而不是一次费用。不要依赖数据库默认行顺序。","SELECT chooses columns; FROM names the table; ORDER BY makes the order explicit. Each row is a task, not an expense. Never rely on implicit ordering."),[("A",2,"site clearance"),("B",4,"delivery receipt"),("C",3,"trained operators"),("D",2,"signed integration tests"),("E",1,"handover acceptance")]),
("filter",("02 · 当前未完成任务","02 · Find unfinished tasks"),("截至第5日，找出实际完成日为空的任务，按预测完工日升序。","At day 5, find tasks without an actual finish, sorted by forecast finish."),"""SELECT task_id, status, forecast_finish_day
FROM task_status
WHERE actual_finish_day IS NULL
ORDER BY forecast_finish_day, task_id;""",("NULL 表示未记录实际完成日，不能用 = NULL；这里指未完成，并非缺失数据可一律填0。B、D、E尚未完成，但第5日没有任何任务已超过其基线截止。","NULL means no actual finish has been recorded. Use IS NULL, not = NULL. Here it denotes unfinished work, not a missing value to be replaced with zero. B, D and E are unfinished, but none is overdue against its baseline at day 5."),[("B","in_progress",9),("D","pending",11),("E","pending",12)]),
("delay",("03 · 预测延期和真实逾期","03 · Forecast delay versus overdue"),("筛选预测完工日晚于计划完工日的任务，并计算推迟天数。","Find tasks forecast to finish after their baseline and calculate the slippage."),"""SELECT task_id, baseline_finish_day,
       forecast_finish_day,
       forecast_finish_day - baseline_finish_day AS slip_days
FROM task_status
WHERE forecast_finish_day > baseline_finish_day
ORDER BY slip_days DESC, task_id;""",("预测延期是预计比基线晚，不等于当前已逾期。B、D、E各推迟3天；它们发生在同一关键路径上，不能相加说项目延期9天。","Forecast delay is an expected slip, not current lateness. B, D and E each slip three days; they lie on the same chain, so do not add the three slips and claim a nine-day project delay."),[("B",6,9,3),("D",8,11,3),("E",9,12,3)]),
("top",("04 · 最高两笔已发生费用","04 · Two largest incurred expenses"),("从费用表选出金额最大的两笔，金额相同按费用ID排序。","Select the two largest expenses, breaking ties by expense ID."),"""SELECT expense_id, task_id, amount_cny
FROM expenses
ORDER BY amount_cny DESC, expense_id
LIMIT 2;""",("先明确粒度是费用行，然后排序再 LIMIT。20,000 是 B 的预付款支出，不表示 B 已经收货。","First identify the grain as an expense row; sort before LIMIT. B's CNY 20,000 deposit is not proof of completed delivery."),[("X03","B",20000),("X04","C",4000)]),
("self-overdue",("练习 · 第5日实际逾期的任务","Practice · Tasks actually overdue at day 5"),("同时满足未完成并且基线完成日已严格早于当前检查日。先自己写查询。","Find unfinished tasks whose baseline finish is strictly before the checkpoint. Write the query yourself first."),"""SELECT task_id
FROM task_status
WHERE actual_finish_day IS NULL
  AND baseline_finish_day < as_of_day
ORDER BY task_id;""",("结果0行是有效答案。这里按题中严格早于检查日的规则，不把当天到期但未完成的任务混为过去逾期；实际业务应明确检查的时点与口径。","Zero rows is a valid answer. Here the question explicitly uses a strict earlier-than-checkpoint rule, distinguishing due today from overdue from a prior day. Define the real business cutoff before treating due-today work as late."),[])
],
"joins":[
("sum",("05 · 按任务汇总费用","05 · Group expenses by task"),("计算有已发生费用的任务的费用行数与累计金额。","For tasks with expense rows, count transactions and sum incurred cost."),"""SELECT task_id, COUNT(*) AS expense_rows,
       SUM(amount_cny) AS incurred_cny
FROM expenses
GROUP BY task_id
ORDER BY task_id;""",("GROUP BY 将多个费用行折成每任务一行；A 有2笔，C 有2笔。D、E不存在费用行，因此不出现在这里；这不等于任务不存在。","GROUP BY collapses expense rows to one row per task. A and C each have two entries. D and E have no expense rows, so they do not appear in this result."),[("A",2,5000),("B",1,20000),("C",2,6000)]),
("having",("06 · 筛选累计成本","06 · Filter grouped costs"),("哪些任务累计已发生成本至少6,000元？","Which tasks have at least CNY 6,000 incurred in total?"),"""SELECT task_id, SUM(amount_cny) AS incurred_cny
FROM expenses
GROUP BY task_id
HAVING SUM(amount_cny) >= 6000
ORDER BY incurred_cny DESC, task_id;""",("WHERE 在聚合前筛行，HAVING 在聚合后筛组。不能用 WHERE amount_cny>=6000 替代，因为 C 的两笔较小费用合计正好6000。","WHERE filters individual rows before grouping; HAVING filters groups after aggregation. WHERE amount_cny>=6000 would incorrectly omit C's two smaller expenses that add up to 6000."),[("B",20000),("C",6000)]),
("left",("07 · 保留没有费用行的任务","07 · Keep tasks without expense entries"),("用 LEFT JOIN 保留5项任务，为本例明确没有已发生费用的任务显示0；用 COUNT(e.expense_id) 数实际匹配行。","Use LEFT JOIN to retain all five tasks. Show zero for tasks known to have no incurred expense, and count actual matched expenses."),"""SELECT t.task_id,
       COUNT(e.expense_id) AS expense_rows,
       COALESCE(SUM(e.amount_cny), 0) AS incurred_cny
FROM tasks AS t
LEFT JOIN expenses AS e ON e.task_id = t.task_id
GROUP BY t.task_id
ORDER BY t.task_id;""",("COUNT(*) 会把LEFT JOIN补出的空行算成1；COUNT(e.expense_id) 才是实际费用笔数。本案例费用表在检查点完整，因此D/E可采用0；从不完整的抽样表不能推断真实成本为0。","COUNT(*) would count the placeholder row from LEFT JOIN. COUNT(e.expense_id) counts actual expenses. The ledger is complete at this fictional checkpoint, so D/E may be shown as zero; do not generalise this to incomplete ledgers."),[("A",2,5000),("B",1,20000),("C",2,6000),("D",0,0),("E",0,0)]),
("fanout",("08 · 识别错误关联","08 · Recognise join fan-out"),("下面的写法为什么会得到错误的预算？实际运行看看，再做下一课修正。","Why does this statement produce the wrong budget? Run it and then fix the problem in the next lesson."),"""SELECT COUNT(*) AS joined_rows,
       SUM(b.baseline_cny) AS wrongly_summed_budget
FROM budget AS b
LEFT JOIN expenses AS e ON e.task_id = b.task_id;""",("错误示例：A和C各有两笔费用，基线预算被重复两次；5+1+1=7行，错误预算59,000，比48,000多11,000。不要用 SUM(DISTINCT budget) 修补，两个不同任务可能有相同预算。","Deliberately wrong: A and C have two expense rows each, duplicating their task budgets. The join expands to seven rows and overcounts by CNY 11,000. SUM(DISTINCT budget) is not a remedy: distinct tasks may have identical budgets."),[(7,59000)]),
("self-risks",("练习 · 尚未发生的风险","Practice · Risks that are still open"),("把 risks 与 tasks 关联，找出仍为 open 的风险ID、任务与责任人；不要纳入已发生的 issue。","Join risks to tasks, listing only open risk IDs, tasks and owners; exclude issues that already occurred."),"""SELECT r.risk_id, t.task_id, r.owner
FROM risks AS r
JOIN tasks AS t ON t.task_id = r.task_id
WHERE r.status = 'open'
ORDER BY r.risk_id;""",("R01是已发生延期问题；R02、R03仍是风险。连接条件按task_id，而不是按角色名称。","R01 is an issue that has occurred. R02 and R03 are still risks. Join on the task ID, not a role name."),[("R02","D","integration lead"),("R03","E","project lead")])
],
"analysis":[
("subquery",("补充 · 子查询作为比较基准","Extra · A subquery as a benchmark"),("找出超过所有费用行平均金额的支出，并明确平均值的粒度。","Find expenses above the mean amount of all expense rows. State the grain of the mean."),"""SELECT expense_id, task_id, amount_cny
FROM expenses
WHERE amount_cny > (SELECT AVG(amount_cny) FROM expenses)
ORDER BY amount_cny DESC, expense_id;""",("括号内子查询返回一个数：31,000÷5=6,200元。只有供应商预付款超过该值。这是单笔费用行平均，不是每任务的平均成本。","The subquery yields one value: 31,000 ÷ 5 = CNY 6,200. Only the supplier deposit exceeds it. This is the mean per expense row, not mean per task."),[("X03","B",20000)]),
("cte",("09 · 先汇总后连接","09 · Aggregate first, then join"),("通过 CTE 将实际费用压到每任务一行，再和每任务预算关联，得到实际、剩余和完工预测。","Use a CTE to reduce expenses to one row per task before joining budget, and return incurred, remaining and forecast expenditure."),"""WITH spend AS (
  SELECT task_id, SUM(amount_cny) AS incurred_cny
  FROM expenses
  GROUP BY task_id
)
SELECT b.task_id, b.baseline_cny,
       COALESCE(s.incurred_cny, 0) AS incurred_cny,
       b.remaining_base_cny,
       COALESCE(s.incurred_cny, 0) + b.remaining_base_cny
         AS forecast_cny
FROM budget AS b
LEFT JOIN spend AS s ON s.task_id = b.task_id
ORDER BY b.task_id;""",("CTE是只在本条语句内使用的命名结果。先在 spend 中聚合，预算关联变成一任务一行，保留D/E且不重复预算。","A CTE is a named result scoped to this statement. Aggregating spend first makes the join one row per task, retaining D/E without duplicating budgets."),[("A",5000,5000,0,5000),("B",26000,20000,6000,26000),("C",6000,6000,0,6000),("D",9000,0,9000,9000),("E",2000,0,2000,2000)]),
("reconcile",("10 · 得到一行经营报告","10 · Reconcile the project headline"),("比较已发生31,000与剩余17,000，完工预测与上限55,000的空间。","Reconcile incurred and remaining costs, the forecast and headroom under the CNY 55,000 cap."),"""WITH total_spend AS (
  SELECT SUM(amount_cny) AS incurred_cny
  FROM expenses
),
total_budget AS (
  SELECT SUM(baseline_cny) AS baseline_cny,
         SUM(remaining_base_cny) AS remaining_cny
  FROM budget
)
SELECT baseline_cny, incurred_cny, remaining_cny,
       incurred_cny + remaining_cny AS forecast_cny,
       55000 - incurred_cny - remaining_cny AS headroom_cny
FROM total_spend CROSS JOIN total_budget;""",("两个CTE均是一行聚合结果，CROSS JOIN为1×1而非费用明细×预算明细。得到48,000计划、31,000实际、17,000剩余、48,000完工预测、7,000余量，与项目管理课核对。","Both CTEs return one summary row; the CROSS JOIN is 1×1, not expenses × budget detail. The result reconciles to the project-management lesson."),[(48000,31000,17000,48000,7000)]),
("rank",("11 · 窗口排名","11 · Rank without collapsing rows"),("按实际费用总额给任务排名，保留5项任务，成本相同用相同排名，同时用ROW_NUMBER给唯一序号。","Rank all five tasks by incurred cost, sharing rank for ties and assigning a unique row number."),"""WITH spend AS (
  SELECT t.task_id, COALESCE(SUM(e.amount_cny),0) AS incurred_cny
  FROM tasks AS t
  LEFT JOIN expenses AS e ON t.task_id=e.task_id
  GROUP BY t.task_id
)
SELECT task_id, incurred_cny,
       RANK() OVER (ORDER BY incurred_cny DESC) AS cost_rank,
       ROW_NUMBER() OVER (ORDER BY incurred_cny DESC, task_id) AS row_no
FROM spend
ORDER BY row_no;""",("RANK() 在同额时共享名次，ROW_NUMBER() 逐行给唯一序号；窗口不压缩数据行。D和E都是0元，排名均4，但序号4、5。最终外层ORDER BY决定输出顺序。","RANK shares a rank for ties; ROW_NUMBER uses a deterministic unique order. Windows preserve rows. D and E both rank fourth, but their row numbers are 4 and 5. Use an outer ORDER BY for the displayed order."),[("B",20000,1,1),("C",6000,2,2),("A",5000,3,3),("D",0,4,4),("E",0,4,5)]),
("running",("12 · 按工作日累计支出","12 · Running spend by workday"),("先将同日费用合计，再用SUM窗口计算累计；第2天有两笔费用。","Aggregate expenses by day before calculating cumulative expenditure; day 2 has two entries."),"""WITH daily AS (
  SELECT posted_day, SUM(amount_cny) AS daily_cny
  FROM expenses
  GROUP BY posted_day
)
SELECT posted_day, daily_cny,
       SUM(daily_cny) OVER (
         ORDER BY posted_day
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS cumulative_cny
FROM daily
ORDER BY posted_day;""",("结果只列有费用的工作日，日3没有记录，在这份完整台账中是零发生额；若要求连续日历，需要日历表再LEFT JOIN。明确ROWS窗口从首行到当前行。最后累计31,000。","The output includes days with expense entries only; day 3 has no row and is zero incurred in this complete ledger. A continuous calendar requires a calendar table and LEFT JOIN. The explicit ROWS frame accumulates from first row to current row. Final cumulative spend is 31,000."),[(1,3000,3000),(2,22000,25000),(4,4000,29000),(5,2000,31000)]),
("self-brief",("练习 · 给负责人预测交付日","Practice · Report the forecast handover"),("用 MAX 取最晚预测完成日（本题为E），10天为合同截止，计算迟交损失；用CASE写状态，保留基线、预测和迟交。","Use MAX to obtain the latest forecast finish (E in this case), a day-10 contractual deadline, and calculate late losses; use CASE to label the status."),"""WITH checkpoint AS (
  SELECT MAX(baseline_finish_day) AS baseline_day,
         MAX(forecast_finish_day) AS forecast_day
  FROM task_status
)
SELECT baseline_day, forecast_day,
       CASE WHEN forecast_day > 10 THEN forecast_day-10 ELSE 0 END AS late_days,
       CASE WHEN forecast_day > 10 THEN (forecast_day-10)*4000 ELSE 0 END AS late_loss_cny,
       CASE WHEN forecast_day > 10 THEN 'at risk' ELSE 'on track' END AS status
FROM checkpoint;""",("结果9/12/2/8,000；注意只用这份固定的预测快照，不是 SQL 计算了动态关键路径，也不要把三项预测延期相加。结合10题的48,000执行预测得到56,000比较总成本；加急的成本与实际确认见项目管理课。","The result is 9/12/2/8,000. The query uses a fixed forecast snapshot; it does not recalculate a changing critical path, nor sum individual task slips. Combining it with the 48,000 execution forecast yields 56,000 comparison cost; see the project management lesson for the recovery decision."),[(9,12,2,8000,"at risk")])
]}
