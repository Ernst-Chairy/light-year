-- SQLite. Import channel-ledger.csv first as channel_ledger,
-- retaining the header names. Load only the fictional case data.
-- 将案例 CSV 导入表 channel_ledger；保留表头，不导入个人资料。

-- Grain check: result should be empty. Check before aggregation.
SELECT month, channel, COUNT(*) AS rows_per_key
FROM channel_ledger GROUP BY month, channel HAVING COUNT(*) <> 1;

-- Never replace missing costs with zero to make a total balance.
SELECT COUNT(*) AS incomplete_rows FROM channel_ledger
WHERE NULLIF(units,'') IS NULL OR NULLIF(unit_price_cny,'') IS NULL
   OR NULLIF(unit_procurement_cny,'') IS NULL OR NULLIF(total_freight_cny,'') IS NULL;

-- Run on fully validated data. Do not sum the percentages.
WITH lines AS (
 SELECT month, units * unit_price_cny AS revenue,
        units * (unit_price_cny-unit_procurement_cny)-total_freight_cny AS contribution
 FROM channel_ledger
)
SELECT month, SUM(revenue) AS revenue_cny, SUM(contribution) AS contribution_cny,
 ROUND(100.0*SUM(contribution)/NULLIF(SUM(revenue),0),2) AS contribution_pct
FROM lines GROUP BY month ORDER BY month;
-- Expected: M1 18000 5500 30.56; M2 21000 5100 24.29.
