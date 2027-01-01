"""Independent evidence-ledger calculations using the existing public snapshot."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import date
import csv,hashlib,io,sqlite3

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'career/cases/market-entry-project'
SOURCE_URL='https://career.light-year.space/cases/market-entry-project/'
MILES_FILE='milestones.csv';EVID_FILE='project-evidence.csv'
MILES_RAW=(SOURCE/MILES_FILE).read_bytes();EVID_RAW=(SOURCE/EVID_FILE).read_bytes()
MILES_SHA=hashlib.sha256(MILES_RAW).hexdigest();EVID_SHA=hashlib.sha256(EVID_RAW).hexdigest()
MILES=list(csv.DictReader(io.StringIO(MILES_RAW.decode('utf-8'))))
EVID=list(csv.DictReader(io.StringIO(EVID_RAW.decode('utf-8'))))
MFIELDS=list(MILES[0]);EFIELDS=list(EVID[0])
CUTOFF=date(2026,12,31)
SNAPSHOT='2027-01-01 UTC'
FIRST=4;MLAST=FIRST+len(MILES)-1;ELAST=FIRST+len(EVID)-1
SOURCES=defaultdict(list)
for e in EVID:SOURCES[e['source_id']].append(e)
assert len(MILES)==15 and len(EVID)==40 and len(SOURCES)==12
assert len({(m['project'],m['source_id'],m['milestone'],m['window_start'],m['window_end']) for m in MILES})==15
assert len({m['source_id'] for m in MILES})==10
for source,rows in SOURCES.items():
    assert len({(r['publication_date'],r['source_url']) for r in rows})==1
    assert all(date.fromisoformat(r['publication_date'])<=CUTOFF for r in rows)
DATE=lambda m,k:date.fromisoformat(m[k])

REPORT='Reported event/window'
PRIOR='Earlier target record'
GAP='Evidence gap'
FUTURE='Future target window'
OPEN='Open target window'
CHECK='Evidence/date check'
UNCLASS='Unclassified status'
ACTUAL={'reported actual','reported actual window'}
TARGET={'announced target','announced revised target','future announced target'}
BUCKETS=(REPORT,PRIOR,GAP,FUTURE,OPEN,CHECK,UNCLASS)
def control(m,cutoff=CUTOFF):
    source=SOURCES.get(m['source_id'],[])
    available=sum(DATE(e,'publication_date')<=cutoff for e in source)
    a,b=DATE(m,'window_start'),DATE(m,'window_end')
    if a>b:return len(source),available,'Invalid window',CHECK
    window='Ended by cutoff' if b<=cutoff else 'Future window' if a>cutoff else 'Open window'
    st=m['status']
    if not source or available!=len(source):classification=CHECK
    elif st in ACTUAL:classification=REPORT if b<=cutoff else CHECK
    elif st=='announced prior target':classification=PRIOR
    elif st in TARGET:classification={'Ended by cutoff':GAP,'Future window':FUTURE,'Open window':OPEN}[window]
    else:classification=UNCLASS
    return len(source),available,window,classification

EXPECTED=[control(m) for m in MILES]
COUNTS=Counter(v[-1] for v in EXPECTED)
assert COUNTS=={REPORT:9,PRIOR:2,GAP:2,FUTURE:2}
OLD=next((i+FIRST,m) for i,m in enumerate(MILES) if m['source_id']=='JD2' and m['milestone']=='Original completion target')
NEW=next((i+FIRST,m) for i,m in enumerate(MILES) if m['source_id']=='JD3' and m['milestone']=='Updated completion target')
def qindex(d):return d.year*4+(d.month+2)//3
OLD_Q=qindex(DATE(OLD[1],'window_start'));NEW_Q=qindex(DATE(NEW[1],'window_start'))
DELTA=OLD_Q-NEW_Q
assert (OLD[0],NEW[0],OLD_Q,NEW_Q,DELTA)==(7,9,8094,8092,2)

def verify_source():
    # Independent SQL joins and window labels avoid relying on cached workbook
    # answers alone. Source IDs join against many evidence rows, not one metric.
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE evidence(id TEXT,pub TEXT,url TEXT)')
    db.execute('CREATE TABLE milestones(rowid_ INTEGER,id TEXT,status TEXT,lo TEXT,hi TEXT)')
    db.executemany('INSERT INTO evidence VALUES(?,?,?)',[(e['source_id'],e['publication_date'],e['source_url']) for e in EVID])
    db.executemany('INSERT INTO milestones VALUES(?,?,?,?,?)',[(i,m['source_id'],m['status'],m['window_start'],m['window_end']) for i,m in enumerate(MILES,FIRST)])
    query="""WITH counts AS (
       SELECT m.rowid_,m.status,m.lo,m.hi,COUNT(e.id) total,
       SUM(CASE WHEN e.pub<=? THEN 1 ELSE 0 END) elig
       FROM milestones m LEFT JOIN evidence e ON m.id=e.id GROUP BY m.rowid_
       ), dates AS (SELECT *,CASE WHEN lo>hi THEN 'Invalid window' WHEN hi<=? THEN 'Ended by cutoff' WHEN lo>? THEN 'Future window' ELSE 'Open window' END window FROM counts)
       SELECT total,elig,window,CASE
        WHEN window='Invalid window' OR total=0 OR elig<>total THEN 'Evidence/date check'
        WHEN status IN ('reported actual','reported actual window') THEN CASE WHEN window='Ended by cutoff' THEN 'Reported event/window' ELSE 'Evidence/date check' END
        WHEN status='announced prior target' THEN 'Earlier target record'
        WHEN status IN ('announced target','announced revised target','future announced target') THEN CASE window WHEN 'Ended by cutoff' THEN 'Evidence gap' WHEN 'Future window' THEN 'Future target window' ELSE 'Open target window' END
        ELSE 'Unclassified status' END FROM dates ORDER BY rowid_"""
    for cutoff in (CUTOFF,date(2027,1,1),date(2027,6,30),date(2021,1,1)):
        assert db.execute(query,(cutoff.isoformat(),)*3).fetchall()==[control(m,cutoff) for m in MILES]
    # Missing-source and inverted-window guards; never create an event or a completion.
    db.execute("INSERT INTO milestones VALUES(99,'UNKNOWN','announced target','2027-01-01','2027-06-30')")
    db.execute("INSERT INTO milestones VALUES(100,'DHL1','announced target','2028-01-01','2027-01-01')")
    result=db.execute(query,(CUTOFF.isoformat(),)*3).fetchall()
    assert result[-2:]==[(0,0,'Future window',CHECK),(8,8,'Invalid window',CHECK)]
    # Separate quarter-label check via SQLite integer arithmetic.
    qsql="""SELECT CAST(substr(lo,1,4) AS INTEGER)*4+(CAST(substr(lo,6,2) AS INTEGER)+2)/3 FROM milestones WHERE rowid_=?"""
    assert db.execute(qsql,(OLD[0],)).fetchone()[0]-db.execute(qsql,(NEW[0],)).fetchone()[0]==2
    assert len([r for r in SOURCES['DHL1'] if r['metric']=='Phase 1 completion target' and r['value']=='2027 H1'])==1
    assert any(r['metric']=='Clearance capacity' and r['value']=='1500' and 'not actual throughput' in r['status'] for r in SOURCES['VG2'])
    db.close()

def ledger_formulas(x):
    start='Start!$B$4'
    return (f'=COUNTIF(Evidence!$A$4:$A${ELAST},B{x})',
            f'=COUNTIFS(Evidence!$A$4:$A${ELAST},B{x},Evidence!$D$4:$D${ELAST},"<="&{start})',
            f'=IF(OR(NOT(ISNUMBER(E{x})),NOT(ISNUMBER(F{x})),E{x}>F{x}),"Invalid window",IF(F{x}<={start},"Ended by cutoff",IF(E{x}>{start},"Future window","Open window")))',
            f'=IF(OR(H{x}=0,I{x}<>H{x},J{x}="Invalid window"),"{CHECK}",IF(OR(D{x}="reported actual",D{x}="reported actual window"),IF(J{x}="Ended by cutoff","{REPORT}","{CHECK}"),IF(D{x}="announced prior target","{PRIOR}",IF(OR(D{x}="announced target",D{x}="announced revised target",D{x}="future announced target"),IF(J{x}="Ended by cutoff","{GAP}",IF(J{x}="Future window","{FUTURE}","{OPEN}")),"{UNCLASS}"))))')
def summary_formulas():
    return [(b,f'=COUNTIF(Ledger!$K$4:$K${MLAST},A{r})',COUNTS[b]) for r,b in enumerate(BUCKETS,7)]
CHANGE_GIVEN=(f'=Ledger!B{OLD[0]}',f'=Ledger!E{OLD[0]}',f'=Ledger!B{NEW[0]}',f'=Ledger!E{NEW[0]}')
CHANGE_FORMULAS=('=YEAR(C4)*4+ROUNDUP(MONTH(C4)/3,0)','=YEAR(E4)*4+ROUNDUP(MONTH(E4)/3,0)','=F4-G4')
if __name__=='__main__':
    verify_source();print(f'15 milestone records/40 evidence rows, 12 sources/10 used; exact cutoff and guard tests passed; Q label shift {DELTA}.')
