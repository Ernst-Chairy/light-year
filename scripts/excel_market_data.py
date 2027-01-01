"""Public WDI snapshot and independent answer calculations for Excel lesson 3."""
from pathlib import Path
from decimal import Decimal
from collections import Counter
import csv, hashlib, io, sqlite3, math

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'career/cases/market-entry-project/market-data.csv'
SOURCE_URL='https://career.light-year.space/cases/market-entry-project/market-data.csv'
RAW=SOURCE.read_bytes()
SHA=hashlib.sha256(RAW).hexdigest()
ROWS=list(csv.DictReader(io.StringIO(RAW.decode('utf-8'))))
FIELDS=list(ROWS[0])
COUNTRIES=('MYS','IDN','PHL','THA','VNM')
NAMES={'MYS':('马来西亚','Malaysia'),'IDN':('印度尼西亚','Indonesia'),'PHL':('菲律宾','Philippines'),'THA':('泰国','Thailand'),'VNM':('越南','Viet Nam')}
MANF='NV.IND.MANF.KD'; PORT='IS.SHP.GOOD.TU'
FIRST=4; LAST=FIRST+len(ROWS)-1
D=Decimal
NUMERIC=lambda r:D(r['value']) if r['value']!='' else None
KEY=lambda r:(r['iso3'],int(r['year']),r['indicator'])
KEYS=Counter(map(KEY,ROWS))
INDICATORS={r['indicator']:(r['indicator_name'],r['unit']) for r in ROWS}
VALUES={KEY(r):NUMERIC(r) for r in ROWS}
assert len(ROWS)==len(KEYS)==720 and set(KEYS.values())=={1}
assert set(KEYS)=={(c,y,i) for c in COUNTRIES for y in range(2010,2026) for i in INDICATORS}
assert sum(v is not None for v in VALUES.values())==713
assert {r['wdi_lastupdated'] for r in ROWS}=={'2026-12-16'} and {r['retrieved_utc_date'] for r in ROWS}=={'2027-01-01'}
assert INDICATORS[MANF][1]=='constant 2015 USD' and INDICATORS[PORT][1]=='TEU'
assert {k for k,v in VALUES.items() if v is None}=={(c,2025,PORT) for c in COUNTRIES}|{('VNM',2024,'TM.VAL.MANF.ZS.UN'),('VNM',2025,'TM.VAL.MANF.ZS.UN')}
LOOKUP_KEYS=[(c,y,i) for c in COUNTRIES for y,i in ((2021,MANF),(2025,MANF),(2024,PORT),(2025,PORT))]
def raw_value(r,k):
    if k=='year':return int(r[k])
    if k=='value':return float(NUMERIC(r)) if NUMERIC(r) is not None else None
    return r[k] or None
def compared(c):
    a,b,p,q=(VALUES[c,y,i] for y,i in ((2021,MANF),(2025,MANF),(2024,PORT),(2025,PORT)))
    return (a/D(10**9),b/D(10**9),(b/a)**(D(1)/4)-1,p/D(10**6),None if q is None else q/D(10**6))
COMPARISONS={c:compared(c) for c in COUNTRIES}

# Independent SQLite lookup verifies all source keys, numeric values and the
# guard semantics, including zero as observed and text/duplicate/absent keys.
def verify_source():
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE raw(country TEXT,year INTEGER,indicator TEXT,value)')
    db.executemany('INSERT INTO raw VALUES(?,?,?,?)',[(c,y,i,None if v is None else float(v)) for (c,y,i),v in VALUES.items()])
    def guarded(key):
        n,num,total=db.execute("""SELECT COUNT(*), SUM(CASE WHEN typeof(value) IN ('integer','real') THEN 1 ELSE 0 END),SUM(value)
            FROM raw WHERE country=? AND year=? AND indicator=?""",key).fetchone()
        return n,num or 0,total if n==1 and num==1 else None
    for k,v in VALUES.items():
        n,num,x=guarded(k); assert n==1 and num==int(v is not None)
        assert (v is None and x is None) or (v is not None and abs(x-float(v))<max(1e-8,abs(x)*1e-12))
    for c, expected in COMPARISONS.items():
        a,b,p,q=(guarded((c,y,i))[2] for y,i in ((2021,MANF),(2025,MANF),(2024,PORT),(2025,PORT)))
        actual=(a/1e9,b/1e9,math.pow(b/a,0.25)-1,p/1e6,None if q is None else q/1e6)
        assert all(x is None and y is None or x is not None and y is not None and math.isclose(x,float(y),rel_tol=1e-12,abs_tol=1e-12) for x,y in zip(actual,expected))
    db.executemany('INSERT INTO raw VALUES(?,?,?,?)',[('TEST',2025,'ZERO',0),('TEST',2025,'TEXT','5'),('TEST',2025,'DUP',6),('TEST',2025,'DUP',None),('TEST',2025,'MISSING',None)])
    assert guarded(('TEST',2025,'ZERO'))==(1,1,0)
    assert guarded(('TEST',2025,'TEXT'))==(1,0,None)
    assert guarded(('TEST',2025,'DUP'))==(2,1,None)
    assert guarded(('TEST',2025,'MISSING'))==(1,0,None)
    assert guarded(('TEST',2025,'ABSENT'))==(0,0,None)
    db.close()

# Explicit formula templates, matching actual workbook cells. Full raw key
# count must be exactly one; numeric-observation count must also be one.
def ranges(sheet,col):return f'{sheet}!${col}${FIRST}:${col}${LAST}'
CRIT=lambda x:','.join(f'{ranges("Raw",col)},{key}{x}' for col,key in (('A','A'),('C','B'),('D','C')))
def audit_formulas(x):
    return (f'=Raw!A{x}',f'=Raw!C{x}',f'=Raw!D{x}',f'=COUNTIFS({CRIT(x)})',f'=IF(ISNUMBER(Raw!F{x}),1,0)')
def lookup_formulas(x):
    return (f'=COUNTIFS({CRIT(x)})',f'=SUMIFS({ranges("Audit","E")},{ranges("Audit","A")},A{x},{ranges("Audit","B")},B{x},{ranges("Audit","C")},C{x})',
            f'=IF(AND(D{x}=1,E{x}=1),SUMIFS({ranges("Raw","F")},{CRIT(x)}),NA())')
def comparison_formulas(x):
    j=FIRST+(x-FIRST)*4
    return (f'=Lookups!F{j}/10^9',f'=Lookups!F{j+1}/10^9',
            f'=IFERROR(IF(AND(B{x}>0,C{x}>=0),(C{x}/B{x})^(1/4)-1,NA()),NA())',
            f'=Lookups!F{j+2}/10^6',f'=Lookups!F{j+3}/10^6')
SUMMARY_FORMULAS=(f'=COUNTA(Raw!A{FIRST}:A{LAST})',f'=COUNTIF(Audit!D{FIRST}:D{LAST},1)',f'=SUM(Audit!E{FIRST}:E{LAST})','=IF(B4=B5,B4-B6,NA())')
SUMMARY_VALUES=(720,720,713,7)

if __name__=='__main__':
    verify_source();print('720 exact WDI keys / 713 observations and missing/zero/duplicate/text/absent guard verified.')
