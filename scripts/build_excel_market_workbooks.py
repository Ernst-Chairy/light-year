"""Build the separate real-data Excel exercise pair; never alter original workbooks."""
from __future__ import annotations
import argparse, io, math, zipfile
from datetime import datetime
import xlsxwriter
from openpyxl import load_workbook
from excel_market_data import *

OUT=ROOT/'learn/excel/files'
SHEETS=['Start','Raw','Audit','Lookups','Compare','Brief']
def workbook(reference):
    o=io.BytesIO()
    wb=xlsxwriter.Workbook(o,{'in_memory':True,'strings_to_formulas':False,'strings_to_urls':False})
    wb.set_properties({'title':'Light-Year: WDI market screen '+('Reference' if reference else 'Practice'),'author':'Light-Year Learn','created':datetime(2027,1,2),'comments':'Public WDI historical snapshot, offline. No company customer data.'})
    wb.set_calc_mode('auto')
    navy='#20344F';blue='#1A4F80'
    title=wb.add_format({'bold':True,'font_size':17,'font_color':'#FFFFFF','bg_color':navy,'valign':'vcenter'})
    head=wb.add_format({'bold':True,'font_color':navy,'bg_color':'#DEEAF5','text_wrap':True,'valign':'vcenter'})
    text=wb.add_format({'font_color':'#263B52','valign':'top','text_wrap':True})
    raw_num=wb.add_format({'num_format':'0.###############','font_color':'#263B52'})
    num=wb.add_format({'num_format':'#,##0.00','font_color':'#263B52'})
    integer=wb.add_format({'num_format':'0','font_color':'#263B52'})
    pct=wb.add_format({'num_format':'0.00%','font_color':'#263B52'})
    def inp(fmt='General'):return wb.add_format({'bg_color':'#FFF0CA','font_color':blue,'num_format':fmt,'text_wrap':True,'valign':'top'})
    blank=inp();blank_num=inp('#,##0.00');blank_pct=inp('0.00%')
    ss={n:wb.add_worksheet(n) for n in SHEETS}
    for w in ss.values():w.hide_gridlines(2);w.set_zoom(95);w.set_tab_color(navy)
    def top(w,s,headers,widths):
        w.merge_range(0,0,0,len(headers)-1,s,title);w.set_row(0,32);w.set_row(2,32)
        for c,(header,width) in enumerate(zip(headers,widths)):w.write(2,c,header,head);w.set_column(c,c,width)
        w.freeze_panes(3,0)
    def answer(w,row,col,formula,cache,fmt=num,input_fmt=blank_num):
        if reference:w.write_formula(row,col,formula,fmt,'#N/A' if cache is None else float(cache) if isinstance(cache,D) else cache)
        else:w.write_blank(row,col,None,input_fmt)
    # Directions and audit outputs: the learner works Audit before returning to these summaries.
    start=ss['Start'];top(start,'东南亚市场筛选 | Southeast Asia market screen · '+('REFERENCE' if reference else 'PRACTICE'),['Coverage / 覆盖','Value / 数值','Instructions / 说明','Source / 来源'],[34,18,63,34])
    for row,(label,f,v) in enumerate(zip(['Source rows / 原始记录','Rows with unique keys / 唯一键行数','Numeric observed / 有效数值','Missing / 数值缺失'],SUMMARY_FORMULAS,SUMMARY_VALUES),3):
        start.write(row,0,label,text);answer(start,row,1,f,v,integer,blank);start.set_row(row,26)
    start.merge_range('C4:D7','先做 Audit，再填 B4:B7；只在唯一键行数等于原始记录总数时才可以把剩余值计为缺失。 / Complete Audit before B4:B7; interpret remaining values as missing only when all source rows have unique keys. Raw and Audit rows stay aligned; do not insert or remove rows.',text)
    guide=[
      ('T1 · Raw / Audit','720固定行，Country ISO3+year+indicator 为唯一键。Audit A:C 是预填的原始键引用；D 用 COUNTIFS 核对，E 用 ISNUMBER 区分有效数字和空格；向下填满到723，再返回StartB4:B7。 / Fill Audit D:E to row 723, then Start B4:B7. Audit A:C are prefilled source-key references.'),
      ('T2 · Lookups','20个同口径查询键预填，D检查唯一匹配，E对Numeric flag多条件SUMIFS，F只有D=E=1才SUMIFS取值，否则NA()。 / Enter D:F and fill all 20 single-key lookups; never substitute 0 for missing data.'),
      ('T3 · Compare','每国四个Lookups结果保持顺序。B:C将2021/2025实际制造业增加值换算十亿美元；D用四个年度间隔算复合增长；E:F将2024/2025港口吞吐换算百万TEU。 / Use the fixed lookup rows, five countries, four annual intervals, and common units. Don’t sort the formula scaffold.'),
      ('T4 · Missing / stress test','在另存副本中将某Lookups年改为2020（真实有记录）或2026（快照范围外），观察guard；恢复。将Raw副本一条匹配数值改为0（观察值）或清空（缺失），确认D不变，E及F有别，再恢复。 / Save a separate copy, try out-of-range and observed/blank/zero inputs; restore afterwards. Do not modify original source.'),
      ('T5 · Brief','在最后一页写三句：用同年同单位实际数据支持一个访谈假设，说明不能推断什么，以及下一条真正要取的证据。 / Write a hypothesis, limitation and next evidence check.'),
      ('Source / 源','World Bank World Development Indicators; snapshot retrieved 2027-01-01, database updated 2026-12-16. Nine indicators, five economies, years 2010–2025 inclusive. Raw sheet embeds the original full published snapshot. Full precision may reflect Excel numeric storage; values are not rounded before calculation.'),
      ('Coverage / 口径','Manufacturing: constant 2015 US$, real levels; container port traffic: TEU, not demand for your product or available capacity. All 2025 port values missing in this snapshot.'),
      ('Workbook / 工作簿','Formula grids are editable; no macros, external workbook links or data connections. Set Excel calculation mode Automatic. Currency and TEU are shown separately. Desktop Excel execution has not been performed by the publisher. / 无宏、外链工作簿、外部数据连接；使用自动重算。'),
      ('Public CSV / 原始CSV',SOURCE_URL),('Raw SHA256',SHA),
      ('WDI manufacturing',f'https://data.worldbank.org/indicator/{MANF}'),('WDI port traffic',f'https://data.worldbank.org/indicator/{PORT}')]
    for i,(label,desc) in enumerate(guide,8):
        start.write(i,0,label,head);start.merge_range(i,1,i,3,desc,text);start.set_row(i,49 if i<16 else 31)
    raw=ss['Raw'];top(raw,'World Bank WDI | unmodified source rows',FIELDS,[12,18,11,26,48,24,26,19,19,20,85])
    raw.autofilter(2,0,LAST-1,len(FIELDS)-1)
    for row,r in enumerate(ROWS,3):
        for col,k in enumerate(FIELDS):
            v=raw_value(r,k)
            if v is None:raw.write_blank(row,col,None,raw_num if k=='value' else text)
            else:raw.write(row,col,v,raw_num if k=='value' else integer if k=='year' else text)
    aud=ss['Audit'];top(aud,'T1 | Grain and coverage / 唯一键与缺失',['ISO3','Year','Indicator','Exact key count','Numeric flag (1/0)'],[15,12,27,24,24])
    for row,r in enumerate(ROWS,3):
        x=row+1;c,y,i=KEY(r);f=audit_formulas(x)
        for j,(v,form) in enumerate(zip((c,y,i),f[:3])):aud.write_formula(row,j,form,integer if j==1 else text,v)
        answer(aud,row,3,f[3],1,integer,blank);answer(aud,row,4,f[4],int(NUMERIC(r) is not None),integer,blank)
    look=ss['Lookups'];top(look,'T2 | guarded multi-criteria retrieval / 多条件取数',['ISO3','Year','Indicator','Key count','Numeric count','Source value'],[15,12,30,18,20,26])
    for row,key in enumerate(LOOKUP_KEYS,3):
        c,y,i=key;look.write_row(row,0,[c,y,i]);v=VALUES[key]
        f=lookup_formulas(row+1)
        for j,(form,cache) in enumerate(zip(f,(1,int(v is not None),v)),3):answer(look,row,j,form,cache,integer if j<5 else raw_num,blank if j<5 else blank_num)
    cmp=ss['Compare'];top(cmp,'T3 | Comparable evidence / 可比指标',['ISO3','2021 manufacturing USD bn (2015)','2025 manufacturing USD bn (2015)','2021–25 CAGR','2024 port million TEU','2025 port million TEU'],[14,29,29,20,26,26])
    for row,c in enumerate(COUNTRIES,3):
        cmp.write(row,0,c,text)
        for j,(f,v) in enumerate(zip(comparison_formulas(row+1),COMPARISONS[c]),1):answer(cmp,row,j,f,v,pct if j==3 else num,blank_pct if j==3 else blank_num)
    cmp.merge_range('A11:F12','2025 ports: #N/A = no numeric observation, not zero throughput. Quantities are separate axes; never combine manufacturing dollars, CAGR and TEU into an arbitrary ranking. / 2025港口缺失用#N/A表示；不同量纲不能任意加权成排名。',text)
    if reference:
        for idx,(column,caption,units) in enumerate((('C','2025 manufacturing value added','constant 2015 USD bn'),('E','2024 container port traffic','million TEU'))):
            chart=wb.add_chart({'type':'column'});chart.add_series({'name':caption,'categories':'=Compare!$A$4:$A$8','values':f'=Compare!${column}$4:${column}$8','fill':{'color':'#5780A3'},'border':{'none':True}});chart.set_y_axis({'min':0,'name':units});chart.set_title({'name':caption});chart.set_legend({'none':True});cmp.insert_chart('A15' if idx==0 else 'D15',chart,{'x_scale':.8,'y_scale':.75})
    else:cmp.merge_range('A15:F16','Optional: add separate zero-based column charts for manufacturing and port traffic; use different axes and explicit years. / 可另建两张独立零基准柱状图。',text)
    brief=ss['Brief'];top(brief,'T5 | Management brief / 经营简报',['Prompt / 提示','Response / 回答','Evidence / 证据'],[32,52,46])
    prompts=[
      ('Evidence / 证据','Malaysia: 2025 manufacturing value added 102.26bn constant 2015 USD, 2021–25 CAGR 4.36%; 2024 port traffic 30.66m TEU, highest among these five. / 马来西亚实际制造业增加值102.26十亿2015年不变美元，复合增速4.36%；2024港口吞吐30.66百万TEU，在五国中最高。'),
      ('Hypothesis / 假设','Explore Malaysia as a potential regional logistics and distribution interview direction; Indonesia offers a larger manufacturing base, Viet Nam faster real manufacturing growth. / 可把马来西亚区域物流与分销作为访谈方向；印尼制造基础规模更大，越南实际增长更快。'),
      ('Limitation / 局限','These aggregate figures do not identify product demand, shipping rates, available capacity or profitable entry. All 2025 port observations are missing. / 宏观数据不能证明具体产品需求、运价、剩余运力或盈利；2025港口数据全部缺失。'),
      ('Next check / 下一步','Compare product-level HS imports, customer sectors, landed costs, service capacity, delivery timing and payment risk; obtain comparable port/service evidence from operators. / 补充具体HS进口、客户行业、到岸成本、服务能力、交付与回款风险，并向运营商核实可比港口和服务证据。')]
    for row,(label,answer_) in enumerate(prompts,3):
        brief.write(row,0,label,head);brief.merge_range(row,1,row,2,answer_ if reference else '',text if reference else blank);brief.set_row(row,74)
    wb.close();return o.getvalue()

