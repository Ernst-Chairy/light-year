"""Global-e operating performance + Eurostat independent European demand panel.
Run: python analyze.py ../sources (original SEC JSON and Eurostat TSV.GZ downloads).
Without source dir, uses the published normalized input CSVs for offline reconstruction.
All money USD thousands. No forecasts, fictitious customer rows or budget assumptions.
"""
import sys,json,re,hashlib,sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import xlsxwriter
from xlsxwriter.utility import xl_col_to_name
P=Path(__file__).resolve().parent
q=pd.read_csv(P/'company-quarter.csv').sort_values('period').reset_index(drop=True)
num=list(q.columns[1:17])+['other_incl_israel']
num=[c for c in q.columns if c not in ['period','source_url','release_period','comparative']]
assert len(q)==19 and q.period.nunique()==19 and not q[num].isna().any().any()
assert (q.revenue-q.service-q.fulfillment).abs().max()<=1
assert (q.revenue-q.cogs-q.gross_profit).abs().max()<=1
assert (q.gross_profit-q.rd-q.sales_marketing-q.ga-q.operating_profit).abs().max()<=1
assert (q.revenue-q.us-q.uk-q.eu-q.other_incl_israel).abs().max()==0
EU='AT BE BG HR CY CZ DK EE FI FR DE EL HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE'.split()
GEOS=EU+['EU27_2020']
GROUPS=['IND_TOTAL','Y16_24','Y25_34','Y35_44','Y45_54','Y55_64','Y65_74','F_Y16_74','M_Y16_74']
SETS={
 'isoc_ec_ib20':('eurostat.tsv.gz',['I_BLT12','I_BUY3','I_BF_1_2','I_BF_3-5','I_BF_6-10','I_BF_GT10'],2022,2026),
 'isoc_ec_ibos':('ibos.tsv.gz',['I_BPG_DOM','I_BPG_EU','I_BPG_FOR','I_BPG_WRLD','I_BPG_UNK'],2022,2023),
 'isoc_ec_ibgs':('goods.tsv.gz',['I_BCLOT1','I_BSPG','I_BCG','I_BFURN1','I_BHARD1','I_BEEQU1','I_BCBW','I_BCPH','I_BBOOKNLG'],2022,2024)
}
# Same denominator throughout: PC_IND = percent of individuals in each specified group.
def extract_market(src):
 out=[];audit=[]
 for source,(filename,indicators,y0,y1) in SETS.items():
  data=pd.read_csv(src/filename,sep='\t',dtype=str); keys=data.iloc[:,0].str.split(',',expand=True)
  mask=keys[0].eq('A') & keys[1].isin(GROUPS)&keys[2].isin(indicators)&keys[3].eq('PC_IND')&keys[4].isin(GEOS)
  eligible=data[mask].copy(); k=keys[mask]
  for col in data.columns[1:]:
   yr=int(col.strip())
   if not y0<=yr<=y1:continue
   for idx,cell in eligible[col].items():
    v=str(cell).strip()
    m=re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)(?:\s+(.*))?',v)
    out.append({'dataset':source,'year':yr,'geo':k.loc[idx,4],'group':k.loc[idx,1],'indicator':k.loc[idx,2],'unit':'PC_IND','value':float(m[1]) if m else np.nan,'status':(m[2] or '') if m else v})
  audit.append({'dataset':source,'raw_series':len(data),'eligible_series':len(eligible),'sha256':hashlib.sha256((src/filename).read_bytes()).hexdigest()})
 d=pd.DataFrame(out).sort_values(['dataset','year','geo','group','indicator']).reset_index(drop=True)
 assert not d.duplicated(['dataset','year','geo','group','indicator','unit']).any()
 assert d.value.dropna().between(0,100).all()
 d.to_csv(P/'europe-demand.csv',index=False)
 for z in audit:
  sub=d[d.dataset==z['dataset']];z['selected_cells']=len(sub);z['observed_cells']=int(sub.value.notna().sum())
 return d,audit
