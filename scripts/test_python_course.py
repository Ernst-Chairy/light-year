"""Execute the downloadable package, reconcile reference outputs, test invalid records."""
from pathlib import Path
import tempfile,zipfile,subprocess,sys,json,os
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'python-src'))
from solution import analyse,reconcile
archive=ROOT/'learn/python/files/python-practice.zip'
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist())=={'README.md','requirements.txt','starter.py','solution.py','data/tasks.csv','data/budget.csv','data/snapshot.csv','data/expenses_raw.csv','data/rollout.sql'}
        z.extractall(root)
    data=root/'data'
    assert (data/'tasks.csv').read_bytes()==(ROOT/'pm-src/tasks.csv').read_bytes()
    assert (data/'rollout.sql').read_bytes()==(ROOT/'learn/sql/files/rollout.sql').read_bytes()
    table,daily,summary=analyse(data)
    assert table["task_id"].tolist()==list("ABCDE")
    assert table["actual_cny"].tolist()==[5000,20000,6000,0,0]
    assert table["forecast_cny"].tolist()==[5000,26000,6000,9000,2000]
    assert table["actual_finish_day"].isna().tolist()==[False,True,False,True,True]
    assert daily['cumulative_cny'].tolist()==[3000,25000,29000,31000]
    assert summary==dict(raw_rows=6,unique_expenses=5,missing_actual_finish=3,baseline_cny=48000,
         actual_cny=31000,remaining_cny=17000,forecast_cny=48000,cap_headroom_cny=7000,
         forecast_day=12,late_workdays=2,late_loss_cny=8000)
    reconcile(data,table,summary)
    raw=(data/'expenses_raw.csv').read_text()
    for variant in [raw+'X01,A,1,site survey,3300\n',raw+'X99,Z,2,unknown,100\n',
                    raw.replace('site survey,3000','site survey,'),raw+'X99,A,6,future,100\n']:
        (data/'expenses_raw.csv').write_text(variant)
        try:analyse(data)
        except ValueError:pass
        else:raise AssertionError("invalid input accepted")
    (data/'expenses_raw.csv').write_text(raw)
    env=dict(os.environ,MPLCONFIGDIR=str(root/'mpl'))
    s=subprocess.run([sys.executable,'starter.py'],cwd=root,env=env,capture_output=True,text=True,check=True)
    assert 'Raw expense rows: 6' in s.stdout
    s=subprocess.run([sys.executable,'solution.py'],cwd=root,env=env,capture_output=True,text=True,check=True)
    assert 'SQL reconciliation: PASS' in s.stdout
    assert json.loads((root/'output/summary.json').read_text())==summary
    assert (root/'output/task_costs.png').read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
    assert pd.read_csv(root/'output/task_costs.csv')['actual_cny'].sum()==31000
    assert pd.read_csv(root/'output/daily_spend.csv')['cumulative_cny'].iloc[-1]==31000
    previous=(root/'output/summary.json').read_bytes()
    s=subprocess.run([sys.executable,'solution.py'],cwd=root,env=env,capture_output=True,text=True)
    assert s.returncode!=0 and 'already exists' in s.stderr
    assert (root/'output/summary.json').read_bytes()==previous
print('Practice pack: exact sample files, 5 reconciled task rows, 4 invalid-input tests, CLI export and safe rerun pass.')
