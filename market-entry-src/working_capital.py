"""Illustrative procurement timing extension to the existing six-month base case.
M0 models stock acquired before launch; M7 settles the closed order book.
No borrowing entries, taxes, insurance, interest, FX or bad debts.
"""
from financial_model import read_inputs
from pathlib import Path
import csv

SCENARIOS = {"immediate":(0,0), "prebuy":(1,0), "net30":(1,1), "net60":(1,2)}
FIELDS = ["scenario","month","revenue","cogs","overhead_launch","purchase","supplier_payment","receipts",
          "profit","cumulative_profit","inventory","receivables","payables","cash","reconciliation"]

def calculate(base, name):
    lead, lag = SCENARIOS[name]
    assert [r["month"] for r in base] == list(range(1,7))
    assert all(r["collection_lag_months"] == 1 for r in base)
    orders = {r["month"]:r for r in base}
    def rec(t,k): return orders.get(t,{}).get(k,0)
    def sales(t): return rec(t,"units")*rec(t,"price_usd")
    def cogs(t): return rec(t,"units")*rec(t,"landed_cost_usd")
    def buy(t): return cogs(t+lead)
    inv=ar=ap=cash=cp=0
    rows=[]
    for t in range(8):
        rev, cost, purchase = sales(t), cogs(t), buy(t)
        payment, receipts = buy(t-lag), sales(t-1)
        overhead = rec(t,"overhead_usd")+rec(t,"launch_expense_usd")
        profit = rev-cost-overhead
        cp += profit
        inv += purchase-cost
        ar += rev-receipts
        ap += purchase-payment
        cash += receipts-payment-overhead
        check = cash-(cp-inv-ar+ap)
        assert min(inv,ar,ap)>=0 and check==0
        rows.append(dict(zip(FIELDS,[name,t,rev,cost,overhead,purchase,payment,receipts,profit,cp,inv,ar,ap,cash,check])))
    assert rows[-1]["inventory"]==rows[-1]["receivables"]==rows[-1]["payables"]==0
    return rows

def summary(rows):
    trough=min(rows,key=lambda r:r["cash"])
    return {"profit":rows[-1]["cumulative_profit"], "gap":max(0,-trough["cash"]),
            "gap_month":trough["month"],"cash_m6":rows[6]["cash"],"cash_m7":rows[7]["cash"],
            "peak_ap":max(r["payables"] for r in rows)}

if __name__=="__main__":
    base=read_inputs(Path(__file__).with_name("financial_inputs.csv"))["base"]
    with Path("working_capital_output.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,lineterminator="\n");w.writeheader()
        for name in SCENARIOS:
            rows=calculate(base,name);w.writerows(rows);print(name, summary(rows))
