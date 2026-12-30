"""Source snapshot, local coverage, duplicate and dimension guards, exact ZIP execution."""
from pathlib import Path
import tempfile,zipfile,subprocess,sys,json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/'market-entry-src'
sys.path.insert(0,str(SRC))
from analysis import normalize,local_trade
from financial_model import read_inputs,calculate,summary
meta,long,wide=normalize(SRC/'wdi_snapshot.json')
assert meta['lastupdated']=='2026-12-16' and len(long)==64 and len(wide)==16
assert long.value.notna().sum()==64
latest=wide[wide.year==2025].set_index('iso3')
# Independent known raw snapshot values; no derived rounding before ratio.
assert latest.loc['IDN','manufacturing_usd']==275613348597.625
assert latest.loc['VNM','gdp_growth_pct']==8.01882998978245
assert round(latest.loc['THA','manufacturing_share_pct'],2)==23.75
assert round(latest.loc['MYS','gdp_per_capita_usd'])==13139
assert latest.manufacturing_usd.idxmax()=='IDN' and latest.gdp_growth_pct.idxmax()=='VNM'
trade=local_trade(SRC/'trade_template.csv')
assert len(trade)==12 and trade.value_usd.isna().all()
with tempfile.TemporaryDirectory() as t:
 root=Path(t)
 with zipfile.ZipFile(ROOT/'learn/market-entry/files/market-entry-practice.zip') as z:
  assert z.testzip() is None
  assert set(z.namelist())=={'wdi_snapshot.json','wdi_long.csv','trade_template.csv','analysis.py','requirements.txt','README.md','financial_model.py','financial_inputs.csv','financial_reference.csv'}
  z.extractall(root)
 assert (root/'wdi_snapshot.json').read_bytes()==(SRC/'wdi_snapshot.json').read_bytes()
 original=(root/'trade_template.csv').read_text()
 for bad in [original+original.splitlines()[1]+'\n', original.replace(',IMPORT,WORLD,',',EXPORT,WORLD,',1),
             '\n'.join(original.splitlines()[:-1])+'\n',
             original.replace(',WORLD,,,',',WORLD,12,,',1),
             original.replace(',WORLD,,,',',WORLD,-1,https://example.org,2026-12-30',1)]:
  (root/'trade_template.csv').write_text(bad)
  try:local_trade(root/'trade_template.csv')
  except ValueError:pass
  else:raise AssertionError('Invalid trade records accepted')
 (root/'trade_template.csv').write_text(original)
 s=subprocess.run([sys.executable,'analysis.py'],cwd=root,capture_output=True,text=True,check=True)
 assert 'SQLite/pandas: PASS' in s.stdout
 assert len(pd.read_csv(root/'market-output/macro_long.csv'))==64
 assert len(pd.read_csv(root/'market-output/macro_wide.csv'))==16
 coverage=pd.read_csv(root/'market-output/trade_coverage.csv')
 assert coverage.observed.tolist()==[0,0,0,0] and coverage.expected.tolist()==[3,3,3,3]
 assert json.loads((root/'market-output/source_log.json').read_text())['wdi_lastupdated']=='2026-12-16'
 cases=read_inputs(root/'financial_inputs.csv')
 assert len(cases)==4 and sum(len(x) for x in cases.values())==24
 expected={'base':(234000,34000,39000,-20000,54000),'upside':(301500,70300,38300,-1700,72000),'downside':(154700,-11500,82900,-82900,71400),'lag-only':(234000,34000,78500,-74000,108000)}
 for k,case in cases.items():
  result=calculate(case);m=summary(result)
  assert tuple(m[x] for x in ('revenue','operating_profit','funding_gap','ending_cash','receivables'))==expected[k]
  assert all(sum(x['operating_profit'] for x in result[:i+1])-r['receivables']==r['cumulative_cash'] for i,r in enumerate(result))
  assert sum(r['receipts'] for r in result)+m['receivables']==m['revenue']
 assert [r['cumulative_cash'] for r in calculate(cases['base'])]==[-30500,-36500,-39000,-38000,-33500,-20000]
 assert [r['receipts'] for r in calculate(cases['lag-only'])]==[0,0,18000,27000,36000,45000]
 assert summary(calculate([{**v,'price_usd':850} for v in cases['base']]))['funding_gap']==42500
 assert summary(calculate([{**v,'collection_lag_months':0} for v in cases['base']]))['funding_gap']==12500
 s=subprocess.run([sys.executable,'financial_model.py'],cwd=root,capture_output=True,text=True,check=True)
 assert (root/'financial_output.csv').read_bytes()==(root/'financial_reference.csv').read_bytes()
 assert subprocess.run([sys.executable,'financial_model.py'],cwd=root,capture_output=True).returncode!=0
 for bad in [(root/'financial_inputs.csv').read_text().replace('base,2,','base,1,',1),(root/'financial_inputs.csv').read_text().replace('base,1,20,900,550,','base,1,20,500,550,',1)]:
  (root/'bad-financial.csv').write_text(bad)
  try:read_inputs(root/'bad-financial.csv')
  except ValueError:pass
  else:raise AssertionError('Invalid model inputs accepted')
 s=subprocess.run([sys.executable,'analysis.py'],cwd=root,capture_output=True,text=True)
 assert s.returncode!=0 and 'exists' in s.stderr
from working_capital import SCENARIOS as WC, calculate as wc_calc, summary as wc_sum
wc_base=read_inputs(SRC/'financial_inputs.csv')['base']
wc_results={k:wc_calc(wc_base,k) for k in WC}
assert [wc_sum(rows)["gap"] for rows in wc_results.values()]==[39000,71000,39000,20000]
assert [wc_sum(rows)["cash_m6"] for rows in wc_results.values()]==[-20000,-20000,-20000,13000]
assert [wc_sum(rows)["peak_ap"] for rows in wc_results.values()]==[0,0,33000,66000]
assert all(wc_sum(rows)["cash_m7"]==wc_sum(rows)["profit"]==34000 for rows in wc_results.values())
assert wc_results["prebuy"][4]["cash"]==-71000 and wc_results["prebuy"][4]["inventory"]==33000
assert wc_results["net60"][4]["payables"]==60500 and wc_results["net60"][4]["cash"]==-10500
assert wc_results["net60"][6]["payables"]==33000
for key,rows in wc_results.items():
 assert all(r["cash"]==r["cumulative_profit"]-r["inventory"]-r["receivables"]+r["payables"] and r["reconciliation"]==0 for r in rows)
 assert rows[-1]["inventory"]==rows[-1]["receivables"]==rows[-1]["payables"]==0
import csv
reference=list(csv.DictReader((ROOT/'learn/market-entry/files/working-capital-reference.csv').open()))
assert len(reference)==32
for actual,expected in zip(reference,[r for rows in wc_results.values() for r in rows]):
 assert actual=={k:str(v) for k,v in expected.items()}
print('Actual WDI 64 records, 16 country-year rows, SQLite verification, 5 invalid-trade cases, no fabricated observations, CLI, four cash scenarios and safe rerun passed.')
