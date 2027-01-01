-- SQLite 3 CLI: sqlite3 :memory: < queries.sql
-- Source values in USD thousands. Use NULLIF to avoid denominator errors.
CREATE TABLE company(period TEXT,gmv INTEGER,ebitda INTEGER,service INTEGER,fulfillment INTEGER,revenue INTEGER,cogs INTEGER,gross_profit INTEGER,rd INTEGER,sales_marketing INTEGER,ga INTEGER,operating_profit INTEGER,net_profit INTEGER,us INTEGER,uk INTEGER,eu INTEGER,other_incl_israel INTEGER,source_url TEXT,release_period TEXT,comparative TEXT);
CREATE TABLE demand(dataset TEXT,year INTEGER,geo TEXT,group_code TEXT,indicator TEXT,unit TEXT,value REAL,status TEXT);
.mode csv
.import --skip 1 company-quarter.csv company
.import --skip 1 europe-demand.csv demand
UPDATE demand SET value=NULL WHERE typeof(value)='text' AND trim(value)='';
.headers on
.mode column
-- 1. Financial control: display only accounting discrepancies greater than $1k due to rounding.
SELECT period FROM company WHERE abs(revenue-service-fulfillment)>1 OR abs(revenue-cogs-gross_profit)>1 OR abs(gross_profit-rd-sales_marketing-ga-operating_profit)>1 OR revenue<>us+uk+eu+other_incl_israel;
-- 2. Comparable quarterly growth, profit and monetization.
WITH p AS (SELECT *,lag(revenue,4) OVER (ORDER BY period) prior_revenue,lag(gmv,4) OVER (ORDER BY period) prior_gmv FROM company)
SELECT period,revenue,round(100.0*(revenue/CAST(NULLIF(prior_revenue,0) AS REAL)-1),2) revenue_yoy_pct,round(100.0*(gmv/CAST(NULLIF(prior_gmv,0) AS REAL)-1),2) gmv_yoy_pct,round(100.0*gross_profit/revenue,2) gross_margin_pct,round(100.0*operating_profit/revenue,2) op_margin_pct,round(100.0*revenue/gmv,2) revenue_gmv_pct FROM p;
-- 3. 9M revenue bridge symmetric decomposition (scale and rate).
WITH p AS (SELECT substr(period,1,4) y,sum(gmv) g,sum(revenue) r FROM company WHERE substr(period,1,4) IN ('2025','2026') AND substr(period,5)!='Q4' GROUP BY y),
a AS (SELECT g g0,r r0,1.0*r/g k0 FROM p WHERE y='2025'),b AS (SELECT g g1,r r1,1.0*r/g k1 FROM p WHERE y='2026')
SELECT (g1-g0)*(k0+k1)/2 volume_effect,(k1-k0)*(g0+g1)/2 ratio_effect,r1-r0 total_change FROM a,b;
-- 4. Independent survey coverage, not customers or transactions.
SELECT dataset,year,count(*) cells,count(value) observed FROM demand GROUP BY dataset,year ORDER BY dataset,year;
-- 5. Matched 2022/2026 purchase adoption within the same country and population cohort.
WITH a AS (SELECT geo,value v FROM demand WHERE dataset='isoc_ec_ib20' AND indicator='I_BLT12' AND group_code='IND_TOTAL' AND unit='PC_IND' AND year=2022),
b AS (SELECT geo,value v FROM demand WHERE dataset='isoc_ec_ib20' AND indicator='I_BLT12' AND group_code='IND_TOTAL' AND unit='PC_IND' AND year=2026)
SELECT b.geo,a.v AS pct_2022,b.v AS pct_2026,round(b.v-a.v,2) change_pp FROM a JOIN b USING(geo) WHERE a.v IS NOT NULL AND b.v IS NOT NULL ORDER BY pct_2026 DESC;
-- 6. Historical cross-border purchase exposure by country and recent product preference must stay separate.
SELECT geo,value AS foreign_seller_pct_2023,status FROM demand WHERE dataset='isoc_ec_ibos' AND indicator='I_BPG_FOR' AND group_code='IND_TOTAL' AND year=2023 AND unit='PC_IND' ORDER BY value DESC;
