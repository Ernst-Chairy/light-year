"""Five original SQL exercises on the existing, public World Bank WDI snapshot."""
import csv,hashlib
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path
SOURCE=Path(__file__).resolve().parents[1]/'career/cases/market-entry-project/market-data.csv'
SOURCE_SHA=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
with SOURCE.open(encoding='utf-8',newline='') as f: RAW=list(csv.DictReader(f))
COUNTRIES={r['iso3']:r['country'] for r in RAW}
INDICATORS={r['indicator']:(r['indicator_name'],r['unit']) for r in RAW}
DATA={(r['iso3'],int(r['year']),r['indicator']):None if not r['value'] else Decimal(r['value']) for r in RAW}
assert len(RAW)==len(DATA)==720 and len(COUNTRIES)==5 and len(INDICATORS)==9
assert set(DATA)=={(c,y,i) for c in COUNTRIES for y in range(2010,2026) for i in INDICATORS}
assert sum(v is not None for v in DATA.values())==713
def q(x):return "'"+x.replace("'","''")+"'"
def d(x):return float(x.quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
SCHEMA="""-- World Bank World Development Indicators; public source snapshot 2027-01-01.
-- One expected country-year-indicator key, unavailable values remain NULL.
PRAGMA foreign_keys=ON;
BEGIN;
CREATE TABLE countries(iso3 TEXT PRIMARY KEY, country TEXT NOT NULL);
CREATE TABLE indicators(indicator TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT NOT NULL);
CREATE TABLE observations(
 iso3 TEXT REFERENCES countries(iso3), year INTEGER NOT NULL,
 indicator TEXT REFERENCES indicators(indicator), value REAL,
 source_url TEXT NOT NULL, retrieved_utc_date TEXT NOT NULL, wdi_lastupdated TEXT NOT NULL,
 PRIMARY KEY(iso3,year,indicator)
);
"""
for c,n in sorted(COUNTRIES.items()):SCHEMA+=f"INSERT INTO countries VALUES ({q(c)},{q(n)});\n"
for i,(n,u) in sorted(INDICATORS.items()):SCHEMA+=f"INSERT INTO indicators VALUES ({q(i)},{q(n)},{q(u)});\n"
for r in RAW:
    assert r['source_url'].startswith('https://api.worldbank.org/v2/') and r['retrieved_utc_date']=='2027-01-01'
    v='NULL' if not r['value'] else str(Decimal(r['value']))
    SCHEMA+='INSERT INTO observations VALUES ('+','.join([q(r['iso3']),r['year'],q(r['indicator']),v,q(r['source_url']),q(r['retrieved_utc_date']),q(r['wdi_lastupdated'])])+');\n'
SCHEMA+='COMMIT;\n'
ports='IS.SHP.GOOD.TU'; imports='TM.VAL.MANF.ZS.UN'; mfg='NV.IND.MANF.KD'; fdi='BX.KLT.DINV.WD.GD.ZS'
missing=sorted((c,y,i) for (c,y,i),v in DATA.items() if v is None)
common=max(y for y in range(2010,2026) if all(DATA[c,y,ports] is not None for c in COUNTRIES))
port_rows=sorted([(c,common,int(DATA[c,common,ports])) for c in COUNTRIES],key=lambda r:(-r[2],r[0]))
growth=sorted([(c,d((DATA[c,2025,mfg]/DATA[c,2024,mfg]-1)*100)) for c in COUNTRIES],key=lambda r:(-r[1],r[0]))
neg=sorted([(c,y,d(v)) for (c,y,i),v in DATA.items() if i==fdi and v is not None and v<0])
LESSON=[
('market-grain',('23 · 审计数据粒度','23 · Audit the grain'),('先确认键数、观测数与缺失数；COUNT(*)和COUNT(value)为何不同？','Check keys, available observations and missing values. Why do the counts differ?'),
"""SELECT COUNT(*) AS keys, COUNT(value) AS observed,
       COUNT(*)-COUNT(value) AS missing
FROM observations;""",('缺失行的键仍存在；不能把713当成720，更不能把NULL当成0。','Missing rows still have keys. Do not confuse 713 observations with 720 keys or NULL with zero.'),[(720,713,7)]),
('market-missing',('24 · 找出不能比较的证据','24 · Identify missing evidence'),('列出真实缺值的国家、年份与指标；不要用邻年补齐。','List the actual missing country-year-indicator keys; do not fill them from adjacent years.'),
"""SELECT iso3, year, indicator
FROM observations
WHERE value IS NULL
ORDER BY iso3, year, indicator;""",('2025年五国港口吞吐量均缺失，越南2024与2025制造品进口占比亦缺失。保留限制。','All five countries lack 2025 port traffic; Vietnam also lacks the 2024 and 2025 manufacturing-import share. Keep these limitations.'),missing),
('market-common',('25 · 找到最新共同年份','25 · Find the latest common year'),('用港口吞吐量比较五国。先找都有真实值的最近一年，再排序。','Compare five countries by port traffic. Find the latest complete common year before ranking.'),
"""WITH common_year AS (
  SELECT MAX(year) AS year FROM (
    SELECT year FROM observations
    WHERE indicator='IS.SHP.GOOD.TU'
    GROUP BY year HAVING COUNT(value)=(SELECT COUNT(*) FROM countries)
  )
)
SELECT o.iso3, o.year, CAST(o.value AS INTEGER) AS teu
FROM observations o JOIN common_year y ON o.year=y.year
WHERE o.indicator='IS.SHP.GOOD.TU'
ORDER BY teu DESC, o.iso3;""",('用2024年而非混用不同年份。TEU反映集装箱港口货量，不是物流市场收入或项目需求。','Use 2024 instead of mixing years. TEU measures container port traffic, not logistics revenue or project demand.'),port_rows),
('market-growth',('26 · 严格对齐同比','26 · Align growth to calendar years'),('求2025制造业实际增加值同比。用实际年份键连接，而不是把上一行当上一年。','Calculate 2025 real manufacturing value-added growth. Join exact calendar years, not previous rows.'),
"""SELECT a.iso3, ROUND(100*(a.value/b.value-1),2) AS yoy_pct
FROM observations a
JOIN observations b ON a.iso3=b.iso3
  AND a.indicator=b.indicator AND a.year=b.year+1
WHERE a.indicator='NV.IND.MANF.KD' AND a.year=2025
  AND a.value IS NOT NULL AND b.value>0
ORDER BY yoy_pct DESC,a.iso3;""",('不变价2015美元同指标同比，不能把名义GDP变化替代产业实际增长。若前期缺失或分母非正则不计算。','Compare the same constant-2015-dollar measure. Nominal GDP change is not real industrial growth. Omit unavailable or nonpositive bases.'),growth),
('market-negative',('27 · 负值并不是缺值','27 · A negative value is not missing'),('2010–2025年哪些国家年度的净FDI流入占GDP比例为负？保留负数及真实分母含义。','Which country-years report negative net FDI inflows as a share of GDP in 2010–2025? Preserve signs and denominators.'),
"""SELECT o.iso3, o.year, ROUND(o.value,2) AS net_fdi_pct_gdp
FROM observations o JOIN indicators i ON o.indicator=i.indicator
WHERE o.indicator='BX.KLT.DINV.WD.GD.ZS'
  AND o.value<0
ORDER BY o.iso3, o.year;""",('净流入可以为负，并不等于没有投资、负的市场规模或实际项目损失。','Net inflows can be negative; this does not establish absence of investment, negative market size or project losses.'),neg)]
