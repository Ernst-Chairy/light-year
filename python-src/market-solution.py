"""Reproducible analysis of the public WDI snapshot. No imputation."""
from pathlib import Path
import argparse,sqlite3,json,math
import pandas as pd
COUNTRIES={'IDN','MYS','PHL','THA','VNM'}
UNITS={'BX.KLT.DINV.WD.GD.ZS':'percent of GDP','IS.SHP.GOOD.TU':'TEU',
 'NE.EXP.GNFS.KD':'constant 2015 USD','NE.TRD.GNFS.ZS':'percent of GDP',
 'NV.IND.MANF.KD':'constant 2015 USD','NV.IND.MANF.ZS':'percent of GDP',
 'NY.GDP.MKTP.CD':'current USD','NY.GDP.MKTP.KD.ZG':'percent',
 'TM.VAL.MANF.ZS.UN':'percent of merchandise imports'}
KEY=['iso3','year','indicator']
MFG='NV.IND.MANF.KD';PORT='IS.SHP.GOOD.TU';FDI='BX.KLT.DINV.WD.GD.ZS'
def load(path):
    raw=pd.read_csv(path,keep_default_na=False,dtype=str)
    required=set(KEY+['value','unit','country','source_url'])
    if not required<=set(raw):raise ValueError('Missing required columns')
    raw['year']=pd.to_numeric(raw['year'],errors='raise')
    expected={(c,y,k) for c in COUNTRIES for y in range(2010,2026) for k in UNITS}
    if raw[KEY].duplicated().any() or set(raw[KEY].itertuples(index=False,name=None))!=expected:raise ValueError('Unexpected grain or coverage')
    if not raw['indicator'].map(UNITS).eq(raw['unit']).all():raise ValueError('Unit mismatch')
    if not raw.groupby('iso3')['country'].nunique().eq(1).all() or not raw['source_url'].str.startswith('https://api.worldbank.org/').all():raise ValueError('Invalid country/source')
    raw['value']=pd.to_numeric(raw['value'].replace('',pd.NA),errors='raise')
    if not raw['value'].dropna().map(math.isfinite).all():raise ValueError('Nonfinite value')
    return raw
def analyse(raw):
    coverage=raw.groupby('indicator',as_index=False).agg(expected=('value','size'),observed=('value','count'))
    coverage['missing']=coverage['expected']-coverage['observed']
    wide=raw.pivot(index=['iso3','year'],columns='indicator',values='value').reset_index()
    m=wide[['iso3','year',MFG]].rename(columns={MFG:'manufacturing_usd_2015'})
    # Shift the *key*, not the row position: a missing year must never borrow an older value.
    previous=m.rename(columns={'manufacturing_usd_2015':'prior_usd_2015'}).assign(year=lambda d:d.year+1)
    growth=m.merge(previous,on=['iso3','year'],how='left',validate='one_to_one')
    denom=growth['prior_usd_2015'].where(growth['prior_usd_2015']>0)
    growth['growth_pct']=(growth['manufacturing_usd_2015']/denom-1)*100
    latest=growth[growth.year==2025].copy().merge(wide[wide.year==2025][['iso3',PORT]],on='iso3',validate='one_to_one')
    # Latest common port observation is 2024, preserved as a separate field.
    ports=wide[['iso3','year',PORT]].dropna(subset=[PORT]);last_common=max(y for y,g in ports.groupby('year') if set(g.iso3)==COUNTRIES)
    last=ports[ports.year==last_common][['iso3',PORT]].rename(columns={PORT:'common_port_teu'})
    latest=latest.rename(columns={PORT:'port_2025_teu'}).merge(last,on='iso3',validate='one_to_one').assign(common_port_year=last_common)
    latest=latest.sort_values('iso3').reset_index(drop=True)
    return coverage,wide,growth,latest
def reconcile(raw,coverage,growth,latest):
    with sqlite3.connect(':memory:') as db:
        raw[KEY+['value']].to_sql('wdi',db,index=False)
        got=pd.read_sql_query('SELECT indicator, COUNT(*) AS expected, COUNT(value) AS observed, COUNT(*)-COUNT(value) AS missing FROM wdi GROUP BY indicator ORDER BY indicator',db)
        pd.testing.assert_frame_equal(coverage.reset_index(drop=True),got,check_dtype=False)
        sql=pd.read_sql_query('''SELECT a.iso3,a.year,a.value AS current,b.value AS prior,
            CASE WHEN b.value>0 THEN (a.value/b.value-1)*100 END AS growth_pct
            FROM wdi a LEFT JOIN wdi b ON a.iso3=b.iso3 AND a.indicator=b.indicator AND b.year=a.year-1
            WHERE a.indicator=? ORDER BY a.iso3,a.year''',db,params=[MFG])
        for x,y in zip(growth.sort_values(['iso3','year']).itertuples(index=False),sql.itertuples(index=False)):
            if (x.iso3,x.year)!=(y.iso3,y.year):raise ValueError('SQL key mismatch')
            for a,b in zip((x.manufacturing_usd_2015,x.prior_usd_2015,x.growth_pct),(y.current,y.prior,y.growth_pct)):
                if not (pd.isna(a) and pd.isna(b)) and not (pd.notna(a) and pd.notna(b) and math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-10)):raise ValueError('SQL value mismatch')
        ports=pd.read_sql_query('SELECT iso3, value FROM wdi WHERE indicator=? AND year=? ORDER BY iso3',db,params=[PORT,int(latest.common_port_year.iloc[0])])
        if ports.iso3.tolist()!=latest.iso3.tolist() or ports.value.tolist()!=latest.common_port_teu.tolist():raise ValueError('SQL port mismatch')
    return True
def reference(raw,coverage,wide,growth,latest):
    return {'observations':len(raw),'observed':int(raw.value.count()),'missing':int(raw.value.isna().sum()),'country_years':len(wide),'valid_growth':int(growth.growth_pct.count()),'missing_growth':int(growth.growth_pct.isna().sum()),'negative_fdi':int(((raw.indicator==FDI)&(raw.value<0)).sum()),'common_port_year':int(latest.common_port_year.iloc[0]),'market_2025':[{ 'iso3':r.iso3,'manufacturing_usd_2015_bn':round(r.manufacturing_usd_2015/1e9,6),'manufacturing_growth_pct':round(r.growth_pct,6),'port_2025_teu':None if pd.isna(r.port_2025_teu) else int(r.port_2025_teu),'common_port_teu':int(r.common_port_teu)} for r in latest.itertuples(index=False)]}
def run(folder,out):
    raw=load(folder/'market-data.csv');coverage,wide,growth,latest=analyse(raw);reconcile(raw,coverage,growth,latest);summary=reference(raw,coverage,wide,growth,latest)
    if out.exists():raise FileExistsError('Output directory already exists')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out.mkdir(parents=True)
    for name,data in [('coverage',coverage),('manufacturing-growth',growth),('market-comparison',latest)]:
        data.to_csv(out/(name+'.csv'),index=False,encoding='utf-8-sig',na_rep='')
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    fig,ax=plt.subplots(figsize=(8,4));ax.bar(latest.iso3,latest.manufacturing_usd_2015/1e9,color='#396a8d');ax.set_ylabel('Constant 2015 USD, billions');ax.set_title('Manufacturing value added, 2025 | World Bank WDI');fig.tight_layout();fig.savefig(out/'manufacturing-2025.png',dpi=140);plt.close(fig)
    print('SQLite reconciliation: PASS')
    return summary
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='output',type=Path);a=p.parse_args();run(Path(__file__).resolve().parent,a.out)
