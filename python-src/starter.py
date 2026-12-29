"""Starter exercises. Complete the TODOs yourself before viewing solution.py."""
from pathlib import Path
import pandas as pd
DATA = Path(__file__).resolve().parent / "data"
expenses = pd.read_csv(DATA / "expenses_raw.csv")
snapshot = pd.read_csv(DATA / "snapshot.csv")
budget = pd.read_csv(DATA / "budget.csv")
print("Raw expense rows:", expenses.shape[0])
print(expenses.head())
print("Missing actual finish:", snapshot["actual_finish_day"].isna().sum())

# TODO 1: remove only exact duplicate rows; verify expense_id uniqueness.
# TODO 2: aggregate clean amounts by task_id and join budget with one_to_one validation.
# TODO 3: fill missing actual spend only after checking ledger completeness;
#         preserve missing actual_finish_day. Derive forecast and variance.
# TODO 4: export your own new output folder, compare your 5 rows and totals to SQLite,
#         and plot budget vs forecast in CNY thousands.
