-- Run from this case directory with SQLite CLI: sqlite3 :memory: < queries.sql
-- The CSV is order-level distinct counts aggregated by country-month, not transaction-level.
CREATE TABLE country_month(month TEXT, country TEXT, segment TEXT, sales_pence INTEGER,
cancels_pence INTEGER, positive_invoices INTEGER, cancel_invoices INTEGER,
line_count INTEGER, net_pence INTEGER);
.mode csv
.import --skip 1 country-month.csv country_month
.headers on
.mode column
-- 1. Reconciliation (expect zero mismatches).
SELECT COUNT(*) AS mismatches FROM country_month
WHERE sales_pence - cancels_pence <> net_pence;
-- 2. Full-month market contribution and cancellation amount relative to sales.
SELECT segment, ROUND(SUM(sales_pence)/100.0,2) AS sales_gbp,
ROUND(SUM(cancels_pence)/100.0,2) AS cancellation_gbp,
ROUND(SUM(net_pence)/100.0,2) AS net_gbp,
SUM(positive_invoices) AS positive_invoices,
ROUND(100.0*SUM(cancels_pence)/NULLIF(SUM(sales_pence),0),2) AS cancellation_share_pct,
ROUND(SUM(sales_pence)/100.0/NULLIF(SUM(positive_invoices),0),2) AS sale_per_positive_invoice_gbp
FROM country_month WHERE month < '2011-12' GROUP BY segment ORDER BY net_gbp DESC;
-- 3. Top overseas countries; no inference of shipping destination.
SELECT country, ROUND(SUM(net_pence)/100.0,2) AS net_gbp,
SUM(positive_invoices) AS positive_invoices,
ROUND(100.0*SUM(cancels_pence)/NULLIF(SUM(sales_pence),0),2) AS cancellation_share_pct
FROM country_month WHERE month < '2011-12' AND segment='Overseas'
GROUP BY country ORDER BY net_gbp DESC LIMIT 10;
-- 4. Monthly dynamics; December 2011 is only nine days and excluded.
SELECT month, ROUND(SUM(net_pence)/100.0,2) AS net_gbp,
ROUND(SUM(CASE WHEN segment='Overseas' THEN net_pence ELSE 0 END)/100.0,2) AS overseas_net_gbp,
SUM(positive_invoices) AS positive_invoices
FROM country_month WHERE month < '2011-12' GROUP BY month ORDER BY month;
