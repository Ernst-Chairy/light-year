"""Reproduce the country-month aggregates from the original UCI workbook.
Usage: python analyze.py "/path/Online Retail.xlsx"; outputs beside script.
Dependencies: pandas==2.2.3, openpyxl==3.1.5, xlsxwriter>=3.2.
Source workbook remains local; only country-month tables without identifiers are published.
"""
import sys, hashlib, json, re, sqlite3
from pathlib import Path
import pandas as pd
import numpy as np
import xlsxwriter
P=Path(__file__).resolve().parent
src=Path(sys.argv[1])
x=pd.read_excel(src)
assert len(x)==541909 and list(x.columns)==['InvoiceNo','StockCode','Description','Quantity','InvoiceDate','UnitPrice','CustomerID','Country']
audit={"raw_rows":len(x),"missing_customer_id":int(x.CustomerID.isna().sum()),"missing_description":int(x.Description.isna().sum()),"exact_duplicates":int(x.duplicated().sum()),"source_sha256":hashlib.sha256(src.read_bytes()).hexdigest(),"start":str(x.InvoiceDate.min()),"end":str(x.InvoiceDate.max())}
# Order-sensitive exclusions: each row is assigned exactly once.
x=x.drop_duplicates().copy()
x["month"]=x.InvoiceDate.dt.strftime("%Y-%m")
x["segment"]=np.where(x.Country.eq('United Kingdom'),'UK',np.where(x.Country.isin(['Unspecified','European Community']),'Other / unclassified','Overseas'))
x["cancel"]=x.InvoiceNo.astype(str).str.upper().str.startswith('C')
valid_code=x.StockCode.astype(str).str.fullmatch(r'\d{5}[A-Za-z]*')
direction=(~x.cancel & (x.Quantity>0)) | (x.cancel & (x.Quantity<0))
positive=x.UnitPrice.gt(0)
x['reason']=np.select([~valid_code,~positive,~direction],['nonstandard_stock_code','nonpositive_price','direction_mismatch'],default='accepted')
audit["sequential_exclusions"]={str(k):int(v) for k,v in x.reason.value_counts().items()}
# Round absolute value to pennies per line, half up (unit prices may have 3 decimals).
x["pence"]=np.floor(np.abs(x.Quantity*x.UnitPrice)*100+0.50000001).astype('int64')
accepted=x[x.reason.eq('accepted')].copy()
accepted["sales_pence"]=np.where(~accepted.cancel,accepted.pence,0)
accepted["cancels_pence"]=np.where(accepted.cancel,accepted.pence,0)
accepted["positive_invoice"]=accepted.InvoiceNo.where(~accepted.cancel)
accepted["cancel_invoice"]=accepted.InvoiceNo.where(accepted.cancel)
assert accepted.groupby("InvoiceNo").Country.nunique().max()==1
assert accepted.groupby("InvoiceNo").month.nunique().max()==1
g=accepted.groupby(["month","Country","segment"],as_index=False).agg(sales_pence=("sales_pence","sum"),cancels_pence=("cancels_pence","sum"),positive_invoices=("positive_invoice","nunique"),cancel_invoices=("cancel_invoice","nunique"),line_count=("Quantity","size"))
g["net_pence"]=g.sales_pence-g.cancels_pence
g.columns=['month','country','segment','sales_pence','cancels_pence','positive_invoices','cancel_invoices','line_count','net_pence']
assert len(x)+audit['exact_duplicates']==audit['raw_rows']
assert g.line_count.sum()==len(accepted)
assert g.net_pence.sum()==accepted.sales_pence.sum()-accepted.cancels_pence.sum()
audit["accepted_rows"]=len(accepted)
# 2010-12 to 2011-11 are complete months, 2011-12 first nine days is omitted from comparable KPI.
full=g[g.month<'2011-12'].copy()
assert full.month.nunique()==12
g.to_csv(P/'country-month.csv',index=False)
monthly=full.groupby('month')[['sales_pence','cancels_pence','net_pence','positive_invoices','cancel_invoices']].sum().reset_index()
seg=full.groupby('segment')[['sales_pence','cancels_pence','net_pence','positive_invoices','cancel_invoices']].sum().reset_index()
country=full[full.segment.eq('Overseas')].groupby('country')[['sales_pence','cancels_pence','net_pence','positive_invoices','cancel_invoices']].sum().sort_values('net_pence',ascending=False).reset_index()
total=int(full.net_pence.sum())
summary={"actual_months":"2010-12 to 2011-11","total_sales_pence":int(full.sales_pence.sum()),"total_cancels_pence":int(full.cancels_pence.sum()),"total_net_pence":total,"positive_invoices":int(full.positive_invoices.sum()),"cancel_invoices":int(full.cancel_invoices.sum()),"segment":seg.to_dict('records'),"monthly":monthly.to_dict('records'),"overseas_country":country.to_dict('records'),"audit":audit}
(P/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
# SQL cross-check on the exact published aggregate; integer pence preserves reconciliation.
db=sqlite3.connect(':memory:');g.to_sql('country_month',db,index=False)
assert db.execute("SELECT SUM(sales_pence-cancels_pence) FROM country_month WHERE month < '2011-12'").fetchone()[0]==total
# Excel workbook is deliberately aggregate-only. Formula result caches are written for non-Excel viewers.
w=xlsxwriter.Workbook(P/'business-performance.xlsx')
w.set_properties({'title':'Cross-border business performance | UCI Online Retail','comments':'Public aggregate data, no customer identifiers.'})
h=w.add_format({'bold':True,'bg_color':'#123353','font_color':'white','text_wrap':True})
m=w.add_format({'num_format':'£#,##0.00;[Red](£#,##0.00)'})
num=w.add_format({'num_format':'#,##0'})
pct=w.add_format({'num_format':'0.00%'})
s=w.add_worksheet('Readme');s.set_column('A:A',25);s.set_column('B:B',110)
for i,(a,b) in enumerate([('Source','Chen, D. (2015), Online Retail, UCI Machine Learning Repository, https://doi.org/10.24432/C5BW33'),('License','CC BY 4.0, https://creativecommons.org/licenses/by/4.0/'),('Period','2010-12-01 to 2011-12-09; KPI excludes partial December 2011.'),('Scope','Paid candidate merchandise: standard stock code; invoice positive sale or C-prefixed negative cancellation; excludes adjustments/fees/nonstandard codes; not accounting revenue or actual shipment.'),('Country','Customer location, not delivery; Unspecified and European Community remain separate.'),('Amounts','Integer pence; round absolute line value half-up; net = sales - C-cancellations.'),('Invoices','Distinct by invoice no within country-month; country/month uniqueness checked; cancellations not matched to sales cohort.'),('Limitations','Source does not contain costs, actual budgets, margins or shipment confirmation.'),('Reproduce','Download source XLSX from UCI, run analyze.py; see queries.sql and country-month.csv.'),('Duplicate policy','Exact rows dropped as a pragmatic assumption; no line ID; missing customer ID retained.')]):
 s.write(i,0,a,h);s.write(i,1,b)
s=w.add_worksheet('Country month');s.freeze_panes(1,3);s.set_column('A:A',13);s.set_column('B:C',24);s.set_column('D:I',17)
s.write_row(0,0,list(g.columns),h)
for i,row in enumerate(g.itertuples(index=False,name=None),1):
 s.write_row(i,0,row[:-1])
 s.write_formula(i,8,f'=D{i+1}-E{i+1}',num,row[-1])
s.autofilter(0,0,len(g),8)
s=w.add_worksheet('Summary');s.set_column('A:A',24);s.set_column('B:G',18);s.write_row(0,0,['Segment','Sales GBP','Cancel GBP','Net GBP','Positive invoices','Cancellation / sales','Share net'],h)
last=len(g)+1
for i,r in enumerate(seg.to_dict('records'),1):
 n=i+1;s.write(i,0,r['segment'])
 for c,key,col in [(1,'sales_pence','D'),(2,'cancels_pence','E'),(4,'positive_invoices','F')]:
  v=r[key]/100 if c!=4 else r[key]; div='/100' if c!=4 else ''
  s.write_formula(i,c,f'=SUMIFS(\'Country month\'!${col}$2:${col}${last},\'Country month\'!$C$2:$C${last},A{n},\'Country month\'!$A$2:$A${last},"<>2011-12"){div}',m if c!=4 else num,v)
 s.write_formula(i,3,f'=B{n}-C{n}',m,r['net_pence']/100)
 s.write_formula(i,5,f'=IFERROR(C{n}/B{n},0)',pct,r['cancels_pence']/r['sales_pence'])
 s.write_formula(i,6,f'=IFERROR(D{n}/SUM($D$2:$D$4),0)',pct,r['net_pence']/total)
s.write(5,0,'TOTAL',h)
for col,key in [(1,'sales_pence'),(2,'cancels_pence'),(3,'net_pence'),(4,'positive_invoices')]:
 L=chr(65+col);s.write_formula(5,col,f'=SUM({L}2:{L}4)',num if col==4 else m,int(full[key].sum())/(1 if col==4 else 100))
s=w.add_worksheet('Monthly');s.set_column('A:A',14);s.set_column('B:E',18);s.write_row(0,0,['Month','Sales GBP','Cancel GBP','Net GBP','Positive invoices'],h)
for i,r in enumerate(monthly.to_dict('records'),1):
 n=i+1;s.write(i,0,r['month'])
 for c,key,col in [(1,'sales_pence','D'),(2,'cancels_pence','E'),(4,'positive_invoices','F')]:
  div='/100' if c!=4 else ''
  s.write_formula(i,c,f'=SUMIF(\'Country month\'!$A$2:$A${last},A{n},\'Country month\'!${col}$2:${col}${last}){div}',m if c!=4 else num,r[key]/(1 if c==4 else 100))
 s.write_formula(i,3,f'=B{n}-C{n}',m,r['net_pence']/100)
chart=w.add_chart({'type':'line'});chart.add_series({'name':'Net invoice GBP','categories':['Monthly',1,0,12,0],'values':['Monthly',1,3,12,3]});chart.set_title({'name':'Complete-month net invoice value'});s.insert_chart('G2',chart)
s=w.add_worksheet('Audit');s.set_column('A:A',34);s.set_column('B:B',24);s.write_row(0,0,['Cleaning step','Rows'],h)
for i,(k,v) in enumerate([("Raw rows",audit['raw_rows']),("Exact duplicates dropped",audit['exact_duplicates']),*sorted(audit['sequential_exclusions'].items())],1):
 s.write(i,0,k);s.write(i,1,v,num)
w.close()
print(json.dumps(summary,ensure_ascii=False))
