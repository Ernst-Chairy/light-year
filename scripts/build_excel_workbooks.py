"""Deterministic, offline workbook pair for the same fictional Excel lesson.
No macros, external links, hidden solutions, or private records.
"""
from __future__ import annotations
import argparse, csv, io
from collections import Counter
from datetime import datetime
from pathlib import Path
import xlsxwriter
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT/'excel-src', ROOT/'learn/excel/files'
def rows(name):
    with (SRC/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))
orders, products = rows('orders.csv'), rows('products.csv')
keys = list(orders[0])
pkeys = list(products[0])
costs = {r['sku']: int(r['unit_cost_usd']) for r in products}
ids = Counter(r['order_id'] for r in orders)
assert len(costs) == len(products)
def val(r,k):
    return int(r[k]) if k in ('units','unit_price_usd','unit_cost_usd') else r[k]
selected, dispositions, seen, exceptions = [], [], {}, []
for i,r in enumerate(orders):
    if r['order_id'] in seen:
        # Only exact duplicates are resolved here. Conflicting IDs must be investigated.
        assert seen[r['order_id']] == r
        decision, reason = 'exclude', 'Exact duplicate / 完全重复'
    elif r['status'] != 'posted':
        decision, reason = 'exclude', 'Cancelled / 已取消'
    elif r['sku'] not in costs:
        decision, reason = 'exclude', 'Unknown SKU cost / 缺少成本'
    else:
        decision, reason = 'include', 'Posted + matched / 已入账且有成本'
        selected.append((i,r))
    seen[r['order_id']] = r
    dispositions.append((decision,reason))
    if decision=='exclude': exceptions.append((i,r,reason))
assert len(orders)==13 and len(selected)==10 and len(exceptions)==3
def measures(r):
    revenue=int(r['units'])*int(r['unit_price_usd'])
    cost=int(r['units'])*costs[r['sku']]
    return revenue,cost,revenue-cost
def group(month,region=None):
    a=[measures(r) for i,r in selected if r['month']==month and (not region or r['region']==region)]
    re,co,gr=(sum(t[k] for t in a) for k in range(3))
    return re,co,gr,gr/re
m1,m2=group('2026-11'),group('2026-12')
assert m1[:3]==(3480,2250,1230) and m2[:3]==(4580,3330,1250)

