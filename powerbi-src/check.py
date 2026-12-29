"""Calculate the reference dashboard from the two CSVs, using SQLite only."""
import csv
import json
import sqlite3
from pathlib import Path

def reference(folder):
    con=sqlite3.connect(':memory:')
    con.row_factory=sqlite3.Row
    con.executescript("""
    CREATE TABLE Tasks(task_id TEXT PRIMARY KEY, owner_role TEXT, status TEXT,
      baseline_cny INTEGER, remaining_cny INTEGER, baseline_finish INTEGER, forecast_finish INTEGER);
    CREATE TABLE Expenses(expense_id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES Tasks,
      posted_day INTEGER, amount_cny INTEGER);
    PRAGMA foreign_keys=ON;
    """)
    for name,types in [('Tasks',[str,str,str,int,int,int,int]),('Expenses',[str,str,int,int])]:
        with (folder/(name+'.csv')).open(encoding='utf-8',newline='') as stream:
            reader=csv.reader(stream);next(reader)
            con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' for _ in types)})",
                ([t(v) for t,v in zip(types,row)] for row in reader))
    # Separate grain before joining. Complete day-five expense ledger.
    rows=[dict(r) for r in con.execute("""SELECT t.*, COALESCE(x.actual,0) actual,
      COALESCE(x.actual,0)+remaining_cny forecast
      FROM Tasks t LEFT JOIN (SELECT task_id,SUM(amount_cny) actual FROM Expenses GROUP BY task_id) x USING(task_id)
      ORDER BY task_id""")]
    assert len(rows)==5
    results={}
    for status in ['all','done','in_progress','pending']:
        s=[r for r in rows if status=='all' or r['status']==status]
        budget=sum(r['baseline_cny'] for r in s)
        actual=sum(r['actual'] for r in s)
        forecast=sum(r['forecast'] for r in s)
        delayed=sum(r['status']!='done' and r['forecast_finish']>r['baseline_finish'] for r in s)
        complete=sum(r['status']=='done' for r in s)
        results[status]=dict(tasks=len(s),budget=budget,actual=actual,forecast=forecast,
          delayed=delayed,done=complete,spend_ratio=actual/budget if budget else None)
    assert results['all']==dict(tasks=5,budget=48000,actual=31000,forecast=48000,delayed=3,done=2,spend_ratio=31000/48000)
    assert results['pending']['actual']==0 and results['done']['forecast']==11000
    con.close()
    return rows,results
if __name__=='__main__':
    print(json.dumps(reference(Path(__file__).parent)[1],indent=2))
