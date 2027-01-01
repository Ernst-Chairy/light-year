"""Independent SQLite reference, not a DAX engine. Run next to the pack CSVs."""
import csv,sqlite3,json,sys
from pathlib import Path
def verify(folder):
    folder=Path(folder)
    def read(fn):
        with (folder/fn).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))
    source=read('source-company-quarter.csv'); quarters=read('Quarter.csv'); facts=read('Financials.csv')
    assert len(source)==len(quarters)==len(facts)==19
    db=sqlite3.connect(':memory:')
    db.executescript('CREATE TABLE q(k INTEGER PRIMARY KEY,period TEXT UNIQUE,yr INTEGER,qn INTEGER);CREATE TABLE f(k INTEGER PRIMARY KEY REFERENCES q(k),revenue INTEGER,cogs INTEGER,gross INTEGER,operating INTEGER,gmv INTEGER);PRAGMA foreign_keys=ON;')
    db.executemany('INSERT INTO q VALUES(?,?,?,?)',[(int(r['period_key']),r['period'],int(r['year']),int(r['quarter'])) for r in quarters])
    db.executemany('INSERT INTO f VALUES(?,?,?,?,?,?)',[(int(r['period_key']),int(r['revenue']),int(r['cogs']),int(r['gross_profit']),int(r['operating_profit']),int(r['gmv'])) for r in facts])
    rows=db.execute('''SELECT q.period,a.revenue,a.gross,a.operating,100.0*a.gross/a.revenue,100.0*a.operating/a.revenue,b.revenue,100.0*(a.revenue-b.revenue)/b.revenue,100.0*(1.0*a.gross/a.revenue-1.0*b.gross/b.revenue) FROM f a JOIN q ON q.k=a.k LEFT JOIN f b ON b.k=a.k-4 ORDER BY q.k''').fetchall()
    assert len(rows)==19 and sum(r[6] is not None for r in rows)==15
    assert db.execute('SELECT COUNT(*) FROM f WHERE revenue-cogs!=gross').fetchone()[0]==0
    for q,f,s in zip(quarters,facts,source):
        assert q['period']==s['period'] and q['period_key']==f['period_key']
        assert int(q['period_key'])==4*int(s['period'][:4])+int(s['period'][-1])
        for field in ('revenue','cogs','gross_profit','operating_profit','gmv'):assert f[field]==s[field]
    def measure(r):
        return dict(zip(('period','revenue','gross_profit','operating_profit','margin_pct','operating_margin_pct','prior_revenue','yoy_pct','margin_change_pp'),r))
    periods=[measure(r) for r in rows]
    ytd=[]
    for year in (2025,2026):
        r=db.execute('SELECT SUM(revenue), SUM(gross), SUM(operating), 100.0*SUM(gross)/SUM(revenue), COUNT(*) FROM f JOIN q ON q.k=f.k WHERE yr=? AND qn<=3',(year,)).fetchone()
        assert r[-1]==3
        ytd.append({'year':year,'revenue':r[0],'gross_profit':r[1],'operating_profit':r[2],'weighted_margin_pct':r[3],'quarters':r[4]})
    assert periods[-1]['revenue']==314073 and periods[-1]['prior_revenue']==220779
    assert ytd[1]['revenue']==865159 and ytd[0]['revenue']==625538
    return {'periods':periods,'ytd':ytd}
if __name__=='__main__':
    f=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
    got=verify(f)
    expected=json.loads((f/'expected.json').read_text())
    assert got==expected
    print('19 quarter records, 15 valid same-quarter prior-year matches, Q1–Q3 weighted margins reconciled. SQLite reference only.')
