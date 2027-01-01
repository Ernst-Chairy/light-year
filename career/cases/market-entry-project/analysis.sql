-- SQLite: import market-data.csv into table wdi with headers:
-- sqlite3 market.db
-- .mode csv
-- .import market-data.csv wdi
-- Blank values are NULL-equivalent, never zero.
-- Query 1: key uniqueness and missing cells.
SELECT COUNT(*) AS rows, COUNT(DISTINCT iso3 || '|' || year || '|' || indicator) AS unique_keys,
 SUM(CASE WHEN value='' OR value IS NULL THEN 1 ELSE 0 END) AS missing
FROM wdi;
-- Query 2: real manufacturing scale and recent CAGR; 2021→2025 spans four years.
WITH m AS (
 SELECT iso3, CAST(year AS INTEGER) AS y, CAST(NULLIF(value,'') AS REAL) AS v
 FROM wdi WHERE indicator='NV.IND.MANF.KD'
), p AS (
 SELECT iso3, MAX(CASE WHEN y=2021 THEN v END) AS v21, MAX(CASE WHEN y=2025 THEN v END) AS v25
 FROM m GROUP BY iso3
)
SELECT iso3, v25/1000000000 AS manufacturing_2025_billion,
 (sqrt(sqrt(v25/v21))-1)*100 AS cagr_pct FROM p
ORDER BY cagr_pct DESC;
-- Query 3: GDP growth population sample SD, FDI intensity, trade exposure.
WITH x AS (
 SELECT iso3, indicator, CAST(NULLIF(value,'') AS REAL) AS v
 FROM wdi WHERE CAST(year AS INTEGER) BETWEEN 2021 AND 2025
 AND indicator IN ('NY.GDP.MKTP.KD.ZG','NE.TRD.GNFS.ZS','BX.KLT.DINV.WD.GD.ZS')
)
SELECT iso3, indicator, COUNT(v) n, AVG(v) AS mean,
 sqrt((SUM(v*v)-SUM(v)*SUM(v)/COUNT(v))/(COUNT(v)-1)) AS sample_sd
FROM x GROUP BY iso3,indicator HAVING n=5 ORDER BY indicator,mean DESC;
-- Query 4: 2024 TEU (2025 missing for all five markets).
SELECT iso3, CAST(value AS REAL)/1000000 AS million_teu FROM wdi
WHERE indicator='IS.SHP.GOOD.TU' AND year='2024' AND NULLIF(value,'') IS NOT NULL
ORDER BY million_teu DESC;
