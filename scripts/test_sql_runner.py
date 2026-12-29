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
print('SQL runner: 16 actual queries, write/attach/PRAGMA rejection and multiline CLI passed.')
