"""Native public real-data lesson and reproducible offline packet."""
from pathlib import Path
import io,zipfile,json,tempfile,importlib.util,hashlib
from build_python_course import b,p,a,section,code,facts,table,exercise,title
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'career/cases/market-entry-project/market-data.csv'
SRC=ROOT/'python-src'
def package():
    raw=SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='fd455211542c29850a8498a0f00595933cbb11b1e2f403fa71cb9185db89c810'
    spec=importlib.util.spec_from_file_location('market_solution',SRC/'market-solution.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    data=m.load(SOURCE);cov,wide,growth,latest=m.analyse(data);assert m.reconcile(data,cov,growth,latest)
    ref=m.reference(data,cov,wide,growth,latest)
    files={'market-data.csv':raw,'README.md':(SRC/'market-README.md').read_bytes(),'starter.py':(SRC/'market-starter.py').read_bytes(),'solution.py':(SRC/'market-solution.py').read_bytes(),'requirements.txt':(SRC/'requirements.txt').read_bytes(),'expected.json':(json.dumps(ref,indent=2)+'\n').encode()}
    o=io.BytesIO()
    with zipfile.ZipFile(o,'w',compression=zipfile.ZIP_STORED) as z:
        for name,content in sorted(files.items()):
            info=zipfile.ZipInfo(name,(2027,1,2,0,0,0));z.writestr(info,content)
    return o.getvalue(),data,cov,growth,latest,ref
def lesson():
    archive,data,cov,growth,latest,ref=package()
    body=title('04 / REAL DATA','真实市场证据：五国数据对账','Real market evidence: five-country data audit',('从公开宏观数据到一份可以复现、解释、接受追问的商业分析。不把缺失当零，不把不同年份混成结论。','Turn public macroeconomic data into business evidence you can reproduce, explain and defend. Missing is not zero; unlike years are not interchangeable.'))
    body+=section('源数据与边界','Data and scope',p('源为远航公开市场进入研究快照，World Bank WDI 五个国家、2010–2025 年九项指标；完整数据保留每行原始来源、更新和提取日期。此课训练可复现方法，不做投资或市场进入建议。','The source is the published Career market-entry research snapshot: World Bank WDI, five countries, nine indicators, 2010–2025. All original source links and update/retrieval dates are retained. This lesson teaches reproducibility, not market-entry or investment recommendations.')+'<div class="download-pair">'+a('/learn/python/files/python-market-evidence.zip','下载真实市场练习包（ZIP）','Download the real market practice pack (ZIP)',' class="primary" download')+a('https://career.light-year.space/cases/market-entry-project/market-data.csv','公开原始 CSV','Public original CSV',' class="secondary"')+'</div>'+facts([(720,'原始观测键','Observation keys'),(713,'有值','Observed values'),(7,'实际缺失','Unavailable values')])+p('解压后沿用总览的虚拟环境安装步骤，在包目录运行 starter.py。完成四个练习再运行 solution.py；网页不是在线 Python 执行环境。','Extract the ZIP and follow the overview’s virtual-environment steps. Run starter.py in the folder, complete the four exercises, then run solution.py. The webpage does not execute your Python.')+code(r'.\.venv\Scripts\python.exe starter.py'+'\n'+r'.\.venv\Scripts\python.exe solution.py'))
    body+=exercise('market-coverage','练习 8：建立数据质量账本','Exercise 8: build a data quality ledger',('验证国家、年份、指标联合主键，按指标统计预期行数、有值数和缺失数。检查负数是不是可能的真实观察。','Validate the country-year-indicator composite key. Count expected, observed and missing rows by indicator; check whether negative observations can be genuine.'),('先保留空值，再用 size 与 count 区别总数和非空数。重复、混单位或不完整键应拒绝，不能默默丢弃。','Preserve missing values. Use size for all rows and count for nonmissing values. Reject duplicate or incompatible keys and units rather than silently dropping them.'),'''import pandas as pd
raw = pd.read_csv("market-data.csv")
keys = ["iso3", "year", "indicator"]
assert not raw.duplicated(keys).any()
coverage = raw.groupby("indicator").value.agg(
    expected="size", observed="count")
coverage["missing"] = coverage.expected - coverage.observed
print(coverage)
print(raw[(raw.indicator == "BX.KLT.DINV.WD.GD.ZS")
          & (raw.value < 0)][["iso3", "year", "value"]])''',table(cov)+p('泰国2020年的FDI净流入占GDP为负（−0.85831%约数），并非应填0的错误。','Thailand’s net FDI inflow in 2020 was negative (about −0.85831% of GDP); it is not an error to replace with zero.'),('九指标各80键；港口量缺5，制造品进口占比缺2，合计7。参考答案检查每个具体键和单位。','Nine indicators have 80 keys each. Port traffic has five gaps and manufacturing-import share two; seven in total. The solution validates all exact keys and units.'))
    body+=exercise('market-pivot','练习 9：转换粒度并精确同比','Exercise 9: pivot and compute exact-year growth',('将长表转成国家—年份宽表。计算制造业增加值的真实同比，2010年的基期不可得应显示空。','Pivot to a country-year table. Calculate manufacturing value-added YoY; no 2009 baseline exists for 2010.'),('使用同国上年键明确连接，不能依赖排序后一行就是去年。制造业增加值为2015年不变价美元，采用相同口径的正基数计算。','Join on the previous-calendar-year key, not just the prior row. Manufacturing value added is in constant 2015 USD; use positive same-basis denominators.'),'''wide = raw.pivot(index=["iso3", "year"],
                 columns="indicator", values="value").reset_index()
m = wide[["iso3", "year", "NV.IND.MANF.KD"]].rename(
    columns={"NV.IND.MANF.KD": "current"})
prior = m.rename(columns={"current": "prior"})
prior = prior.assign(year=prior.year + 1)
g = m.merge(prior, on=["iso3", "year"], how="left",
            validate="one_to_one")
g["growth_pct"] = (g.current / g.prior.where(g.prior > 0) - 1) * 100
print(g[g.year == 2025])''',facts([(80,'国家—年份','Country-years'),(75,'可算同比','Valid YoY'),(5,'缺上年','Prior year unavailable')])+table(latest[['iso3','manufacturing_usd_2015','growth_pct']].assign(manufacturing_usd_2015=lambda x:(x.manufacturing_usd_2015/1e9).round(3),growth_pct=lambda x:x.growth_pct.round(3)).rename(columns={'manufacturing_usd_2015':'constant 2015 USD bn','growth_pct':'YoY %'})),('2025年越南制造业同比9.967%约数，印尼5.297%；这两者并不代表市场进入的收益率。','Viet Nam’s 2025 manufacturing growth is about 9.967%, Indonesia’s 5.297%. Neither is a market-entry return.'))
    body+=exercise('market-ports','练习 10：识别不同观察期','Exercise 10: distinguish observation periods',('2025年港口数据是否能够对比？找出五国共同有值的最近一年，然后明确标注日期。','Can you compare 2025 port traffic? Find the most recent year observed for all five markets and keep the dates explicit.'),('不能用2024年值填补2025年，更不能以零表示无记录。按年份检查全部五个国家有真实值。','Do not backfill 2025 with 2024 or treat missing as zero. Check all five countries for observed port traffic in each year.'),'''port = wide[["iso3", "year", "IS.SHP.GOOD.TU"]]
observed = port.dropna(subset=["IS.SHP.GOOD.TU"])
common = observed.groupby("year").iso3.nunique()
last = common[common == 5].index.max()
print(last)
print(observed[observed.year == last])''',table(latest[['iso3','port_2025_teu','common_port_year','common_port_teu']]),('2025五国全部缺报；2024是共同最后观测。马来西亚30,659,850 TEU，越南24,423,183 TEU。两者不应用于2025排名。','All five lack 2025 observations; 2024 is the last common year. Malaysia recorded 30,659,850 TEU and Viet Nam 24,423,183 TEU; these are not 2025 rankings.'))
    body+=exercise('market-reconcile','练习 11：独立 SQL 对账与导出','Exercise 11: reconcile independently and export',('用SQLite重新读取相同原数据，检查非空数与制造业同比，导出含单位的表和图。','Recompute counts and manufacturing YoY in SQLite, then export labelled evidence and a plot.'),('SQL COUNT(value)忽略NULL；左连接上年键后，检查每行数值与pandas相符。单独的算法/代码路径比打印同一结果两遍有意义。','SQL COUNT(value) excludes NULL. Left-join the exact prior year and compare every value with pandas. A distinct computational path is more useful than printing the same result twice.'),'''import sqlite3
with sqlite3.connect(":memory:") as db:
    raw.to_sql("wdi", db, index=False)
    print(pd.read_sql_query("""
       SELECT indicator, count(*) AS expected,
              count(value) AS observed
       FROM wdi GROUP BY indicator ORDER BY indicator
    """, db))
# Run the reference only after writing your own solution:
# python solution.py --out output-2''',facts([(9,'覆盖指标对账','Coverage groups checked'),(80,'制造业键对账','Manufacturing keys checked'),(5,'港口值对账','Port values checked')]),('完整脚本还独立核对每国每年的制造业现值、基期、同比以及共同港口日期；对账成功后导出3个CSV、JSON和PNG，不覆盖已有目录。','The solution also independently verifies every manufacturing current value, exact prior and growth plus the port observations. It exports three CSVs, JSON and PNG after reconciliation, without overwriting an existing output directory.'))
    body+=section('验收：一页证据简报','Acceptance: a one-page evidence brief',p('提交你独立完成的脚本、三张证据表、一个有清晰单位的制造业图及三句话分析：谁的规模大、谁的同年增长较快、为什么港口量不能混年份。明确这些不是企业实际成本或投资收益，也不要将参考结果冒充自己的工作。','Submit your own script, three evidence tables, a labelled manufacturing chart and a three-sentence analysis: scale, like-for-like growth, and why port data cannot mix years. These are not firm costs or investment returns; do not present this reference as work you did yourself.')+a('https://career.light-year.space/cases/market-entry-project/','返回真实市场进入项目 →','View the real market-entry project →',' class="step-link"')+a('/learn/python/','← 返回 Python 总览','← Python overview',' class="secondary"'))
    return archive,body
