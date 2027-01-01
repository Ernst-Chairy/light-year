"""Deterministic editable public evidence-ledger workbooks; no external data connections."""
from datetime import datetime,date
from pathlib import Path
import argparse,io,zipfile
import xlsxwriter
from openpyxl import load_workbook
from pm_evidence_data import *

OUT=ROOT/'learn/project-management/files'
SHEETS=['Start','Ledger','Evidence','Change','Memo']
def excel_date(d):return (d-date(1899,12,30)).days
def dt(s):return datetime.fromisoformat(s)
def workbook(reference):
    output=io.BytesIO()
    wb=xlsxwriter.Workbook(output,{'in_memory':True,'strings_to_formulas':False,'strings_to_urls':False})
    wb.set_properties({'title':'Light-Year PM evidence '+('Reference' if reference else 'Practice'),'author':'Light-Year Learn','created':datetime(2027,1,2),'comments':'Existing public project disclosures, end-of-day 2026-12-31 learning cutoff.'})
    wb.set_calc_mode('auto')
    navy='#20344F';blue='#1A4F80'
    title=wb.add_format({'bold':True,'font_size':17,'font_color':'#FFFFFF','bg_color':navy,'valign':'vcenter'})
    head=wb.add_format({'bold':True,'font_color':navy,'bg_color':'#DEEAF5','text_wrap':True,'valign':'vcenter'})
    txt=wb.add_format({'font_color':'#263B52','valign':'top','text_wrap':True})
    integer=wb.add_format({'num_format':'0','font_color':'#263B52'})
    dat=wb.add_format({'num_format':'yyyy-mm-dd','font_color':'#263B52'})
    cutoff_fmt=wb.add_format({'num_format':'yyyy-mm-dd','font_color':blue,'bg_color':'#FFF0CA'})
    blank=wb.add_format({'bg_color':'#FFF0CA','font_color':blue,'text_wrap':True,'valign':'top'})
    ss={n:wb.add_worksheet(n) for n in SHEETS}
    for w in ss.values():w.hide_gridlines(2);w.set_zoom(95);w.set_tab_color(navy)
    def top(w,s,headers,widths):
        w.merge_range(0,0,0,len(headers)-1,s,title);w.set_row(0,32);w.set_row(2,32)
        for c,(header,width) in enumerate(zip(headers,widths)):w.write(2,c,header,head);w.set_column(c,c,width)
        w.freeze_panes(3,0)
    def ans(w,row,col,f,v,fmt=integer):
        if reference:w.write_formula(row,col,f,fmt,v)
        else:w.write_blank(row,col,None,blank)
    st=ss['Start'];top(st,'项目证据控制 | Project evidence control · '+('REFERENCE' if reference else 'PRACTICE'),['Control category / 分类','Value / 数量','Instructions / 说明','Scope / 范围'],[34,18,65,32])
    st.write('A4','Cutoff / 截止日 (EOD)',head);st.write_datetime('B4',datetime.combine(CUTOFF,datetime.min.time()),cutoff_fmt)
    st.merge_range('C4:D5','Existing public research dated 2027-01-01 UTC; practice cutoff is end of 2026-12-31. Not newly researched. 15 milestone records, 40 evidence rows. / 原公开研究日期2027-01-01 UTC；本练习以2026-12-31日末为截止。15条里程碑，40行证据，不代表项目数量。',txt)
    for row,(label,f,v) in enumerate(summary_formulas(),6):
        st.write(row,0,label,head);ans(st,row,1,f,v)
    st.merge_range('C7:D13','Coverage counts are records, never a project completion rate. Prior target records preserve the earlier announcement and do not claim approval, replacement or actual delivery. An ended target is an evidence gap, not proof of lateness. / 这些是记录数量，不算完工率；早期目标保留历史计划，并不自动意味着获批修改或已交付。已结束目标窗表示证据缺口，不判定延期。',txt)
    guide=[
      ('T1 · Ledger / Evidence','Ledger A:G contains the original milestone snapshot (dates converted to Excel dates); Evidence retains 40 original disclosure rows, values, publication dates and source URLs. H counts rows matching source ID, I counts eligible rows by publication date. The count is not the number of independent sources. / A:G为原始快照（日期转Excel日期）；证据表保留40行原始资料。H、I分别核对来源ID与截止日期。'),
      ('T2 · Classification / 状态','J compares the whole date window to Start B4; end≤cutoff = ended, start>cutoff = future, otherwise open. K uses reported vs announced status plus evidence and dates. Fill H:K down to row 18, then B7:B13 here. / 窗口结束日≤截止日算结束；开始日>截止日算未来，否则开放。结合证据及原披露状态填写H:K。'),
      ('T3 · Change / 变更','In Change, B:E are source-linked scaffolding. Compute F:H from the two quarter starts; a two-label earlier target does not establish actual acceleration, approved baseline, or delay. Write facts, unknowns and required checks. / 变更表B:E是原始关联；计算F:H，只比较目标季度标签。'),
      ('T4 · Cutoff / 截止测试','In a copy, change Start B4 to 2027-01-01, then 2027-06-30. The DHL Phase 1 future target becomes open, then ended without actual-completion evidence. Restore original cutoff and preserve the source. / 另存副本更改截止日期，观察DHL一期状态变化，恢复原截止日。'),
      ('T5 · Memo / 简报','Write three or four concise escalation points: what the source actually reports, what remains unknown, what evidence to ask for and proposed review action. Do not claim project access, authority, verified costs or actual throughput. / 写清事实、缺口、需索取证据和建议动作，不虚构真实项目职责、预算或实际吞吐。'),
      ('Sources / 资料',SOURCE_URL+MILES_FILE+' | '+SOURCE_URL+EVID_FILE),
      ('Milestones SHA256',MILES_SHA),('Evidence SHA256',EVID_SHA),
      ('Workbook / 说明','No macros, external workbook links, remote connections or personal records. Use automatic recalculation. Practice has blank answer cells; reference has editable formulas with independent cached checks. Native desktop Excel execution has not been performed. / 无宏、外部连接与个人数据；开启自动重算。未在原生桌面Excel执行。')]
    for row,(label,desc) in enumerate(guide,15):
        st.write(row,0,label,head);st.merge_range(row,1,row,3,desc,txt);st.set_row(row,57 if row<20 else 36)
    led=ss['Ledger'];top(led,'T1–2 | source-linked milestone ledger / 证据里程碑台账',MFIELDS+['Evidence rows','Eligible rows','Window at cutoff','Control status'],[26,12,33,27,16,16,64,19,19,24,29])
    led.autofilter(2,0,MLAST-1,10)
    for row,m in enumerate(MILES,3):
        for col,k in enumerate(MFIELDS):
            if k in ('window_start','window_end'):led.write_datetime(row,col,dt(m[k]),dat)
            else:led.write(row,col,m[k],txt)
        led.set_row(row,32)
        for col,(f,v) in enumerate(zip(ledger_formulas(row+1),EXPECTED[row-3]),7):ans(led,row,col,f,v,integer if col<9 else txt)
    ev=ss['Evidence'];top(ev,'Raw disclosures | 40 published records',EFIELDS,[14,22,32,18,48,23,21,71,96]);ev.autofilter(2,0,ELAST-1,8)
    for row,e in enumerate(EVID,3):
        for col,k in enumerate(EFIELDS):
            if k=='publication_date':ev.write_datetime(row,col,dt(e[k]),dat)
            else:ev.write(row,col,e[k],txt)
        ev.set_row(row,32)
    ch=ss['Change'];top(ch,'T3 | target change register / 目标变更登记',['Project','Prior source','Prior quarter start','Revised source','Revised quarter start','Old q-index','New q-index','Labels earlier'],[25,17,23,17,23,17,17,18])
    ch.write('A4','JD Hai Phong',txt)
    old_date=DATE(OLD[1],'window_start');new_date=DATE(NEW[1],'window_start')
    for col,(f,v) in enumerate(zip(CHANGE_GIVEN,('JD2',excel_date(old_date),'JD3',excel_date(new_date))),1):ch.write_formula(3,col,f,dat if col in (2,4) else txt,v)
    for col,(f,v) in enumerate(zip(CHANGE_FORMULAS,(OLD_Q,NEW_Q,DELTA)),5):ans(ch,3,col,f,v)
    change_notes=[
      ('Reported change / 披露变化','2022-01-30 JD2: original target 2023 Q2; 2022-05-12 JD3: updated target 2022 Q4. Two calendar-quarter labels earlier.'),
      ('Unverified / 未核实','No actual completion date or acceptance record in this snapshot. Groundbreaking does not establish full construction start; do not claim actual acceleration, delay, approved change, or cost variance.'),
      ('Proposed checks / 建议核查','Request the approved baseline and change record, signed completion/acceptance or updated dated schedule, and scope definition. Do not mark the change closed solely on a press release.')]
    for row,(label,v) in enumerate(change_notes,6):
        ch.write(row,0,label,head);ch.merge_range(row,1,row,7,v if reference else '',txt if reference else blank);ch.set_row(row,52)
    memo=ss['Memo'];top(memo,'T5 | evidence escalation memo / 升级简报',['Issue / 问题','Fact and limitation / 事实与限制','Next evidence and proposed action / 下一证据'],[30,65,65])
    items=[
      ('JD Hai Phong','JD2 (2022-01-30) 2023 Q2 prior completion target; JD3 (2022-05-12) 2022 Q4 revised target and groundbreaking. Two target labels earlier; actual completion unknown. / 目标季度提前两个标签，实际完工未核实。','Request an approved change log, scope, acceptance document or updated schedule. Keep completion as evidence gap. / 核实变更审批、范围及验收或新进度。'),
      ('DHL Hung Yen','DHL1 (2026-07-24) groundbreaking; 2027 H1 target completion and 2028 H2 planned phase-2 construction start. Both future at cutoff. / 开工仪式与未来两个计划窗口分开。','Ask for dated plan/acceptance criteria and agreed review checkpoints. Do not label future targets achieved or delayed. / 获取阶段计划与验收、监控时间窗。'),
      ('Viettel Lang Son','VG1 (2024-12-18) phase-one opening reported for 2024-12-11; VG2 (2026-09-16) inspection and reported capacity 1,500 vehicles/day, not measured throughput. / 已开园、检查及设计/报告能力不是实际车流。','Request measured daily throughput, measurement period and operating definitions; keep capacity/actual utilization distinct. / 获取实际通关记录及统计口径。'),
      ('Management recommendation','These are heterogeneous public disclosures, not audited project records. No completion rate, EVM, actual costs or performance claims. / 不作完工率或挣值、真实成本判断。','Review evidence gaps first and watch future windows. Proposed owner: PM/analyst role, not a named or actual employee. / 建议由项目管理或分析角色跟进，不虚构实际负责人。')]
    for row,(label,fact,action) in enumerate(items,3):
        memo.write(row,0,label,head)
        for col,value in ((1,fact),(2,action)):
            if reference:memo.write(row,col,value,txt)
            else:memo.write_blank(row,col,None,blank)
        memo.set_row(row,95)
    wb.close();return output.getvalue()