SEC_TAGS={'revenue':'Revenues','cogs':'CostOfRevenue','gross_profit':'GrossProfit','rd':'ResearchAndDevelopmentExpense','sales_marketing':'SellingAndMarketingExpense','ga':'GeneralAndAdministrativeExpense','operating_profit':'OperatingIncomeLoss','net_profit':'NetIncomeLoss','operating_cash_flow':'NetCashProvidedByUsedInOperatingActivities','capex':'PaymentsToAcquirePropertyPlantAndEquipment','stock_comp':'ShareBasedCompensation'}
def extract_annual(src):
 f=json.loads((src/'companyfacts.json').read_text())['facts']['us-gaap']; obs=[]
 for y in range(2021,2026):
  for field,tag in SEC_TAGS.items():
   rr=[r for r in f[tag]['units']['USD'] if r.get('start')==f'{y}-01-01' and r.get('end')==f'{y}-12-31' and r.get('form')=='20-F' and r['filed']<='2026-12-31']
   assert rr
   r=max(rr,key=lambda x:x['filed']);obs.append(dict(year=y,field=field,value_usd_thousands=r['val']/1000,tag=tag,accession=r['accn'],filed=r['filed']))
 a=pd.DataFrame(obs);a.to_csv(P/'annual-sec-facts.csv',index=False);return a
if len(sys.argv)>1:
 src=Path(sys.argv[1]);m,audit=extract_market(src);sec=extract_annual(src); (P/'source-audit.json').write_text(json.dumps({'retrieval_date':'2026-12-31','market':audit,'SEC companyfacts SHA256':hashlib.sha256((src/'companyfacts.json').read_bytes()).hexdigest()},indent=2))
else:
 m=pd.read_csv(P/'europe-demand.csv');sec=pd.read_csv(P/'annual-sec-facts.csv')
# Exact annual disclosures, not sums of rounded quarters.
ann=sec.pivot(index='year',columns='field',values='value_usd_thousands').reset_index()
# Annual/9M operations tables in selected official releases; documented in company-period-extra.csv.
extra=pd.read_csv(P/'company-period-extra.csv')
annual=ann.merge(extra[extra.period.str.startswith('FY')].assign(year=lambda x:x.period.str[-4:].astype(int)),on='year').drop(columns='year')
# 9M financial statements also use explicit reported nine-month lines (actual).
ytd=q[q.period.str[:4].isin(['2025','2026'])&~q.period.str.endswith('Q4')].assign(year=lambda x:x.period.str[:4]).groupby('year')[num].sum().reset_index()
ytd['period']='9M'+ytd.year
ytd=ytd.drop(columns='year')
def metrics(d):
 d=d.copy()
 d['gross_margin']=d.gross_profit/d.revenue
 d['operating_margin']=d.operating_profit/d.revenue
 d['net_margin']=d.net_profit/d.revenue
 d['revenue_gmv']=d.revenue/d.gmv
 d['service_mix']=d.service/d.revenue
 d['marketing_pct']=d.sales_marketing/d.revenue
 d['hhi']=(d[['us','uk','eu','other_incl_israel']].div(d.revenue,axis=0)**2).sum(axis=1)*10000
 return d
q=metrics(q)
for col in ['revenue','gmv','gross_profit']:
 q[col+'_yoy']=q[col].pct_change(4)
