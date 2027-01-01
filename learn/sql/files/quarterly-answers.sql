-- Actual public quarterly-report practice. Run against quarterly.sql.
-- Amounts USD thousands; no private data or synthetic transactions.

-- 17 | Audit the grain and coverage (quarter-grain)
WITH q AS (
  SELECT period, revenue_usd_k, cogs_usd_k, gross_profit_usd_k,
         4 * CAST(substr(period, 1, 4) AS INTEGER)
           + CAST(substr(period, 6, 1) AS INTEGER) - 1 AS qkey
  FROM quarterly_reports
)
SELECT COUNT(*) AS rows,
       COUNT(DISTINCT period) AS unique_periods,
       MIN(period) AS first_period, MAX(period) AS last_period,
       MAX(qkey) - MIN(qkey) + 1 AS expected_quarters,
       SUM(CASE WHEN revenue_usd_k IS NULL
                  OR gross_profit_usd_k IS NULL THEN 1 ELSE 0 END)
         AS incomplete_amount_rows
FROM q;

-- 18 | Build a continuous quarter key (quarter-keys)
WITH q AS (
  SELECT period, revenue_usd_k, cogs_usd_k, gross_profit_usd_k,
         4 * CAST(substr(period, 1, 4) AS INTEGER)
           + CAST(substr(period, 6, 1) AS INTEGER) - 1 AS qkey
  FROM quarterly_reports
)
SELECT period, qkey, revenue_usd_k, gross_profit_usd_k
FROM q
WHERE period IN ('2022Q4', '2023Q1', '2023Q4', '2024Q1')
ORDER BY qkey;

-- 19 | Join the right comparison periods (quarter-join)
WITH q AS (
  SELECT period, revenue_usd_k, cogs_usd_k, gross_profit_usd_k,
         4 * CAST(substr(period, 1, 4) AS INTEGER)
           + CAST(substr(period, 6, 1) AS INTEGER) - 1 AS qkey
  FROM quarterly_reports
)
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
ORDER BY c.qkey;

-- 20 | LAG does not know the calendar (quarter-gap)
WITH q AS (
  SELECT period, revenue_usd_k, cogs_usd_k, gross_profit_usd_k,
         4 * CAST(substr(period, 1, 4) AS INTEGER)
           + CAST(substr(period, 6, 1) AS INTEGER) - 1 AS qkey
  FROM quarterly_reports
), filtered AS (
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
ORDER BY qkey;

-- 21 | Rolling four quarters: total profit ÷ total revenue (quarter-roll)
WITH q AS (
  SELECT period, revenue_usd_k, cogs_usd_k, gross_profit_usd_k,
         4 * CAST(substr(period, 1, 4) AS INTEGER)
           + CAST(substr(period, 6, 1) AS INTEGER) - 1 AS qkey
  FROM quarterly_reports
), w AS (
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
)
SELECT period, n AS rows_in_frame,
       CASE WHEN n = 4 AND nr = 4 AND ng = 4 AND span = 3
            THEN rev4 END AS rolling_revenue_k,
       CASE WHEN n = 4 AND nr = 4 AND ng = 4 AND span = 3
            THEN ROUND(100.0 * gp4 / NULLIF(rev4, 0), 2)
       END AS rolling_margin_pct,
       CASE WHEN n = 4 AND nr = 4 AND ng = 4 AND span = 3
            THEN ROUND(avg_pct, 2) END AS unweighted_pct
FROM w
WHERE period IN ('2022Q1', '2022Q2', '2022Q3', '2022Q4',
                 '2023Q1', '2025Q4', '2026Q1', '2026Q2', '2026Q3')
ORDER BY qkey;

-- 22 | Deliver a management-ready table (quarter-brief)
WITH q AS (
  SELECT period, revenue_usd_k, cogs_usd_k, gross_profit_usd_k,
         4 * CAST(substr(period, 1, 4) AS INTEGER)
           + CAST(substr(period, 6, 1) AS INTEGER) - 1 AS qkey
  FROM quarterly_reports
), w AS (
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
)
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
LIMIT 4;
