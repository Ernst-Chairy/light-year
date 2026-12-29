-- Original worked queries and solutions. Run against the fresh rollout.sql database.

-- 01 · Read the table (read)
SELECT task_id, baseline_workdays, deliverable
FROM tasks
ORDER BY task_id;

-- 02 · Find unfinished tasks (filter)
SELECT task_id, status, forecast_finish_day
FROM task_status
WHERE actual_finish_day IS NULL
ORDER BY forecast_finish_day, task_id;

-- 03 · Forecast delay versus overdue (delay)
SELECT task_id, baseline_finish_day,
       forecast_finish_day,
       forecast_finish_day - baseline_finish_day AS slip_days
FROM task_status
WHERE forecast_finish_day > baseline_finish_day
ORDER BY slip_days DESC, task_id;

-- 04 · Two largest incurred expenses (top)
SELECT expense_id, task_id, amount_cny
FROM expenses
ORDER BY amount_cny DESC, expense_id
LIMIT 2;

-- Practice · Tasks actually overdue at day 5 (self-overdue)
SELECT task_id
FROM task_status
WHERE actual_finish_day IS NULL
  AND baseline_finish_day < as_of_day
ORDER BY task_id;

-- 05 · Group expenses by task (sum)
SELECT task_id, COUNT(*) AS expense_rows,
       SUM(amount_cny) AS incurred_cny
FROM expenses
GROUP BY task_id
ORDER BY task_id;

-- 06 · Filter grouped costs (having)
SELECT task_id, SUM(amount_cny) AS incurred_cny
FROM expenses
GROUP BY task_id
HAVING SUM(amount_cny) >= 6000
ORDER BY incurred_cny DESC, task_id;

-- 07 · Keep tasks without expense entries (left)
SELECT t.task_id,
       COUNT(e.expense_id) AS expense_rows,
       COALESCE(SUM(e.amount_cny), 0) AS incurred_cny
FROM tasks AS t
LEFT JOIN expenses AS e ON e.task_id = t.task_id
GROUP BY t.task_id
ORDER BY t.task_id;

-- 08 · Recognise join fan-out (fanout)
SELECT COUNT(*) AS joined_rows,
       SUM(b.baseline_cny) AS wrongly_summed_budget
FROM budget AS b
LEFT JOIN expenses AS e ON e.task_id = b.task_id;

-- Practice · Risks that are still open (self-risks)
SELECT r.risk_id, t.task_id, r.owner
FROM risks AS r
JOIN tasks AS t ON t.task_id = r.task_id
WHERE r.status = 'open'
ORDER BY r.risk_id;

-- Extra · A subquery as a benchmark (subquery)
SELECT expense_id, task_id, amount_cny
FROM expenses
WHERE amount_cny > (SELECT AVG(amount_cny) FROM expenses)
ORDER BY amount_cny DESC, expense_id;

-- 09 · Aggregate first, then join (cte)
WITH spend AS (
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
ORDER BY b.task_id;

-- 10 · Reconcile the project headline (reconcile)
WITH total_spend AS (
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
FROM total_spend CROSS JOIN total_budget;

-- 11 · Rank without collapsing rows (rank)
WITH spend AS (
  SELECT t.task_id, COALESCE(SUM(e.amount_cny),0) AS incurred_cny
  FROM tasks AS t
  LEFT JOIN expenses AS e ON t.task_id=e.task_id
  GROUP BY t.task_id
)
SELECT task_id, incurred_cny,
       RANK() OVER (ORDER BY incurred_cny DESC) AS cost_rank,
       ROW_NUMBER() OVER (ORDER BY incurred_cny DESC, task_id) AS row_no
FROM spend
ORDER BY row_no;

-- 12 · Running spend by workday (running)
WITH daily AS (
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
ORDER BY posted_day;

-- Practice · Report the forecast handover (self-brief)
WITH checkpoint AS (
  SELECT MAX(baseline_finish_day) AS baseline_day,
         MAX(forecast_finish_day) AS forecast_day
  FROM task_status
)
SELECT baseline_day, forecast_day,
       CASE WHEN forecast_day > 10 THEN forecast_day-10 ELSE 0 END AS late_days,
       CASE WHEN forecast_day > 10 THEN (forecast_day-10)*4000 ELSE 0 END AS late_loss_cny,
       CASE WHEN forecast_day > 10 THEN 'at risk' ELSE 'on track' END AS status
FROM checkpoint;
