"""Rebuild the analytical workbook and print auditable results from the bundled evidence.
Run: python -m pip install openpyxl ; python reproduce.py
Optional: python reproduce.py --check-api compares current WDI values (revisions may differ).
No simulated project information or synthetic financial data.
"""
import csv, pathlib, sys, urllib.request, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
P=pathlib.Path(__file__).resolve().parent
read=lambda name:list(csv.DictReader((P/name).open(encoding='utf-8',newline='')))
raw=read('market-data.csv'); evidence=read('project-evidence.csv')
codes=['MYS','THA','VNM']
ids=['NY.GDP.MKTP.CD','NY.GDP.MKTP.KD.ZG','NV.IND.MANF.ZS','NE.TRD.GNFS.ZS']
countries=['Malaysia','Thailand','Vietnam']
d={(r['iso3'],r['indicator']):float(r['value']) for r in raw}
assert len(d)==12 and len(raw)==12
assert set(r['year'] for r in raw)=={'2024'}
rows=[[d[c,i] for i in ids] for c in codes]
if '--check-api' in sys.argv:
 for i in ids:
  r=next(r for r in raw if r['indicator']==i)
  values=json.load(urllib.request.urlopen(r['source_url'],timeout=30))[1]
  for v in values:
   code=v['countryiso3code']
   if code in codes: print('API',code,i,'snapshot',d[code,i],'current',v['value'])
w=Workbook();s=w.active;s.title='Guide'
for row in [
['Market entry | 海外市场进入','Independent AI-assisted public-evidence case; NOT employment or actual project participation'],
['Market data','World Bank WDI observations, 2024 common vintage; extracted 2027-01-01 UTC.'],
['License','World Bank WDI CC BY 4.0; attribution and source links preserved. https://data.worldbank.org/summary-terms-of-use'],
['Project data','JD Property official announcements and Vietnam Government Portal, factual paraphrases only.'],
['Method','GDP × manufacturing share estimates manufacturing VA in current USD; not addressable warehouse market.'],
['Decision','Vietnam leads growth and openness; Thailand leads industrial scale. No arbitrary weighted score.'],
['Unknowns','JD actual completion, actual capex, operating performance not established. No fabricated financial forecast or durations.'],
['Work plan','Proposed decision gates, not JD internal project records. No calculated critical path without durations.'],
['Reproduce','CSV→Market sheet→rank columns. Compare formula results to report. Recheck source revision metadata independently.'],
['Before résumé','Personally re-run, explain sources and missing information, document your contribution; do not claim corporate delivery.']
]:s.append(row)
s=w.create_sheet('Market')
s.append(['Country','ISO3','2024 GDP (USD)','2024 growth (%)','Mfg VA / GDP (%)','Trade / GDP (%)','Mfg VA (USD bn)','Scale rank','Growth rank','Openness rank'])
for i,(c,n,r) in enumerate(zip(codes,countries,rows),2):
 s.append([n,c,*r,f'=C{i}*E{i}/100/1000000000',f'=RANK(G{i},$G$2:$G$4,0)',f'=RANK(D{i},$D$2:$D$4,0)',f'=RANK(F{i},$F$2:$F$4,0)'])
for r in s.iter_rows(min_row=2,max_row=4,min_col=3,max_col=7):
 for c in r:c.number_format='#,##0.00'
