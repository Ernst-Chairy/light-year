"""Source snapshot, local coverage, duplicate and dimension guards, exact ZIP execution."""
from pathlib import Path
import tempfile,zipfile,subprocess,sys,json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/'market-entry-src'
sys.path.insert(0,str(SRC))
from analysis import normalize,local_trade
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
  assert set(z.namelist())=={'wdi_snapshot.json','wdi_long.csv','trade_template.csv','analysis.py','requirements.txt','README.md'}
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
 s=subprocess.run([sys.executable,'analysis.py'],cwd=root,capture_output=True,text=True)
 assert s.returncode!=0 and 'exists' in s.stderr
print('Actual WDI 64 records, 16 country-year rows, SQLite verification, 5 invalid-trade cases, no fabricated observations, CLI and safe rerun passed.')
