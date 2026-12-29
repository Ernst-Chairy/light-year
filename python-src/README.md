# Python for business analysis / Python 经营分析

All data describe a fictional equipment delivery, not real customers or transactions.
The original tasks, budget and day-5 snapshot are copied unchanged from the project-management and SQL lessons.
`expenses_raw.csv` is the original five-line ledger with a labelled exact duplicate of X01 appended, solely to practise ingestion cleanup. The ledger is known complete through day 5. Missing actual finish days are not zero.
`rollout.sql` is the same unmodified reference database as the SQL course (no duplicate).
No private information. Do not substitute real business data or run unknown code.

## Local practice / 本地练习

Extract the practice ZIP into a new folder. In PowerShell in that folder, use Python 3.10–3.13. Run:
```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe starter.py
.\.venv\Scripts\python.exe solution.py
```
If `python` is unavailable but `py` works, use `py -m venv .venv` for the first line. On macOS/Linux replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`.
The installer needs an internet connection. The analysis itself runs entirely locally, without network requests.
Work independently on starter.py before comparing the reference solution.
The reference will create a new output folder, including task_costs.csv, daily_spend.csv, summary.json, task_costs.png.
It refuses to overwrite an existing folder. To rerun, specify a new folder: `python solution.py --out output-2` using the environment's Python.
The SQL seed is loaded into an in-memory SQLite database; no database on disk is altered.

## Data dictionary / 数据口径

- tasks: one row per task; `task` is the task identifier, baseline_workdays is duration, predecessors may be blank for tasks with no predecessors.
- budget: one row per task; baseline and remaining base cost, in whole CNY.
- expenses_raw: one row per observation of an expense; expense_id identifies one real fictional entry, amount in CNY, posted_day is elapsed working day. A known exact duplicate is appended.
- snapshot: one row per task at end of working day 5; baseline_finish_day, forecast_finish_day, and actual_finish_day are distinct. A blank actual finish denotes unfinished.
- Forecast cost = incurred + remaining; variance = forecast − baseline; cap = CNY 55,000; deadline = working day 10. Late loss is CNY 4,000 per working day and separate from project cost.
- The checkpoint is a constructed scenario, not real-time data.
