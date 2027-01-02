"""Execute real WDI packet and check independently against original decimal values."""
from pathlib import Path
from decimal import Decimal
import collections,csv,json,tempfile,zipfile,subprocess,sys,os
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'career/cases/market-entry-project/market-data.csv'
with tempfile.TemporaryDirectory() as t:
 root=Path(t)
 with zipfile.ZipFile(ROOT/'learn/python/files/python-market-evidence.zip') as z:
    assert z.testzip() is None
    assert set(z.namelist())=={'market-data.csv','README.md','starter.py','solution.py','requirements.txt','expected.json'}
    z.extractall(root)
 assert (root/'market-data.csv').read_bytes()==source.read_bytes()
 rows=list(csv.DictReader(source.open()));assert len(rows)==720
 db={(r['iso3'],int(r['year']),r['indicator']):Decimal(r['value']) if r['value'] else None for r in rows}
 assert len(db)==720 and sum(x is not None for x in db.values())==713
 r=json.loads((root/'expected.json').read_text());assert [r[k] for k in ('observations','observed','missing','country_years','valid_growth','missing_growth','negative_fdi','common_port_year')]==[720,713,7,80,75,5,1,2024]
 for x in r['market_2025']:
    c=x['iso3'];new=db[c,2025,'NV.IND.MANF.KD'];old=db[c,2024,'NV.IND.MANF.KD']
    assert x['manufacturing_usd_2015_bn']==float(round(new/Decimal(1e9),6))
    assert x['manufacturing_growth_pct']==float(round((new/old-1)*100,6))
    assert x['port_2025_teu'] is None and db[c,2025,'IS.SHP.GOOD.TU'] is None
    assert x['common_port_teu']==int(db[c,2024,'IS.SHP.GOOD.TU'])
 assert db['THA',2020,'BX.KLT.DINV.WD.GD.ZS']<0
 env=dict(os.environ,MPLCONFIGDIR=str(root/'mpl'))
 cmd=[sys.executable,'solution.py'];run=subprocess.run(cmd,cwd=root,env=env,check=True,text=True,capture_output=True)
 assert 'SQLite reconciliation: PASS' in run.stdout
 assert json.loads((root/'output/summary.json').read_text())==r
 assert (root/'output/manufacturing-2025.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
 out=list(csv.DictReader((root/'output/manufacturing-growth.csv').open(encoding='utf-8-sig')))
 assert len(out)==80
 for x in out:
    c,y=x['iso3'],int(x['year']);v=db[c,y,'NV.IND.MANF.KD']
    assert abs(Decimal(x['manufacturing_usd_2015'])-v)<Decimal('.001')
    if y==2010:assert not x['prior_usd_2015'] and not x['growth_pct']
    else:assert abs(Decimal(x['growth_pct'])-(v/db[c,y-1,'NV.IND.MANF.KD']-1)*100)<Decimal('0.00000001')
 assert subprocess.run(cmd,cwd=root,env=env,capture_output=True).returncode!=0
 initial=(root/'output/summary.json').read_bytes()
 raw=(root/'market-data.csv').read_text()
 for i,variant in enumerate([raw+raw.splitlines()[1]+'\n',raw.replace('percent of GDP','USD',1),raw.replace(rows[0]['value'],'invalid',1),'\n'.join(raw.splitlines()[:-1])+'\n']):
    (root/'market-data.csv').write_text(variant)
    assert subprocess.run(cmd+['--out',f'bad-{i}'],cwd=root,env=env,capture_output=True).returncode!=0
    assert not (root/f'bad-{i}').exists()
 assert (root/'output/summary.json').read_bytes()==initial
print('Real WDI pack: 720 keys, 713 observations, 80 exact-year rows, SQLite and Decimal checks, 4 rejected malformed datasets, offline export pass.')