def workbook(reference):
    out=io.BytesIO()
    wb=xlsxwriter.Workbook(out,{'in_memory':True,'strings_to_formulas':False,'strings_to_urls':False})
    wb.set_properties({'title':'Light-Year: commercial Excel '+('reference' if reference else 'practice'),
                       'author':'Light-Year Learn','created':datetime(2026,12,30),
                       'comments':'Synthetic training case. No real company or personal data.'})
    wb.set_calc_mode('auto')
    navy='#182C45'; paper='#F0F5F9'; blue='#1D4E89'; slate='#31465B'; amber='#FFF0CA'
    title=wb.add_format({'bold':True,'font_size':18,'font_color':'#FFFFFF','bg_color':navy,'valign':'vcenter'})
    sub=wb.add_format({'bold':True,'font_color':navy,'bg_color':'#DCE8F3','text_wrap':True,'valign':'vcenter'})
    body=wb.add_format({'font_color':slate,'text_wrap':True,'valign':'top'})
    money=wb.add_format({'num_format':'#,##0.00','font_color':slate})
    percent=wb.add_format({'num_format':'0.00%','font_color':slate})
    num=wb.add_format({'num_format':'0','font_color':slate})
    input_=wb.add_format({'bg_color':amber,'font_color':blue,'num_format':'General'})
    input_money=wb.add_format({'bg_color':amber,'font_color':blue,'num_format':'#,##0.00'})
    input_pct=wb.add_format({'bg_color':amber,'font_color':blue,'num_format':'0.00%'})
    textfmt=wb.add_format({'num_format':'@','font_color':slate})
    pp=wb.add_format({'num_format':'0.00" pp"','font_color':slate})
    input_pp=wb.add_format({'num_format':'0.00" pp"','bg_color':amber,'font_color':blue})
    names=['Start','Raw','Products','Working','Exceptions','Sales','Summary','Regional check','Brief']
    sheets={n:wb.add_worksheet(n) for n in names}
    for ws in sheets.values():
        ws.hide_gridlines(2); ws.set_zoom(95); ws.set_tab_color(navy)
    def base(ws,caption,ncol):
        ws.merge_range(0,0,0,ncol-1,caption,title);ws.set_row(0,32)
        ws.freeze_panes(3,0)
    def tab(ws,caption,cols,data,table_name,widths):
        base(ws,caption,len(cols))
        for c,w in enumerate(widths): ws.set_column(c,c,w)
        ws.add_table(2,0,2+len(data),len(cols)-1,{'name':table_name,'style':'Table Style Medium 2',
                 'columns':[{'header':c} for c in cols],'data':data})
        for n,c in enumerate(cols):
            if c in ('month','order_id','sku','region','status'): ws.set_column(n,n,widths[n],textfmt)
        return 3
    start=sheets['Start'];start.set_column('A:A',28);start.set_column('B:D',37)
    start.merge_range('A1:D1','商业分析 Excel  |  '+('参考答案 / REFERENCE' if reference else '空白练习 / PRACTICE'),title);start.set_row(0,40)
    start.merge_range('A3:D3','虚构订单 · 美元 · 所有练习工作簿仅保存在自己的设备 / Fictional orders, USD, offline practice.',sub);start.set_row(2,34)
    guide=[
      ('1 · Raw / Products','原始数据与成本表均已导入。不要修改原始表；练习从空白导入时另建文件。 / Original input tables. Preserve these sheets; use a new file to practise importing.'),
      ('2 · Working','黄色单元格填公式与人工结论：COUNTIF 检查订单重复及商品匹配；用 INDEX/MATCH 或 XLOOKUP 查成本，未知成本保持 #N/A；比较整行后决定 include/exclude。 / Fill yellow cells with formulas and reviewed decisions. Compare whole duplicate rows, never replace unknown costs with zero.'),
      ('3 · Exceptions','逐条登记被排除的原始 Excel 行号、订单号、原因和下一步，不能只写“删除”。 / Log every excluded source row, order ID, reason and next action.'),
      ('4 · Sales','把已确认且唯一匹配的订单放入 SalesData，填成本、收入、商品成本、毛利和行毛利率公式。 / Transfer only confirmed matched rows, then compute unit cost, revenue, product cost, gross profit and row margin.'),
      ('5 · Summary','用 SUMIFS 汇总两个月；毛利率 = 汇总毛利 / 汇总收入。计算收入增长、毛利率百分点变化和预算差异。 / Aggregate with SUMIFS; divide totals for margin, then calculate growth, percentage-point change and budget variance.'),
      ('6 · Regional check','用双条件 SUMIFS 算区域月度结果。另建自己的 PivotTable（行=region，列=month，值=Sum revenue/gross）核对。区域表是独立公式对照，不是预建透视表。 / Build a real PivotTable yourself and reconcile this formula table.'),
      ('7 · Brief','自己写三句：发生了什么、证据支持什么、下一步核查什么。 / Write three sentences: what changed, evidence, next check.'),
      ('8 · Change test','改 Working 一笔已纳入订单的数量，在参考版 Sales 及汇总会随之重算；若改变样本的纳入范围，要手工重新审定并调整 Sales 行。本练习固定13条原始行。 / Change one included quantity. Reference formulas recalculate; changes in the selected population require manual review and reselection. The exercise has 13 fixed source rows.'),
      ('Check / 自查','先独立完成练习再单独下载参考版。参考版显示公式、预计算值和人工判定，非自动清洗工具；没有预建 PivotTable。 / Work independently before opening the separate reference. Cached values and manual dispositions are not an automatic cleaning system.'),
      ('Sources / 教程','https://learn.light-year.space/excel/cleaning/  ·  https://learn.light-year.space/excel/analysis/'),
    ]
    for i,(head,desc) in enumerate(guide,4):
        start.write(i,0,head,sub); start.merge_range(i,1,i,3,desc,body); start.set_row(i,63 if i in (5,9,11) else 50)
    start.freeze_panes(4,0)
    raw=sheets['Raw'];tab(raw,'原始订单 / Raw orders',keys,[[val(r,k) for k in keys] for r in orders],'RawOrders',[15,14,14,13,13,22,15])
    pr=sheets['Products'];tab(pr,'商品成本 / Product cost master',pkeys,[[val(r,k) for k in pkeys] for r in products],'Products',[14,21,22])
    w=sheets['Working'];wcols=keys+['duplicate_count','match_count','unit_cost_usd','decision','reason']
    wr=tab(w,'工作表 / Review every source row',wcols,[[val(r,k) for k in keys]+[None]*5 for r in orders],'WorkingData',[15,14,14,13,13,20,15,19,17,19,15,40])
    for i,r in enumerate(orders):
        row=wr+i; x=row+1
        if reference:
            w.write_formula(row,7,f'=COUNTIF($A$4:$A$16,A{x})',num,ids[r['order_id']])
            w.write_formula(row,8,f'=COUNTIF(Products!$A$4:$A$5,D{x})',num,int(r['sku'] in costs))
            w.write_formula(row,9,f'=IF(I{x}=1,INDEX(Products!$C$4:$C$5,MATCH(D{x},Products!$A$4:$A$5,0)),NA())',money,costs.get(r['sku'],'#N/A'))
            w.write(row,10,dispositions[i][0],body);w.write(row,11,dispositions[i][1],body)
        else:
            for c in range(7,12):w.write_blank(row,c,None,input_)
    if not reference: w.data_validation('K4:K16',{'validate':'list','source':['include','exclude'],'error_type':'stop'})
    ex=sheets['Exceptions'];tab(ex,'异常日志 / Exceptions',['Raw Excel row','order_id','reason','next action'],
        [[None]*4 for _ in range(3)],'ExclusionLog',[19,16,36,44])
    for idx,(i,r,why) in enumerate(exceptions):
        row=3+idx
        if reference:
            for c,value in enumerate((4+i,r['order_id'],why,'Keep one reviewed copy / 保留一条' if 'duplicate' in why else 'Verify cancellation / 核对取消' if 'Cancelled' in why else 'Ask for master cost / 补齐主数据')):
                ex.write(row,c,value,body if c>=2 else None)
            ex.set_row(row,32)
        else:
            for c in range(4):ex.write_blank(row,c,None,input_)
    s=sheets['Sales'];scols=keys+['unit_cost_usd','revenue_usd','cost_usd','gross_usd','gross_margin']
    tab(s,'已匹配样本 / Matched sales',scols,[[None]*len(scols) for _ in selected],'SalesData',[15,14,14,13,13,20,15,19,20,18,18,17])
    for idx,(i,r) in enumerate(selected):
        row=3+idx;x=row+1;source=4+i;re,co,gr=measures(r)
        if reference:
            for c,k in enumerate(keys):
                s.write_formula(row,c,f'=Working!{chr(65+c)}{source}',None,val(r,k))
            s.write_formula(row,7,f'=Working!J{source}',money,costs[r['sku']])
            for c,formula,cache,fmt in [(8,f'=E{x}*F{x}',re,money),(9,f'=E{x}*H{x}',co,money),(10,f'=I{x}-J{x}',gr,money),(11,f'=IF(I{x}=0,NA(),K{x}/I{x})',gr/re,percent)]:
                s.write_formula(row,c,formula,fmt,cache)
        else:
            for c in range(len(scols)):s.write_blank(row,c,None,input_pct if c==11 else input_money if c>=7 else input_)
    sm=sheets['Summary'];base(sm,'两期经营指标 / Two-month scorecard',5)
    sm.set_column('A:A',32);sm.set_column('B:E',20)
    sm.write_row('A3',['month','Revenue USD','Cost USD','Gross USD','Gross margin'],sub)
    for i,(m,stats) in enumerate(zip(('2026-11','2026-12'),(m1,m2)),3):
        x=i+1;sm.write(i,0,m,textfmt)
        formula=[f'=SUMIFS(Sales!$I$4:$I$13,Sales!$B$4:$B$13,A{x})',f'=SUMIFS(Sales!$J$4:$J$13,Sales!$B$4:$B$13,A{x})',f'=B{x}-C{x}',f'=IF(B{x}=0,NA(),D{x}/B{x})']
        for c,(formula_i,cache) in enumerate(zip(formula,stats),1):
            if reference:sm.write_formula(i,c,formula_i,percent if c==4 else money,cache)
            else:sm.write_blank(i,c,None,input_pct if c==4 else input_money)
    sm.write('A7','Budget / 十二月收入预算',sub);sm.write('B7',4700,money)
    kpis=[('Revenue growth / 营收增长','=B5/B4-1',m2[0]/m1[0]-1,percent,input_pct),
          ('Margin change / 毛利率变化','=100*(E5-E4)',100*(m2[3]-m1[3]),pp,input_pp),
          ('Budget variance / 预算差额','=B5-B7',m2[0]-4700,money,input_money),
          ('Attainment / 达成率','=B5/B7',m2[0]/4700,percent,input_pct),
          ('Matched rows / 纳入订单','=COUNTA(Sales!A4:A13)',len(selected),num,input_)]
    for i,(label,formula,cache,fmt,blank) in enumerate(kpis,7):
        sm.write(i,0,label,sub)
        if reference:sm.write_formula(i,1,formula,fmt,cache)
        else:sm.write_blank(i,1,None,blank)
    if reference:
        chart=wb.add_chart({'type':'column'})
        chart.add_series({'name':'Gross margin','categories':'=Summary!$A$4:$A$5','values':'=Summary!$E$4:$E$5',
                          'fill':{'color':'#5B8BA7'},'border':{'none':True},
                          'data_labels':{'value':True,'num_format':'0.00%'}})
        chart.set_y_axis({'min':0,'max':1,'num_format':'0%','major_unit':.2})
        chart.set_title({'name':'Weighted gross margin / 汇总毛利率'})
        chart.set_legend({'none':True});sm.insert_chart('D7',chart,{'x_scale':.85,'y_scale':.8})
    else:
        sm.merge_range('D7:E10','自己插入毛利率图，纵轴从 0% 开始。 / Insert a margin chart with a zero-based axis.',body)
    reg=sheets['Regional check'];base(reg,'地区核对 / Formula checks (not a PivotTable)',6)
    reg.set_column('A:B',17);reg.set_column('C:F',20)
    reg.write_row('A3',['month','region','Revenue USD','Cost USD','Gross USD','Gross margin'],sub)
    for i,(m,g) in enumerate((m,g) for m in ('2026-11','2026-12') for g in ('SEA','Europe','LatAm')):
        row=3+i;x=row+1;reg.write_row(row,0,[m,g],textfmt)
        stats=group(m,g)
        fs=[f'=SUMIFS(Sales!$I$4:$I$13,Sales!$B$4:$B$13,A{x},Sales!$C$4:$C$13,B{x})',f'=SUMIFS(Sales!$J$4:$J$13,Sales!$B$4:$B$13,A{x},Sales!$C$4:$C$13,B{x})',f'=C{x}-D{x}',f'=IF(C{x}=0,NA(),E{x}/C{x})']
        for c,(formula,cache) in enumerate(zip(fs,stats),2):
            if reference:reg.write_formula(row,c,formula,percent if c==5 else money,cache)
            else:reg.write_blank(row,c,None,input_pct if c==5 else input_money)
    reg.merge_range('A12:F13','再建一个新的 PivotTable 从 SalesData 取数，确认按 Sum 汇总而非 Count，逐月/地区核对以上表。 / Insert a real PivotTable from SalesData and reconcile each month and region; use Sum, not Count.',body)
    brief=sheets['Brief'];brief.set_column('A:A',25);brief.set_column('B:D',34)
    brief.merge_range('A1:D1','经营简报 / Your commercial briefing',title);brief.set_row(0,35)
    btexts=[('What changed / 变化','Across matched orders, December revenue increased from $3,480 to $4,580, while gross profit rose only $20. / 已匹配样本中，十二月营收上升1,100美元，毛利仅增加20美元。'),
            ('Evidence / 证据','Weighted margin fell from 35.34% to 27.29%; revenue missed the fictional target by $120. / 毛利率下降约8.05个百分点，营收比假设预算少120美元。'),
            ('Next check / 下一步','Review the P2 mix and prices, and obtain the missing P9 unit cost before making broader claims. / 核查P2销售结构与定价，并补齐P9成本，再判断整体业务。')]
    for i,(h,v) in enumerate(btexts,3):
        brief.write(i,0,h,sub);brief.merge_range(i,1,i,3,v if reference else '',body if reference else input_);brief.set_row(i,68)
    brief.merge_range('A8:D9','范围：虚构订单、已匹配样本、仅商品成本，非净利润。 / Scope: fictional matched orders, product cost only, not net profit.',body)
    wb.close()
    return out.getvalue()

