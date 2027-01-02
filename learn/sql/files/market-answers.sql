-- Public WDI practice; run on market.sql (not the other databases).

-- 23 · Audit the grain (market-grain)
SELECT COUNT(*) AS keys, COUNT(value) AS observed,
       COUNT(*)-COUNT(value) AS missing
FROM observations;

-- 24 · Identify missing evidence (market-missing)
SELECT iso3, year, indicator
FROM observations
WHERE value IS NULL
ORDER BY iso3, year, indicator;

-- 25 · Find the latest common year (market-common)
WITH common_year AS (
  SELECT MAX(year) AS year FROM (
    SELECT year FROM observations
    WHERE indicator='IS.SHP.GOOD.TU'
    GROUP BY year HAVING COUNT(value)=(SELECT COUNT(*) FROM countries)
  )
)
SELECT o.iso3, o.year, CAST(o.value AS INTEGER) AS teu
FROM observations o JOIN common_year y ON o.year=y.year
WHERE o.indicator='IS.SHP.GOOD.TU'
ORDER BY teu DESC, o.iso3;

-- 26 · Align growth to calendar years (market-growth)
SELECT a.iso3, ROUND(100*(a.value/b.value-1),2) AS yoy_pct
FROM observations a
JOIN observations b ON a.iso3=b.iso3
  AND a.indicator=b.indicator AND a.year=b.year+1
WHERE a.indicator='NV.IND.MANF.KD' AND a.year=2025
  AND a.value IS NOT NULL AND b.value>0
ORDER BY yoy_pct DESC,a.iso3;

-- 27 · A negative value is not missing (market-negative)
SELECT o.iso3, o.year, ROUND(o.value,2) AS net_fdi_pct_gdp
FROM observations o JOIN indicators i ON o.indicator=i.indicator
WHERE o.indicator='BX.KLT.DINV.WD.GD.ZS'
  AND o.value<0
ORDER BY o.iso3, o.year;
