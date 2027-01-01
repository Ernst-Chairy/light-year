"""Reproduce numerical analyses from frozen source CSVs.
Python 3.10+, pip install openpyxl matplotlib. No network needed.
All real historical source values are preserved; future plans and missing values remain labeled.
"""
from pathlib import Path
import csv, statistics, math, datetime as dt, sqlite3
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import LineChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter as col
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['svg.fonttype']='none'
P=Path(__file__).resolve().parent
names={'IDN':'Indonesia','MYS':'Malaysia','PHL':'Philippines','THA':'Thailand','VNM':'Vietnam'}
zh={'IDN':'印度尼西亚','MYS':'马来西亚','PHL':'菲律宾','THA':'泰国','VNM':'越南'}
codes=list(names)
ids=['NY.GDP.MKTP.CD','NY.GDP.MKTP.KD.ZG','NV.IND.MANF.KD','NV.IND.MANF.ZS','NE.TRD.GNFS.ZS','BX.KLT.DINV.WD.GD.ZS','NE.EXP.GNFS.KD','IS.SHP.GOOD.TU','TM.VAL.MANF.ZS.UN']
short=['Nominal GDP USD','Real GDP growth %','Manufacturing VA constant 2015 USD','Manufacturing share %','Trade/GDP %','FDI net inflow/GDP %','Exports constant 2015 USD','Container port traffic TEU','Manufactured imports share %']
read=lambda path:list(csv.DictReader((P/path).open(encoding='utf-8',newline='')))
raw=read('market-data.csv');project=read('project-evidence.csv');sector=read('sector-evidence.csv');lpi=read('lpi-data.csv')
D={(r['iso3'],r['indicator'],int(r['year'])):float(r['value']) if r['value'] else None for r in raw}
assert len(D)==len(raw)==720 and set(D)=={(c,i,y) for c in codes for i in ids for y in range(2010,2026)}
assert all(D[c,i,y] is not None for c in codes for i in ids[:7] for y in range(2011,2026))
get=lambda c,i,y:D[c,ids[i],y]
cagr=lambda a,b,n:(b/a)**(1/n)-1
avg=lambda a:statistics.mean(a)
std=lambda a:statistics.stdev(a)
ms={}
for c in codes:
 g=lambda i,y:get(c,i,y)
 s=lambda i:[g(i,y) for y in range(2021,2026)]
 ms[c]=[g(0,2025)/1e9,g(2,2025)/1e9,g(3,2025),100*cagr(g(2,2021),g(2,2025),4),100*cagr(g(2,2011),g(2,2025),14),100*g(2,2025)/g(2,2011),g(1,2025),avg(s(1)),std(s(1)),avg(s(4)),avg(s(5)),std(s(5)),100*cagr(g(6,2021),g(6,2025),4),g(7,2024)/1e6,100*cagr(g(7,2021),g(7,2024),3)]
