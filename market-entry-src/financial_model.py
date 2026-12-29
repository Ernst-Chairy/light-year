"""Original synthetic six-month distributor scenario. Standard library only."""
import argparse,csv
from collections import defaultdict
from pathlib import Path

FIELDS=['scenario','month','units','price_usd','landed_cost_usd','overhead_usd','launch_expense_usd','collection_lag_months']
OUTPUT=['scenario','month','units','revenue','variable_cost','gross_profit','operating_profit','receipts','cash_out','net_cash','cumulative_cash','receivables']

def read_inputs(path):
    cases=defaultdict(list)
    with Path(path).open(newline='',encoding='utf-8') as f:
        rd=csv.DictReader(f)
        if rd.fieldnames!=FIELDS:raise ValueError('Wrong input columns')
        for row in rd:
            for key in FIELDS[1:]:
                try:row[key]=int(row[key])
                except (TypeError,ValueError):raise ValueError('Whole numbers required: '+key)
                if row[key]<0:raise ValueError('Inputs cannot be negative')
            if not row['scenario'] or row['price_usd']<=row['landed_cost_usd'] or row['collection_lag_months']>2:
                raise ValueError('Require positive unit contribution, lag 0–2 months')
            cases[row['scenario']].append(row)
    if not cases:raise ValueError('No scenarios')
    for key,rows in cases.items():
        rows.sort(key=lambda r:r['month'])
        if [r['month'] for r in rows]!=list(range(1,7)) or len({r['collection_lag_months'] for r in rows})!=1:
            raise ValueError('Exactly months 1–6 and a constant lag per case: '+key)
    return dict(cases)

def calculate(rows):
    result=[];cash=ar=0
    for r in rows:
        n=r['month'];rev=r['units']*r['price_usd'];cost=r['units']*r['landed_cost_usd']
        expense=cost+r['overhead_usd']+r['launch_expense_usd']
        j=n-r['collection_lag_months']-1
        received=rows[j]['units']*rows[j]['price_usd'] if j>=0 else 0
        cash+=received-expense;ar+=rev-received
        result.append(dict(zip(OUTPUT,[r['scenario'],n,r['units'],rev,cost,rev-cost,rev-expense,received,expense,received-expense,cash,ar])))
    return result

def summary(rows):
    return {'revenue':sum(r['revenue'] for r in rows),'operating_profit':sum(r['operating_profit'] for r in rows),
            'funding_gap':max(0,-min(r['cumulative_cash'] for r in rows)),
            'ending_cash':rows[-1]['cumulative_cash'],'receivables':rows[-1]['receivables']}

def main():
    p=argparse.ArgumentParser();p.add_argument('--inputs',default='financial_inputs.csv');p.add_argument('--out',default='financial_output.csv');a=p.parse_args()
    rows=[r for case in read_inputs(a.inputs).values() for r in calculate(case)]
    with Path(a.out).open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=OUTPUT,lineterminator='\n');w.writeheader();w.writerows(rows)
    for case in read_inputs(a.inputs).values():print(case[0]['scenario'], summary(calculate(case)))

if __name__=='__main__':main()