def verify(data,reference):
    f=load_workbook(io.BytesIO(data),data_only=False);v=load_workbook(io.BytesIO(data),data_only=True)
    assert f.sheetnames==SHEETS and not f._external_links and all(s.sheet_state=='visible' for s in f)
    assert f.calculation.calcMode in (None,'auto') and f.calculation.fullCalcOnLoad
    with zipfile.ZipFile(io.BytesIO(data)) as z:assert not any('vbaProject' in n or 'externalLink' in n or 'connections.xml' in n for n in z.namelist())
    assert v['Start']['B4'].value.date()==CUTOFF
    for i,m in enumerate(MILES,FIRST):
        for col,k in enumerate(MFIELDS,1):
            x=v['Ledger'].cell(i,col).value
            assert (x.date().isoformat() if k in ('window_start','window_end') else x)==m[k]
        for col,(formula,value) in enumerate(zip(ledger_formulas(i),EXPECTED[i-FIRST]),8):
            assert (f['Ledger'].cell(i,col).value==formula and v['Ledger'].cell(i,col).value==value) if reference else f['Ledger'].cell(i,col).value is None
    for i,e in enumerate(EVID,FIRST):
        for col,k in enumerate(EFIELDS,1):
            x=v['Evidence'].cell(i,col).value
            assert (x.date().isoformat() if k=='publication_date' else x)==e[k]
    for i,(label,formula,value) in enumerate(summary_formulas(),7):
        assert f['Start'].cell(i,1).value==label
        assert (f['Start'].cell(i,2).value==formula and v['Start'].cell(i,2).value==value) if reference else f['Start'].cell(i,2).value is None
    for col,(formula,value) in enumerate(zip(CHANGE_GIVEN,('JD2',DATE(OLD[1],'window_start'),'JD3',DATE(NEW[1],'window_start'))),2):
        x=v['Change'].cell(4,col).value
        assert f['Change'].cell(4,col).value==formula and (x.date() if isinstance(value,date) else x)==value
    for col,(formula,value) in enumerate(zip(CHANGE_FORMULAS,(OLD_Q,NEW_Q,DELTA)),6):
        assert (f['Change'].cell(4,col).value==formula and v['Change'].cell(4,col).value==value) if reference else f['Change'].cell(4,col).value is None
    assert all((f['Memo'].cell(row,col).value is not None)==reference for row in range(4,8) for col in (2,3))
    f.close();v.close()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args();verify_source()
    for name,ref in [('pm-evidence-practice.xlsx',False),('pm-evidence-reference.xlsx',True)]:
        data=workbook(ref);verify(data,ref);dest=OUT/name
        if args.check:assert data==dest.read_bytes(),name
        else:dest.write_bytes(data)
        print(name,len(data),'bytes; exact 15 milestones, 40 public evidence rows, '+('cutoff formulas and cached results' if ref else 'blank answer cells, given source links'))
if __name__=='__main__':main()