q['gm_change_yoy_pp']=(q.gross_margin-q.gross_margin.shift(4))*100
q['op_margin_change_yoy_pp']=(q.operating_margin-q.operating_margin.shift(4))*100
q['rolling_4q_revenue']=q.revenue.rolling(4,min_periods=4).sum()
q['rolling_4q_op_profit']=q.operating_profit.rolling(4,min_periods=4).sum()
q['fy_q4_revenue_share']=q.revenue/q.groupby(q.period.str[:4]).revenue.transform('sum')
q.loc[~q.period.str.endswith('Q4'),'fy_q4_revenue_share']=np.nan
annual=metrics(annual);ytd=metrics(ytd)
# Growth bridge uses symmetric two-factor exact identity, not causal estimation.
def bridge(a,b,name):
 r0,r1=a.revenue_gmv,b.revenue_gmv; g0,g1=a.gross_margin,b.gross_margin
 v=(b.gmv-a.gmv)*(r0+r1)/2; rr=(r1-r0)*(a.gmv+b.gmv)/2
 p=(b.revenue-a.revenue)*(g0+g1)/2; mm=(g1-g0)*(a.revenue+b.revenue)/2
 stages=[('Revenue','GMV volume',v),('Revenue','Revenue/GMV mix',rr),('Gross profit','Revenue scale',p),('Gross profit','Gross margin',mm),('Operating profit','Gross profit change',b.gross_profit-a.gross_profit),('Operating profit','R&D cost change',a.rd-b.rd),('Operating profit','Sales and marketing cost change',a.sales_marketing-b.sales_marketing),('Operating profit','G&A cost change',a.ga-b.ga)]
 assert abs(v+rr-(b.revenue-a.revenue))<1e-6 and abs(p+mm-(b.gross_profit-a.gross_profit))<1e-6
 stages += [('Operating profit','Rounding reconciliation',(b.operating_profit-a.operating_profit)-(b.gross_profit-a.gross_profit+a.rd-b.rd+a.sales_marketing-b.sales_marketing+a.ga-b.ga))]
 stages += [('Regional revenue',c,b[c]-a[c]) for c in ['us','uk','eu','other_incl_israel']]
 return [dict(comparison=name,bridge=t,driver=k,delta_usd_thousands=round(float(x),6)) for t,k,x in stages]
bridges=pd.DataFrame(bridge(annual[annual.period=='FY2024'].iloc[0],annual[annual.period=='FY2025'].iloc[0],'FY2025 vs FY2024')+bridge(ytd.iloc[0],ytd.iloc[1],'9M2026 vs 9M2025')+bridge(q.iloc[14],q.iloc[18],'2026Q3 vs 2025Q3'))
bridges.to_csv(P/'growth-bridges.csv',index=False)
q.to_csv(P/'company-kpis.csv',index=False)
annual.to_csv(P/'company-annual.csv',index=False)
ytd.to_csv(P/'company-ytd.csv',index=False)
# Market overview: latest common observed year with broad national coverage, 2025 as fixed cohort year. 2026 data retained, no extrapolation.
def pivot(dataset,group,indicator,years):
 d=m[(m.dataset==dataset)&(m.group==group)&(m.indicator==indicator)&m.year.isin(years)&m.geo.isin(GEOS)]
 return d.pivot(index='geo',columns='year',values='value')