def verify(data,reference):
    # Open the archive with an independent XLSX reader; inspect formula vs cached views.
    f=load_workbook(io.BytesIO(data),data_only=False)
    v=load_workbook(io.BytesIO(data),data_only=True)
    assert f.sheetnames==['Start','Raw','Products','Working','Exceptions','Sales','Summary','Regional check','Brief']
    assert [tuple(v['Raw'].cell(i,c).value for c in range(1,8)) for i in range(4,17)]==[tuple(val(r,k) for k in keys) for r in orders]
    assert [tuple(v['Products'].cell(i,c).value for c in range(1,4)) for i in range(4,6)]==[tuple(val(r,k) for k in pkeys) for r in products]
    assert not f._external_links and all(ws.sheet_state=='visible' for ws in f)
    if reference:
        assert f['Working']['H10'].value.startswith('=COUNTIF(') and v['Working']['H10'].value==2
        assert v['Working']['J15'].value=='#N/A' and f['Working']['J15'].value.endswith('NA())')
        assert [v['Exceptions'].cell(i,2).value for i in range(4,7)]==['O-007','O-011','O-012']
        for i,expected in zip((4,5),(m1,m2)):
            for c,val_ in enumerate(expected,2):
                assert abs(v['Summary'].cell(i,c).value-val_)<1e-8
                assert f['Summary'].cell(i,c).data_type=='f'
        assert v['Summary']['B10'].value==-120 and v['Summary']['B12'].value==10
        assert sum(v['Regional check'].cell(i,3).value for i in range(7,10))==4580
        assert len(f['Summary']._charts)==1
    else:
        for sheet,range_ in [('Working','H4:L16'),('Exceptions','A4:D6'),('Sales','A4:L13'),('Summary','B4:E5'),('Regional check','C4:F9')]:
            assert all(c.value is None for row in f[sheet][range_] for c in row),sheet
        assert not any(c.data_type=='f' for ws in f for row in ws for c in row)
        assert not f['Summary']._charts
    f.close();v.close()

def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    for filename,ref in [('commercial-excel-practice.xlsx',False),('commercial-excel-reference.xlsx',True)]:
        data=workbook(ref);verify(data,ref)
        dest=OUT/filename
        if args.check:assert dest.read_bytes()==data,filename
        else:dest.write_bytes(data)
        print(filename,len(data),'bytes: validated original data, '+('formula caches and chart' if ref else 'blank exercise fields'))
if __name__=='__main__':main()