metric_names=['GDP 2025 current USD bn','Manufacturing VA 2025 constant 2015 USD bn','Mfg share 2025 % GDP','Mfg CAGR 2021-25 %','Mfg CAGR 2011-25 %','Mfg index 2025 2011=100','Real GDP growth 2025 %','Mean GDP growth 2021-25 %','GDP growth SD 2021-25 pp','Mean trade/GDP 2021-25 %','Mean FDI/GDP 2021-25 %','FDI/GDP SD 2021-25 pp','Real exports CAGR 2021-25 %','Port traffic 2024 million TEU','Port traffic CAGR 2021-24 %']
# Pareto frontier only on 2 explicit dimensions; additional factors remain visible separately.
pareto={c:not any(ms[x][1]>=ms[c][1] and ms[x][3]>=ms[c][3] and (ms[x][1]>ms[c][1] or ms[x][3]>ms[c][3]) for x in codes if x!=c) for c in codes}
with (P/'market-summary.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['iso3','country',*metric_names,'Pareto scale-growth']);w.writerows([[c,names[c],*ms[c],pareto[c]] for c in codes])
S={r['metric']:float(r['value']) for r in sector}
sector_calc=[
('China share of goods imports','China imports / all imports',S['Goods imports from China']/S['Goods imports']),
('FDI-sector share of goods imports','FDI sector imports / all imports',S['FDI-sector goods imports']/S['Goods imports']),
('FDI-sector share of goods exports','FDI sector exports / all exports',S['FDI-sector goods exports']/S['Goods exports']),
('Production inputs share of imports','Production input imports / all imports',S['Production inputs imports']/S['Goods imports']),
('Disbursed / registered inward investment ratio (not execution rate)','Disbursed / registered in same year, distinct project cohorts',S['Disbursed inward FDI']/S['Registered inward investment incl adjustments and equity purchases']),
('Goods trade balance USD bn','Exports less imports',S['Goods exports']-S['Goods imports'])]
with (P/'sector-analysis.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['metric','derivation','value']);w.writerows(sector_calc)
# Milestone dates are intervals, not guessed exact dates; start/end represent published window.
M=[
('JD Long An','JD1','Groundbreaking','reported actual','2021-12-31','2021-12-31','Reported ceremony; not necessarily commencement of all construction'),
('JD Long An','JD1','Completion target','announced target','2022-07-01','2022-09-30','Actual completion unverified'),
('JD Hai Phong','JD2','Original construction start target','announced prior target','2022-07-01','2022-09-30','Prior public target'),
('JD Hai Phong','JD2','Original completion target','announced prior target','2023-04-01','2023-06-30','Prior public target'),
('JD Hai Phong','JD3','Groundbreaking','reported actual','2022-05-12','2022-05-12','Ceremony, not evidence of completion'),
('JD Hai Phong','JD3','Updated completion target','announced revised target','2022-10-01','2022-12-31','Two calendar-quarter labels earlier than original, not actual acceleration'),
('Maersk Bac Ninh','M1','Opening','reported actual','2019-12-11','2019-12-11','Reported operational opening'),
('Maersk VN three warehouses','M2','Operating window','reported actual window','2020-10-01','2021-03-31','Three facilities opened in Q4 2020 / Q1 2021 collectively; individual exact dates unknown'),
('Maersk Hai Phong','M3','Bonded warehouse opening','reported actual','2024-11-04','2024-11-04','Opening press release'),
('Viettel Lang Son','VG1','Phase 1 opening','reported actual','2024-12-11','2024-12-11','Phase 2 land clearance in progress per 18 Dec release'),
('Viettel Lang Son','VG2','Government inspection','reported actual','2026-09-16','2026-09-16','Reported capacity not actual throughput'),
('Maersk Shah Alam','M4','Mega DC opening','reported actual','2025-11-05','2025-11-05','Opened gross floor area ~180k m²'),
('DHL Hung Yen','DHL1','Groundbreaking','reported actual','2026-07-24','2026-07-24','Actual event only'),
('DHL Hung Yen','DHL1','Phase 1 completion target','future announced target','2027-01-01','2027-06-30','Target half-year, actual unknown'),
('DHL Hung Yen','DHL1','Phase 2 construction start target','future announced target','2028-07-01','2028-12-31','Target half-year, actual unknown')]
with (P/'milestones.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['project','source_id','milestone','status','window_start','window_end','interpretation']);w.writerows(M)
# Decision-gate dependency logic; no actual or invented durations.
gates=[
('A','Validate customer demand','—','Commercial','SKU/order history, route volume, LOI or commitment','No qualified buyers → hold'),
('B','Customs / entity / legal due diligence','A','Compliance','Written HS code, importer, local entity and tax counsel','No compliant route → hold'),
('C','Vendor / site tender','A','Procurement','Comparable written 3PL bids: rates, capacity, service terms','Unquoted scope → hold'),
('D','Finance approval','B+C','Finance/sponsor','Actual unit economics, credit terms, signed budget, downside liquidity','No committed funding → no contract'),
('E','Contract and facility readiness','D','Operations','Signed service agreement; storage capacity, insurance, security and WMS tests','Unaccepted controls → no inventory release'),
('F','Inbound pilot and staff preparation','E','Operations','Tracking, cycle counts, acceptance checks and reconciliation','Unreconciled pilot → hold'),
('G','Handover / launch','F','Sponsor','Signed acceptance, KPI owners, escalation pathway','No acceptance → postpone launch')]
risks=[
('R1','Customer / SKU demand unknown','Vietnam national demand indicators not order data','Commercial','Request order logs, LOIs and pipeline by SKU','Hold site lease until validated recurring demand','A'),
('R2','Country / import compliance','Regulatory and licensing applicability not assessed for actual SKUs','Compliance','Obtain licensed local counsel and broker guidance','Hold shipment/contract if permit or HS treatment unresolved','B'),
('R3','FX / funding / working capital','Project level prices, terms and currencies absent','Finance','Collect firm quotes, currency exposures, credit terms and funding plan','No approval until adverse cash case can be covered','D'),
('R4','Schedule baseline change','JD Hai Phong targets revised 2023Q2 → 2022Q4; actual finish unknown','PM','Maintain versioned milestone log, approval of baseline changes','Do not call revised target realized delivery','D'),
('R5','Boundary / facility readiness','Viettel phase one opened while phase two land clearance pending','Operations','Gate each phase by legal and operational acceptance','Do not release stock to unaccepted space','E'),
('R6','Inventory / SLA failures','NSO manufacturing inventory index grew faster than shipment index','Operations','Measure stock variance, service failure and aging by SKU','Hold launch if acceptance fails','F'),
('R7','Cross-border concentration','China ~41% of Vietnam goods imports in 2025','Supply chain','Validate dual sourcing and alternate route quotes','Review sourcing concentration and route outage contingency','A/C'),
('R8','Competition / excess capacity','Maersk Malaysia opened large multi-client site; DHL VN capacity planned','Commercial','Compare available 3PL services and customer differentiation','Prefer flexible third-party service until utilization proven','C')]
finance=[
('Demand','Annual eligible orders, units per order, commitments','Customer order logs/LOIs','No','No revenue forecast'),
('Revenue','Contract unit price, fulfillment fees, service tariff','Signed pricing or customer quotes','No','No margin or cash revenue'),
('Setup','3PL onboarding, fit-out / deposits, system integration','Comparable written quotes','No','No project capex'),
('Variable cost','Freight, customs, duty, handling, packaging','Forwarder & customs broker quotes / HS codes','No','No per-unit contribution'),
('Fixed cost','Occupancy, wages, security, insurance, utilities','Supplier bids and employment cost','No','No monthly fixed cost'),
('Working capital','Inventory holdings, credit terms, collection schedule','Stock target approval; supplier/customer terms','No','No cash conversion forecast'),
('Tax and FX','Import VAT, corporate tax, FX exposure & hedging','Independent local counsel and quote-date FX','No','No after-tax NPV/IRR'),
('Comparator','DHL Hung Yen ~1.9tn VND (€63m) announced; Viettel ~3.3tn VND total announced','DHL1/DHL2; VG1','Yes: only benchmark','Different area/scope; no direct cost scaling')]
wb=Workbook();ws=wb.active;ws.title='Readme'
def sheet(name,header,rows):
 s=wb.create_sheet(name);s.append(header)
 for r in rows:s.append(r)
 return s
for row in [
['PORTFOLIO | Market-entry research','Public evidence, AI-assisted self-study: no statement of actual project participation.'],
['Data snapshot','WDI API source 2 last updated 2026-12-16, retrieved UTC 2027-01-01; 720 grid rows across 5 countries × 9 indicators × 2010-25.'],
['Windows','2011–2025 long-run context (14 growth intervals); 2021–2025 decision window (4 CAGR intervals; sample SD over five annual values). 2010 baseline retained to derive 2011 YoY.'],
['Missing data','Seven missing latest-window entries in shipping 2025 and Vietnamese manufactured import share 2024–25; verify all other missing via QA. Do not fill missing with zeros.'],
['License','WDI CC BY 4.0, source World Bank; transformed. https://data.worldbank.org/summary-terms-of-use'],
['Scale','Constant 2015 USD mfg VA compares real value added, not logistics market revenue or precise nominal capacity.'],
['Decision','No weights/score. Pareto frontier on real mfg scale & recent CAGR, rank trade/intensity, FDI, infrastructure separately.'],
['Sources','Market raw, sector official, LPI 2023 survey, company and government project disclosures. Source URLs preserved.'],
['Model','Financial and project schedule data absent; no simulated costs, ROI or WBS dates. Timeline intervals depict actual published milestones / announced targets separately.'],
['Reproduce','Keep CSVs with reproduce.py, pip install openpyxl matplotlib, run python reproduce.py; compare Excel formulas against market-summary.csv.'],
['Personal review','Recompute formulas and interpret before citing in CV. Distinguish actual event, announced target, analyst recommendation.']
]:ws.append(row)
rawsheet=sheet('WDI Raw',list(raw[0]),[[float(v) if k=='value' and v else (int(v) if k=='year' else (v or None)) for k,v in r.items()] for r in raw])
qa=sheet('Data quality',['Indicator','Grid rows','Nonmissing','Missing','2021-25 missing','Source last update'],[])
for i in ids:
 vals=[D[c,i,y] for c in codes for y in range(2010,2026)]
 qa.append([i,len(vals),sum(v is not None for v in vals),sum(v is None for v in vals),sum(D[c,i,y] is None for c in codes for y in range(2021,2026)),'2026-12-16'])
# Wide normalized table with direct, traceable references to raw data.
lookup={(r['iso3'],r['indicator'],int(r['year'])):n for n,r in enumerate(raw,2)}
wide=sheet('Annual panel',['ISO3','Country','Year',*short,'Mfg index 2011=100','Mfg index 2021=100','Mfg YoY %'],[])
rowref={(c,y):2+j*16+(y-2010) for j,c in enumerate(codes) for y in range(2010,2026)}
for c in codes:
 for y in range(2010,2026):
  n=rowref[c,y]; formulas=[None if get(c,j,y) is None else f"='WDI Raw'!F{lookup[c,i,y]}" for j,i in enumerate(ids)]
  wide.append([c,names[c],y,*formulas,f'=F{n}/F{rowref[c,2011]}*100',f'=F{n}/F{rowref[c,2021]}*100',None if y==2010 else f'=(F{n}/F{n-1}-1)*100'])
s=sheet('Decision matrix',['ISO3','Country',*metric_names,'Pareto scale-growth (Python)'],[])
for n,c in enumerate(codes,2):
 a=lambda c,y:rowref[c,y]
 b,e=a(c,2021),a(c,2025); z=a(c,2011); p=a(c,2024)
 # Annual panel: GDP D, growth E, mfg F, share G, trade H, FDI I, exports J, TEU K.
 Q=lambda column,i:f"'Annual panel'!{column}{i}"
 R=lambda column:f"'Annual panel'!{column}{b}:{column}{e}"
 s.append([c,names[c],f'={Q("D",e)}/1E9',f'={Q("F",e)}/1E9',f'={Q("G",e)}',f'=(({Q("F",e)}/{Q("F",b)})^(1/4)-1)*100',f'=(({Q("F",e)}/{Q("F",z)})^(1/14)-1)*100',f'={Q("F",e)}/{Q("F",z)}*100',f'={Q("E",e)}',f'=AVERAGE({R("E")})',f'=STDEV({R("E")})',f'=AVERAGE({R("H")})',f'=AVERAGE({R("I")})',f'=STDEV({R("I")})',f'=(({Q("J",e)}/{Q("J",b)})^(1/4)-1)*100',f'={Q("K",p)}/1E6',f'=(({Q("K",p)}/{Q("K",b)})^(1/3)-1)*100',pareto[c]])
s.conditional_formatting.add('D2:D6',ColorScaleRule(start_type='min',start_color='E4EAF1',end_type='max',end_color='79B7AD'))
s.conditional_formatting.add('F2:F6',ColorScaleRule(start_type='min',start_color='E4EAF1',end_type='max',end_color='79B7AD'))
tr=sheet('Long run index',['Year',*codes],[])
for y in range(2011,2026):tr.append([y,*[f"='Annual panel'!M{rowref[c,y]}" for c in codes]])
chart=LineChart();chart.title='Real manufacturing value added (2011 = 100)';chart.y_axis.title='Index';chart.x_axis.title='Year';chart.add_data(Reference(tr,min_col=2,max_col=6,min_row=1,max_row=16),titles_from_data=True);chart.set_categories(Reference(tr,min_col=1,min_row=2,max_row=16));chart.width=25;chart.height=12;tr.add_chart(chart,'H2')
sheet('LPI 2023',list(lpi[0]),[[float(v) if k not in ('iso3','year','source_url') else v for k,v in r.items()] for r in lpi])
secws=sheet('VN official sector',list(sector[0]),[[float(v) if k=='value' else v for k,v in r.items()] for r in sector])
secref={r['metric']:i for i,r in enumerate(sector,2)}
Sref=lambda n:f"'VN official sector'!C{secref[n]}"
sr=sheet('Sector analysis',['Metric','Method','Excel result','Unit','Caveat'],[])
for metric,n,d in [('China share of goods imports','Goods imports from China','Goods imports'),('FDI-sector import share','FDI-sector goods imports','Goods imports'),('FDI-sector export share','FDI-sector goods exports','Goods exports'),('Production input share','Production inputs imports','Goods imports'),('Disbursed / registered ratio','Disbursed inward FDI','Registered inward investment incl adjustments and equity purchases')]:
 sr.append([metric,'Numerator / denominator',f'={Sref(n)}/{Sref(d)}','ratio','Different cohorts; NOT conversion or execution rate' if 'Disbursed' in metric else 'Aggregate preliminary 2025'])
sr.append(['Goods trade balance','Exports − imports',f'={Sref("Goods exports")}-{Sref("Goods imports")}','USD bn','Preliminary, FO​B exports and CIF imports'])
sheet('Project evidence',list(project[0]),[list(r.values()) for r in project])
ml=sheet('Milestones',['Project','Source ID','Milestone','Status','Window start','Window end','Interpretation','Window length days'],[])
for n,r in enumerate(M,2):
 ml.append([*r[:4],dt.date.fromisoformat(r[4]),dt.date.fromisoformat(r[5]),r[6],f'=F{n}-E{n}+1'])
# Timeline quarters (actual event = A, reported window = AW, disclosed plan = P), not work durations.
quarters=[(y,q) for y in range(2019,2029) for q in range(1,5)]
tg=sheet('Timeline by quarter',['Milestone','Status',*[f'{y}Q{q}' for y,q in quarters]],[])
for n,r in enumerate(M,2):
 row=[r[0]+' | '+r[2],r[3]]
 for y,q in quarters:
  a=dt.date(y,3*q-2,1);b=(dt.date(y+1,1,1) if q==4 else dt.date(y,3*q+1,1))-dt.timedelta(days=1)
  intersects=dt.date.fromisoformat(r[4])<=b and dt.date.fromisoformat(r[5])>=a
  row.append(('A' if r[3]=='reported actual' else ('AW' if 'actual window' in r[3] else 'P')) if intersects else '')
 tg.append(row)
for row in tg.iter_rows(min_row=2,min_col=3):
 for c in row:
  if c.value in ('A','AW'):c.fill=PatternFill('solid',fgColor='71BFAE')
  elif c.value=='P':c.fill=PatternFill('solid',fgColor='E5C582')
wg=sheet('WBS and gates',['ID','Proposed scope','Predecessor','Proposed owner','Acceptance proof','Hold trigger','Actual duration'],[list(r)+['Not disclosed / TBC'] for r in gates])
sheet('Risk register',['ID','Risk','Evidence or gap','Proposed owner','Mitigation / evidence request','Trigger/response','Gate'],risks)
sheet('Budget evidence',['Cost / cash category','Metric needed','Required source','Verified project-specific input?','Decision treatment'],finance)
sheet('KPI definitions',['Metric','Definition','Required fields','Actual / target'],[
('OTIF','Eligible orders delivered complete and by committed time / eligible delivered orders','order ID, promised date, delivery time, units ordered and delivered','Not available'),
('Inventory accuracy','Correct counted SKU locations / counted SKU locations','SKU, bin, physical count, WMS count','Not available'),
('Fill rate','Units fulfilled on first request / units requested','order item ID, units requested and fulfilled','Not available'),
('Warehouse cost per shipped unit','Verified warehouse cost / eligible units shipped','billing ledger, shipped unit quantity','Not available'),
('Cash conversion cycle','DIO + DSO − DPO, consistent period and accounting definitions','stock, AR, AP, COGS, revenue','Not available')])
sheet('Source register',['Indicator or source ID','Source URL','Scope'],[[i, next(r['source_url'] for r in raw if r['indicator']==i),short[j]] for j,i in enumerate(ids)]+[[r['source_id'],r['source_url'],r['company'] if 'company' in r else r['metric']] for r in list({r['source_id']:r for r in project+sector}.values())]+[['LPI2023',lpi[0]['source_url'],'World Bank 2023 historical survey components, not the new LPI 2.0']])
for s in wb:
 s.freeze_panes='D2' if s.title=='Timeline by quarter' else 'B2';s.sheet_view.showGridLines=False
 s.auto_filter.ref=s.dimensions
 for c in s[1]:c.fill=PatternFill('solid',fgColor='112B4D');c.font=Font(bold=True,color='EACA91');c.alignment=Alignment(wrap_text=True,vertical='center')
 s.row_dimensions[1].height=35
 for row in s.iter_rows(min_row=2):
  for c in row:
   c.alignment=Alignment(vertical='top',wrap_text=True)
   if c.data_type=='f':c.font=Font(color='24734C');c.number_format='#,##0.00'
   elif isinstance(c.value,(int,float)) and not isinstance(c.value,bool):c.font=Font(color='235C9E');c.number_format='#,##0.00' if isinstance(c.value,float) else '0'
   if c.row%2==0 and not (s.title=='Timeline by quarter' and c.value in ('A','AW','P')):c.fill=PatternFill('solid',fgColor='ECF2F8')
 for column in s.columns:
  width=max(len(str(c.value or '')) if c.data_type!='f' else 18 for c in column)
  s.column_dimensions[column[0].column_letter].width=min(84,max(13,width+2))
 for i in range(2,s.max_row+1):s.row_dimensions[i].height=34 if s.title not in ('WDI Raw','Annual panel','Long run index','Decision matrix','Timeline by quarter') else 26
for j in range(3,len(quarters)+3):tg.column_dimensions[col(j)].width=8
for n in range(2,sr.max_row):sr.cell(n,3).number_format='0.00%'
wb.save(P/'market-model.xlsx')
# Offline chart artifacts. No projections; historical window only.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.labelcolor':'#D6E3F3','xtick.color':'#D6E3F3','ytick.color':'#D6E3F3','axes.edgecolor':'#3E5874','axes.titlecolor':'#E9C992','text.color':'#D6E3F3','figure.facecolor':'#0C1D34','axes.facecolor':'#0C1D34','savefig.facecolor':'#0C1D34'})
colors={'IDN':'#E1A675','MYS':'#87D2C4','PHL':'#C1A2E4','THA':'#9BB7E4','VNM':'#F4D88E'}
def savechart(fig,name):fig.tight_layout(pad=2);fig.savefig(P/name,dpi=140);fig.savefig(P/name.replace('.png','.svg'),format='svg');plt.close(fig)
fig,a=plt.subplots(figsize=(10,5))
for c in codes:
 y=list(range(2011,2026));a.plot(y,[100*get(c,2,t)/get(c,2,2011) for t in y],label=names[c],color=colors[c],lw=3 if c=='VNM' else 1.8)
a.axvspan(2021,2025,color='#49718A',alpha=.12);a.grid(alpha=.15);a.set_xticks([2011,2013,2015,2017,2019,2021,2023,2025]);a.set_ylabel('Real manufacturing VA (2011 = 100)');a.set_title('Manufacturing scale has shifted over 15 years',loc='left');a.legend(loc='upper left',facecolor='#12273F',edgecolor='#3E5874',ncol=2);savechart(fig,'manufacturing-trend.png')
fig,a=plt.subplots(figsize=(10,5))
for c in codes:
 x,y=ms[c][1],ms[c][3];a.scatter(x,y,s=130,color=colors[c],edgecolors='#E8EFFF',linewidth=.6);a.annotate(names[c],(x,y),xytext=(7 if c!='IDN' else -65,7),textcoords='offset points')
a.axhline(0,color='#A0B3C9',lw=.8);a.grid(alpha=.16);a.set_xlim(65,285);a.set_xlabel('2025 manufacturing VA, constant 2015 US$bn');a.set_ylabel('2021–25 manufacturing CAGR (%)');a.set_title('Scale–growth tradeoff: two non-dominated alternatives',loc='left');savechart(fig,'market-frontier.png')
fig,a=plt.subplots(figsize=(10,5))
for c in codes:a.plot(range(2021,2026),[get(c,1,y) for y in range(2021,2026)],marker='o',label=names[c],color=colors[c],lw=2.5 if c=='VNM' else 1.5)
a.set_xticks(range(2021,2026));a.set_ylabel('Real GDP growth (%)');a.grid(alpha=.15);a.set_title('Rebound volatility is material in the five-year window',loc='left');a.legend(facecolor='#12273F',edgecolor='#3E5874',ncol=2);savechart(fig,'growth-volatility.png')
fig,a=plt.subplots(figsize=(10,5))
for c in codes:a.plot(range(2021,2025),[get(c,7,y)/1e6 for y in range(2021,2025)],marker='o',color=colors[c],label=names[c],lw=2)
a.grid(alpha=.15);a.set_xticks(range(2021,2025));a.set_ylabel('Container port traffic, million TEU');a.set_title('Port traffic: lagged logistics evidence, not local demand',loc='left');a.legend(facecolor='#12273F',edgecolor='#3E5874',ncol=2);savechart(fig,'port-traffic.png')
fig,a=plt.subplots(figsize=(10,4))
nms=['China share of imports','FDI-sector import share','FDI-sector export share','Production input share']
val=[r[2]*100 for r in sector_calc[:4]]
a.barh(nms,val,color=['#E1A675','#87D2C4','#9BB7E4','#F4D88E']);a.invert_yaxis();a.set_xlim(0,108);a.set_xlabel('% of corresponding 2025 goods total');a.grid(axis='x',alpha=.12)
for j,x in enumerate(val):a.text(x+1,j,f'{x:.1f}%',va='center')
a.set_title('Vietnam 2025: industrial and external exposure',loc='left');savechart(fig,'vietnam-sector.png')
print('WDI rows',len(raw),'missing',sum(v is None for v in D.values()),'source lastupdated',set(r['wdi_lastupdated'] for r in raw))
print('Pareto frontier',[c for c in codes if pareto[c]])
print('sector analysis',sector_calc)
for c in codes:print(c,[round(v,2) for v in ms[c]])
