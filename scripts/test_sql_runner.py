"""Verify the public local runner, data contract, actual queries and read-only boundary."""
import importlib.util,sqlite3,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'learn/sql/files'
spec=importlib.util.spec_from_file_location('runner',PUBLIC/'run_sql.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
sys.path.insert(0,str(ROOT/'sql-src'))
from queries import LESSONS
from quarterly import LESSON as QUARTER_LESSON, SCHEMA as QUARTER_SCHEMA, BRIEF_MD, SOURCE_SHA, RAW as QUARTER_RAW, DATA as QUARTER_DATA, KEYS as QUARTER_KEYS
from hashlib import sha256
with runner.connect() as db:
    assert db.execute('SELECT COUNT(*) FROM tasks').fetchone()==(5,)
    for unit in LESSONS.values():
        for id,title,prompt,sql,explanation,rows in unit:
            assert db.execute(sql).fetchall()==rows,id
    for statement in ['DELETE FROM tasks','UPDATE budget SET baseline_cny=0','CREATE TABLE unexpected(x)','ATTACH DATABASE ":memory:" AS other','PRAGMA query_only=OFF']:
        try:db.execute(statement)
        except sqlite3.DatabaseError:pass
        else:raise AssertionError('unexpected write/attach: '+statement)
    assert db.execute('SELECT COUNT(*) FROM tasks').fetchone()==(5,)
    assert db.execute('SELECT SUM(baseline_cny) FROM budget').fetchone()==(48000,)
r=subprocess.run([sys.executable,str(PUBLIC/'run_sql.py')],input='SELECT COUNT(*) AS task_count\nFROM tasks;\nSELECT nope FROM tasks;\nquit\n',text=True,capture_output=True,check=True)
assert 'task_count\n5\n1 row(s)' in r.stdout and 'SQL error:' in r.stdout,r.stdout
# The default synthetic dataset and its exact 16 independent answers above
# remain mandatory. The fourth lesson selects only the fixed actual seed.
assert len(QUARTER_RAW)==19 and len(QUARTER_LESSON)==6
assert sha256((ROOT/'career/cases/business-performance/company-quarter.csv').read_bytes()).hexdigest()==SOURCE_SHA
assert (PUBLIC/'quarterly.sql').read_text()==QUARTER_SCHEMA
assert (PUBLIC/'quarterly-brief.md').read_text()==BRIEF_MD
with runner.connect("quarterly") as db:
    assert db.execute('SELECT COUNT(*), COUNT(DISTINCT period) FROM quarterly_reports').fetchone()==(19,19)
    assert db.execute('SELECT * FROM quarterly_reports ORDER BY period').fetchall()==[QUARTER_DATA[k] for k in QUARTER_KEYS]
    assert db.execute("SELECT SUM(revenue_usd_k) FROM quarterly_reports WHERE period IN ('2025Q4','2026Q1','2026Q2','2026Q3')").fetchone()==(1201816,)
    for id,title,prompt,sql,explanation,rows in QUARTER_LESSON:
        assert db.execute(sql).fetchall()==rows,id
    for statement in ['DELETE FROM quarterly_reports','UPDATE quarterly_reports SET revenue_usd_k=0','CREATE TABLE unexpected(x)','ATTACH DATABASE ":memory:" AS other','PRAGMA query_only=OFF',"SELECT load_extension('x')","SELECT readfile('x')","SELECT writefile('x','a')"]:
        try:db.execute(statement)
        except sqlite3.DatabaseError:pass
        else:raise AssertionError('unexpected write/attach/unsafe function: '+statement)
    assert db.execute("SELECT COUNT(*) FROM quarterly_reports WHERE period='2025Q2'").fetchone()==(1,)
    assert db.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='tasks'").fetchone()==(0,)
with runner.connect() as db:
    assert db.execute('SELECT COUNT(*) FROM tasks').fetchone()==(5,)
    assert db.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='quarterly_reports'").fetchone()==(0,)
try:runner.connect("../private.sql")
except ValueError:pass
else:raise AssertionError('runner accepted arbitrary seed path')
r=subprocess.run([sys.executable,str(PUBLIC/'run_sql.py'),'quarterly'],input='SELECT COUNT(*) AS quarter_count\nFROM quarterly_reports;\nDELETE FROM quarterly_reports;\nquit\n',text=True,capture_output=True,check=True)
assert 'quarter_count\n19\n1 row(s)' in r.stdout and 'SQL error:' in r.stdout,r.stdout
r=subprocess.run([sys.executable,str(PUBLIC/'run_sql.py'),'../private.sql'],text=True,capture_output=True)
assert r.returncode==2 and 'Usage:' in r.stderr
print('SQL runner: original 16 queries and 6 verified real-quarter queries; independent seeds, exact data, write/attach/PRAGMA/function rejection and multiline CLI passed.')
from market import LESSON as MARKET_LESSON,SCHEMA as MARKET_SCHEMA,DATA as MARKET_DATA,SOURCE_SHA as MARKET_SHA
assert sha256((ROOT/'career/cases/market-entry-project/market-data.csv').read_bytes()).hexdigest()==MARKET_SHA
assert (PUBLIC/'market.sql').read_text()==MARKET_SCHEMA
with runner.connect("market") as db:
    assert db.execute('SELECT COUNT(*),COUNT(value) FROM observations').fetchone()==(720,713)
    assert db.execute('SELECT COUNT(*) FROM countries').fetchone()==(5,)
    assert db.execute('SELECT COUNT(*) FROM indicators').fetchone()==(9,)
    assert {(c,y,i):v for c,y,i,v in db.execute('SELECT iso3,year,indicator,value FROM observations')}=={k:None if v is None else float(v) for k,v in MARKET_DATA.items()}
    for id,title,prompt,sql,explanation,rows in MARKET_LESSON:
        assert db.execute(sql).fetchall()==rows,id
    for statement in ['DELETE FROM observations','UPDATE observations SET value=0','CREATE TABLE unexpected(x)','ATTACH DATABASE ":memory:" AS other','PRAGMA query_only=OFF',"SELECT load_extension('x')","SELECT readfile('x')","SELECT writefile('x','a')"]:
        try:db.execute(statement)
        except sqlite3.DatabaseError:pass
        else:raise AssertionError('unexpected write/attach/unsafe function: '+statement)
    assert db.execute("SELECT COUNT(*) FROM sqlite_master WHERE name IN ('tasks','quarterly_reports')").fetchone()==(0,)
r=subprocess.run([sys.executable,str(PUBLIC/'run_sql.py'),'market'],input='SELECT COUNT(value) AS observed FROM observations;\nDELETE FROM observations;\nquit\n',text=True,capture_output=True,check=True)
assert 'observed\n713\n1 row(s)' in r.stdout and 'SQL error:' in r.stdout,r.stdout
print('Market: 720 exact keys, seven NULLs, five independent expected actual SQL queries, separate read-only runner.')