market=pivot('isoc_ec_ib20','IND_TOTAL','I_BLT12',[2022,2025,2026])
origin=pivot('isoc_ec_ibos','IND_TOTAL','I_BPG_FOR',[2022,2023])
clothes=pivot('isoc_ec_ibgs','IND_TOTAL','I_BCLOT1',[2022,2024])
market.columns=['purchases_2022','purchases_2025','purchases_2026'];origin.columns=['foreign_2022','foreign_2023'];
# The product module may lack 2025 values; maintain latest available 2024 separate rather than equate codes.
if len(clothes.columns)==2:clothes.columns=['clothes_2022','clothes_2024']
elif len(clothes.columns)==1:clothes.columns=[f'clothes_{clothes.columns[0]}']
screen=market.join(origin,how='outer').join(clothes,how='outer')
screen['purchase_change_pp']=screen.purchases_2026-screen.purchases_2022
screen['foreign_change_pp']=screen.foreign_2023-screen.foreign_2022
screen=screen.reset_index().sort_values('purchases_2026',ascending=False)
screen.to_csv(P/'market-screen.csv',index=False)
# Separate market dataset coverage and flags, missing values preserved as blanks.
coverage=m.groupby(['dataset','year']).agg(cells=('value','size'),observed=('value','count'),flags=('status',lambda s:s.fillna('').ne('').sum())).reset_index()
coverage.to_csv(P/'market-coverage.csv',index=False)
assert not m.duplicated(['dataset','year','geo','group','indicator','unit']).any()
# Cross-check published figures with independent SQL.
db=sqlite3.connect(':memory:');q.to_sql('q',db,index=False);m.to_sql('market',db,index=False)
assert db.execute("SELECT COUNT(*) FROM q").fetchone()[0]==19
assert db.execute("SELECT COUNT(value) FROM market").fetchone()[0]==int(m.value.notna().sum())
assert db.execute("SELECT SUM(revenue) FROM q WHERE period LIKE '2026%'").fetchone()[0]==865159
assert db.execute("SELECT SUM(revenue) FROM q WHERE period LIKE '2025%'").fetchone()[0]==962195
# Workbook has inspectable formulas for calculated KPI fields. Financial values are actual source amounts.
w=xlsxwriter.Workbook(P/'business-performance.xlsx',{'constant_memory':False})
w.set_properties({'title':'Global-e cross-border performance | 2022–2026Q3','comments':'Public-disclosure case. Europe panel is independent market context.'})
header=w.add_format({'bold':True,'bg_color':'#142e4c','font_color':'#f2e1b9','text_wrap':True,'valign':'vcenter'})
currency=w.add_format({'num_format':'#,##0;[Red](#,##0)'})
pct=w.add_format({'num_format':'0.0%;[Red](0.0%)'})
dec=w.add_format({'num_format':'0.00;[Red](0.00)'})
note=w.add_format({'text_wrap':True,'valign':'top'})
def sheet(name,d,formulas=None):
 ws=w.add_worksheet(name);ws.freeze_panes(1,1);ws.set_row(0,34);ws.write_row(0,0,list(d.columns),header);ws.set_column(0,len(d.columns)-1,17);ws.set_column(0,0,21)
 if 'source_url' in d:ws.set_column(d.columns.get_loc('source_url'),d.columns.get_loc('source_url'),50)
 for i,(_,r) in enumerate(d.iterrows(),1):
  for j,(col,val) in enumerate(r.items()):
   if pd.isna(val):continue
   if formulas and col in formulas:
    f,fmt=formulas[col](i+1,d)
    if f:ws.write_formula(i,j,f,fmt,float(val));continue
   if isinstance(val,(int,float,np.integer,np.floating)):ws.write_number(i,j,float(val),dec if isinstance(val,(float,np.floating)) and val%1 else currency)
   else:ws.write_string(i,j,str(val))
 ws.autofilter(0,0,len(d),len(d.columns)-1);return ws
def div(a,b): return lambda i,d:(f'={xl_col_to_name(d.columns.get_loc(a))}{i}/{xl_col_to_name(d.columns.get_loc(b))}{i}',pct)
formulas={'gross_margin':div('gross_profit','revenue'),'operating_margin':div('operating_profit','revenue'),'net_margin':div('net_profit','revenue'),'revenue_gmv':div('revenue','gmv'),'service_mix':div('service','revenue'),'marketing_pct':div('sales_marketing','revenue')}
def yoy(col):
 def f(i,d):
  c=xl_col_to_name(d.columns.get_loc(col));return (f'={c}{i}/{c}{i-4}-1',pct)
 return f
for c in ['revenue','gmv','gross_profit']:formulas[c+'_yoy']=yoy(c)
def hhi(i,d):
 x=[xl_col_to_name(d.columns.get_loc(c))+str(i) for c in ['us','uk','eu','other_incl_israel']];den=xl_col_to_name(d.columns.get_loc('revenue'))+str(i)
 return ('=10000*('+ '+'.join(f'({a}/{den})^2' for a in x)+')',dec)