def close(a,b):
    return isinstance(a,(int,float)) and math.isclose(a,float(b),rel_tol=1e-13,abs_tol=1e-10)
def verify(data,ref):
    f=load_workbook(io.BytesIO(data),data_only=False);v=load_workbook(io.BytesIO(data),data_only=True)
    assert f.sheetnames==SHEETS and not f._external_links and all(ws.sheet_state=='visible' for ws in f)
    assert f.calculation.calcMode in (None,'auto') and f.calculation.fullCalcOnLoad
    with zipfile.ZipFile(io.BytesIO(data)) as z:assert not any('vbaProject' in n or 'externalLink' in n or 'connections.xml' in n for n in z.namelist())
    for row,r in enumerate(ROWS,FIRST):
        for col,k in enumerate(FIELDS,1):
            x=v['Raw'].cell(row,col).value;expected=raw_value(r,k)
            assert (close(x,expected) if isinstance(expected,(int,float)) else x==expected),(row,k,x,expected)
        for col,(form,cache) in enumerate(zip(audit_formulas(row),(*KEY(r),1,int(NUMERIC(r) is not None))),1):
            cell=f['Audit'].cell(row,col);value=v['Audit'].cell(row,col).value
            if ref or col<=3:assert cell.value==form and value==cache,(row,col,cell.value,value,cache)
            else:assert cell.value is None
    def check(sheet,row,col,formula,expected):
        cell=f[sheet].cell(row,col);cached=v[sheet].cell(row,col).value
        if ref:
            assert cell.value==formula and (cached=='#N/A' if expected is None else close(cached,expected)),(sheet,row,col,cell.value,cached,expected)
        else:assert cell.value is None,(sheet,row,col,cell.value)
    for row,(formula,value) in enumerate(zip(SUMMARY_FORMULAS,SUMMARY_VALUES),FIRST):check('Start',row,2,formula,value)
    for row,key in enumerate(LOOKUP_KEYS,FIRST):
        assert tuple(v['Lookups'].cell(row,j).value for j in (1,2,3))==key
        expected=VALUES[key]
        for col,(formula,val) in enumerate(zip(lookup_formulas(row),(1,int(expected is not None),expected)),4):check('Lookups',row,col,formula,val)
    for row,c in enumerate(COUNTRIES,FIRST):
        for col,(formula,val) in enumerate(zip(comparison_formulas(row),COMPARISONS[c]),2):check('Compare',row,col,formula,val)
    assert len(f['Compare']._charts)==(2 if ref else 0)
    assert all((f['Brief'].cell(r,2).value is not None)==ref for r in range(4,8))
    f.close();v.close()

def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    verify_source()
    for name,ref in [('market-excel-practice.xlsx',False),('market-excel-reference.xlsx',True)]:
        data=workbook(ref);verify(data,ref);path=OUT/name
        if args.check:assert path.read_bytes()==data,name
        else:path.write_bytes(data)
        print(name,len(data),'bytes: 720 raw keys, 713 numbers; '+('exact formulas, cached independent values, 5 missing port cells' if ref else 'answer ranges blank, given key references only'))
if __name__=='__main__':main()