s=w.create_sheet('Source data')
s.append(list(raw[0]))
for r in raw:s.append([float(v) if k=='value' else v for k,v in r.items()])
s=w.create_sheet('Project evidence');s.append(list(evidence[0]))
for r in evidence:s.append(list(r.values()))
s=w.create_sheet('Milestone log')
for r in [
['Site','Disclosure date','Milestone','Status / certainty','Source ID'],
['Tan Duc','2021-12-31','Groundbreaking','Reported actual','JD1'],
['Tan Duc','2022 Q3','Completion target','Contemporaneous plan; actual unknown','JD1'],
['Hai Phong','2022-01-30','Announced start Q3 2022; finish Q2 2023','Prior plan','JD2'],
['Hai Phong','2022-05-12','Groundbreaking','Reported actual','JD3'],
['Hai Phong','2022 Q4','Updated completion target','Revised plan; actual unknown','JD3'],
['Lang Son','2024-12-11','Phase 1 opening','Reported actual; phase 2 still clearing land as of 2024-12-18','VG1'],
['Lang Son','2026-09-16','Government site visit','Reported actual; design capacity distinct from throughput','VG2']
]:s.append(r)
s=w.create_sheet('Decision gates')
for r in [
['ID','Proposed package (not actual JD WBS)','Predecessors','Duration','Acceptance evidence','Role'],
['A','Demand and segment research','—','TBC','Qualified customer demand, SKU flows and order history','Commercial'],
['B','Legal, customs, tax and entity diligence','A','TBC','Written independent compliance assessment','Compliance'],
['C','3PL and site tender','A','TBC','Comparable written bids, lease conditions and SLA','Procurement'],
['D','Investment decision','B+C','TBC','Approved budget, funding and risk review','Sponsor'],
['E','Inbound, facility and WMS readiness','D','TBC','Inventory, equipment and system acceptance','Operations'],
['F','Training and acceptance pilot','E','TBC','Safety, reliability and accounting reconciliation','Operations'],
['G','Launch / handover','F','TBC','Signed acceptance, operational KPI owners','Sponsor']
]:s.append(r)
s=w.create_sheet('Financial data gaps')
for r in [
['Metric','Value / status','Treatment'],
['Viettel Lang Son total planned investment VND','~3,300,000,000,000','Published government reported aggregate; not JD actual capex'],
['Entire site area ha','>143','Government source; phase-one extent is different'],
['Phase one area ha','~58','Opening 2024-12-11; not entire site'],
['JD project capex','Not disclosed in examined sources','Do not impute benchmark'],
['Warehouse rent / staffing / freight','Not disclosed','Obtain like-for-like written quotes before approval'],
['Sales volume / rates / direct costs','Not disclosed','Obtain documented commercial commitments'],
['IRR, NPV and payback','Not estimable','No invented forecast; funding gate remains closed']
]:s.append(r)
s=w.create_sheet('Risk register')
for r in [
['Risk (analyst identified)','Known / missing evidence','Proposed mitigation','Owner'],
['Land/site approvals','JD disclosed groundbreaking; actual readiness unknown','Verify permit, site and contract documentation','Compliance'],
['Forecast schedule change','Hai Phong completion target changed between announcements','Maintain baseline and change records; check actual signoff','PM'],
['Funding shortfall','JD investment not disclosed','Request scoped quotations and budget approvals','Finance'],
['Customs / tax / HS codes','No product-specific determination','Written local legal and broker advice','Compliance'],
['Unproven demand','Macro proxy is not customer order volume','Interview buyers, obtain commercial evidence','Commercial'],
['Service readiness','No JD fulfilment metrics in selected sources','Pilot, inventory variance and delivery SLA checks','Operations']
]:s.append(r)
for s in w:
 s.freeze_panes='B2';s.sheet_view.showGridLines=False
 for c in s[1]:c.fill=PatternFill('solid',fgColor='112B4D');c.font=Font(bold=True,color='EACA91')
 for row in s.iter_rows(min_row=2):
  for c in row:
   c.alignment=Alignment(vertical='top',wrap_text=True)
   if c.data_type=='f':c.font=Font(color='24734C')
   elif isinstance(c.value,(int,float)):c.font=Font(color='235C9E')
   if c.row%2==0:c.fill=PatternFill('solid',fgColor='EBF2F9')
 for col in s.columns:
  width=max(len(str(c.value or '')) if c.data_type!='f' else 15 for c in col)
  s.column_dimensions[col[0].column_letter].width=min(80,max(14,width+2))
 for i in range(2,s.max_row+1):s.row_dimensions[i].height=32 if s.title not in ('Market','Source data') else 26
w.save(P/'market-model.xlsx')
for n,r in zip(countries,rows):print(n,round(r[0]/1e9,2),round(r[0]*r[2]/100/1e9,2),round(r[1],2),round(r[3],2))