formulas['hhi']=hhi
for k,base in [('gm_change_yoy_pp','gross_margin'),('op_margin_change_yoy_pp','operating_margin')]:
 formulas[k]=lambda i,d,b=base:(f'=100*({xl_col_to_name(d.columns.get_loc(b))}{i}-{xl_col_to_name(d.columns.get_loc(b))}{i-4})',dec)
for k,base in [('rolling_4q_revenue','revenue'),('rolling_4q_op_profit','operating_profit')]:
 formulas[k]=lambda i,d,b=base:(f'=SUM({xl_col_to_name(d.columns.get_loc(b))}{i-3}:{xl_col_to_name(d.columns.get_loc(b))}{i})',currency)
r=w.add_worksheet('Read me');r.set_column('A:A',32);r.set_column('B:B',96)
for i,(a,b) in enumerate([('Scope','Public-data business analysis; no employer engagement; no company order-level data, budget or geographic margin disclosed.'),('Units','USD thousands; company fiscal 2022Q1–2026Q3 actual. 2026 Q4 not reported.'),('Excel metrics','Formula cells calculate ratios, YoY, rolling sums, margin changes, concentration; annual facts independently from SEC 20-F. Quarterly rounding/restatements may differ slightly.'),('Market panel','Eurostat is independent national survey; never attribute these observations to Global-e. PC_IND means % of individuals in specified cohort. Missing observations blank, flags kept.'),('2026 market coverage','2026 adoption and recent purchasing reported for all 27 EU countries; frequency/product/origin modules have different survey years. Screening compares 2022 and 2026 adoption.'),('Origins','Direct seller-origin survey stops 2023; 2023 cross-border rates are historical, not current sales forecasts.'),('Bridge','Symmetric identity decomposes observed changes; not causal estimates. Regional other includes Israel and balance rounding.'),('Source and reproduce','See README.md, source-audit.json, company-quarter.csv and analyze.py. Each row links to its filing or official release.')]):
 r.write(i,0,a,header);r.write(i,1,b,note);r.set_row(i,36)
qs=sheet('Quarter KPIs',q,formulas);an=sheet('Annual GAAP',annual,formulas);sheet('9M comparisons',ytd,formulas);sheet('SEC facts',sec);sheet('Bridges',bridges);sheet('Europe demand',m);sheet('Country screening',screen);sheet('Market coverage',coverage);sheet('Period disclosures',extra)
for title,col in [('Revenue and gross profit','revenue'),('Operating profit','operating_profit')]:
 chart=w.add_chart({'type':'line'});c=q.columns.get_loc(col);chart.add_series({'name':col,'categories':['Quarter KPIs',1,0,len(q),0],'values':['Quarter KPIs',1,c,len(q),c]})
 if col=='revenue':
  c=q.columns.get_loc('gross_profit');chart.add_series({'name':'Gross profit','categories':['Quarter KPIs',1,0,len(q),0],'values':['Quarter KPIs',1,c,len(q),c]})
 chart.set_title({'name':title});chart.set_y_axis({'name':'USD thousands'});r.insert_chart('A'+('12' if col=='revenue' else '29'),chart)
w.close()
summary={'company_quarters':len(q),'market_cells':len(m),'market_observed':int(m.value.notna().sum()),'coverage':coverage.to_dict('records'),'annual':annual.to_dict('records'),'ytd':ytd.to_dict('records'),'latest':q.iloc[-1].to_dict(),'screening':screen.to_dict('records'),'bridges':bridges.to_dict('records')}
(P/'summary.json').write_text(json.dumps(json.loads(json.dumps(summary,default=str).replace('NaN','null')),ensure_ascii=False,indent=2,allow_nan=False))
print('PASS',len(q),'quarters,',len(m),'survey cells,',m.value.notna().sum(),'observed')
print(coverage.to_string(index=False));print(screen.to_string(index=False))
