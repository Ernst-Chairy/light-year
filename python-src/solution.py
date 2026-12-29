"""Light-Year | fictional project delivery: reproduce SQL results with pandas."""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import sqlite3

import pandas as pd

EXPECTED_COLS = ["task_id", "baseline_cny", "actual_cny", "remaining_base_cny",
                 "forecast_cny", "variance_cny", "forecast_finish_day",
                 "actual_finish_day"]

def integer(series, nullable=False):
    """Strict conversion: bad text, fractions and unexpected gaps are errors."""
    result = pd.to_numeric(series, errors="raise").astype("Int64")
    if not nullable and result.isna().any():
        raise ValueError(f"Missing values in {series.name}")
    return result

def load(folder: Path):
    tasks = pd.read_csv(folder / "tasks.csv", dtype={"task":"string"}).rename(columns={"task":"task_id"})
    budget = pd.read_csv(folder / "budget.csv", dtype={"task_id":"string"})
    raw = pd.read_csv(folder / "expenses_raw.csv", dtype={"task_id":"string","expense_id":"string"})
    snapshot = pd.read_csv(folder / "snapshot.csv", dtype={"task_id":"string"})
    for frame, columns in ((tasks,["baseline_workdays"]), (budget,["baseline_cny","remaining_base_cny"]),
                            (raw,["posted_day","amount_cny"]), (snapshot,["as_of_day","baseline_finish_day","forecast_finish_day"])):
        for column in columns:
            frame[column] = integer(frame[column])
            if (frame[column] < 0).any():
                raise ValueError(f"Negative {column}")
    snapshot["actual_finish_day"] = integer(snapshot["actual_finish_day"], nullable=True)
    for frame, key in ((tasks,"task_id"),(budget,"task_id"),(snapshot,"task_id"),(raw,"expense_id")):
        if frame[key].isna().any() or frame["task_id"].isna().any():
            raise ValueError(f"Missing key: {key}")
    # The only known, labelled ingestion fault in this packet is an exact duplicate row.
    expenses = raw.drop_duplicates().copy()
    if expenses["expense_id"].duplicated().any():
        raise ValueError("Conflicting records share an expense ID; resolve before analysis")
    for frame in (tasks, budget, snapshot):
        if frame["task_id"].duplicated().any():
            raise ValueError("Repeated task ID in a one-row-per-task table")
    keys = set(tasks["task_id"])
    if set(budget["task_id"]) != keys or set(snapshot["task_id"]) != keys:
        raise ValueError("Task, budget and snapshot keys must match")
    if not set(expenses["task_id"]).issubset(keys):
        raise ValueError("Expense with unknown task ID")
    if set(snapshot["as_of_day"]) != {5} or (expenses["posted_day"] > 5).any():
        raise ValueError("Input must match the stipulated day-5 checkpoint")
    if not ((snapshot["status"] == "done") == snapshot["actual_finish_day"].notna()).all():
        raise ValueError("Completion status does not match actual finish dates")
    if not snapshot["status"].isin(["done","in_progress","pending"]).all():
        raise ValueError("Unrecognised status")
    if (snapshot["actual_finish_day"].dropna() > 5).any():
        raise ValueError("Actual finish exceeds observation day")
    return tasks, budget, raw, expenses, snapshot

def analyse(folder):
    tasks, budget, raw, expenses, snapshot = load(folder)
    spend = expenses.groupby("task_id", as_index=False).agg(actual_cny=("amount_cny","sum"))
    # Confirmed complete expense ledger ONLY: no matching record means zero incurred as of day 5.
    merged = tasks[["task_id"]].merge(budget, on="task_id", validate="one_to_one")
    merged = merged.merge(spend, on="task_id", how="left", validate="one_to_one")
    merged["actual_cny"] = merged["actual_cny"].fillna(0).astype("Int64")
    merged = merged.merge(snapshot, on="task_id", validate="one_to_one")
    merged["forecast_cny"] = merged["actual_cny"] + merged["remaining_base_cny"]
    merged["variance_cny"] = merged["forecast_cny"] - merged["baseline_cny"]
    table = merged[EXPECTED_COLS].sort_values("task_id").reset_index(drop=True)
    daily = expenses.groupby("posted_day", as_index=False).agg(spend_cny=("amount_cny","sum")).sort_values("posted_day")
    daily["cumulative_cny"] = daily["spend_cny"].cumsum()
    # Explicit model assumptions: deadline day 10, cap CNY 55,000, late loss CNY 4,000/workday.
    forecast_day = int(table["forecast_finish_day"].max())
    summary = {"raw_rows": len(raw), "unique_expenses":len(expenses),
               "missing_actual_finish":int(table["actual_finish_day"].isna().sum()),
               "baseline_cny":int(table["baseline_cny"].sum()), "actual_cny":int(table["actual_cny"].sum()),
               "remaining_cny":int(table["remaining_base_cny"].sum()), "forecast_cny":int(table["forecast_cny"].sum()),
               "cap_headroom_cny":55000-int(table["forecast_cny"].sum()),
               "forecast_day":forecast_day,"late_workdays":max(0,forecast_day-10),
               "late_loss_cny":max(0,forecast_day-10)*4000}
    return table, daily, summary

def reconcile(folder, table, summary):
    """Independent SQLite result from the unmodified SQL course seed."""
    with sqlite3.connect(":memory:") as db:
        db.executescript((folder/"rollout.sql").read_text(encoding="utf-8"))
        sql = pd.read_sql_query("""WITH spend AS (
          SELECT task_id, SUM(amount_cny) AS actual_cny FROM expenses GROUP BY task_id
        )
        SELECT b.task_id,b.baseline_cny,COALESCE(s.actual_cny,0) AS actual_cny,
               b.remaining_base_cny,
               COALESCE(s.actual_cny,0)+b.remaining_base_cny AS forecast_cny,
               COALESCE(s.actual_cny,0)+b.remaining_base_cny-b.baseline_cny AS variance_cny,
               t.forecast_finish_day,t.actual_finish_day
        FROM budget b LEFT JOIN spend s ON s.task_id=b.task_id
        JOIN task_status t ON t.task_id=b.task_id ORDER BY b.task_id""",db)
        sql_total = db.execute("SELECT SUM(amount_cny) FROM expenses").fetchone()[0]
    sql["task_id"] = sql["task_id"].astype("string")
    for c in EXPECTED_COLS[1:]:
        sql[c]=sql[c].astype("Int64")
    pd.testing.assert_frame_equal(table,sql,check_dtype=True)
    if sql_total != summary["actual_cny"]:
        raise ValueError("SQL/pandas ledger total mismatch")

def export(folder, out):
    table, daily, summary = analyse(folder)
    reconcile(folder, table, summary)
    # New output directory only; no inputs are modified, and existing results are preserved.
    out.mkdir(parents=False, exist_ok=False)
    table.to_csv(out/"task_costs.csv",index=False,encoding="utf-8-sig")
    daily.to_csv(out/"daily_spend.csv",index=False,encoding="utf-8-sig")
    (out/"summary.json").write_text(json.dumps(summary, indent=2)+"\n",encoding="utf-8")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8,4.5), layout="constrained")
    x = range(len(table))
    ax.bar(list(x),table["actual_cny"]/1000,width=.55,label="Incurred",color="#3b9c91")
    ax.bar(list(x),table["remaining_base_cny"]/1000,bottom=table["actual_cny"]/1000,width=.55,label="Remaining",color="#a0bad6")
    ax.scatter(list(x),table["baseline_cny"]/1000,s=85,marker="_",linewidths=2,color="#243345",label="Baseline budget",zorder=3)
    ax.set(xticks=list(x),xticklabels=table["task_id"],ylabel="CNY thousands",xlabel="Task",
           title="Day-5 delivery cost forecast (fictional)")
    ax.legend(frameon=False)
    ax.spines[["top","right"]].set_visible(False)
    fig.savefig(out/"task_costs.png",dpi=150)
    plt.close(fig)
    return summary

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=Path(__file__).resolve().parent/"data")
    parser.add_argument("--out",type=Path,default=Path("output"))
    args=parser.parse_args()
    if args.out.exists():
        parser.error("Output folder already exists. Choose a new --out folder.")
    print(json.dumps(export(args.data,args.out),indent=2))
    print("SQL reconciliation: PASS")

if __name__=="__main__":
    main()
