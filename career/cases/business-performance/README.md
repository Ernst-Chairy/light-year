# Cross-border business performance | 跨境业务经营分析

Independent, reproducible learning case; public historical transaction data only. This is not a real employer engagement, nor a claim of the learner's prior employment or completed experience. No fabricated costs, profit, budgets, forecasts or simulated results.

## Source / 来源

Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. [DOI](https://doi.org/10.24432/C5BW33) · [Dataset](https://archive.ics.uci.edu/dataset/352/online-retail) · [Original download](https://archive.ics.uci.edu/static/public/352/online+retail.zip). CC BY 4.0. The analysis adapts the source with filtering, rounding, and aggregation. The raw source file and customer-level IDs are not republished.

数据为英国非实体零售商的真实历史交易（2010-12-01 至 2011-12-09），以英镑计价；客户所在地不等于实际发货目的地。这一匿名历史企业并非当代跨境电商企业的代表样本。数据不含实际成本、毛利、预算、物流与资金到账信息，不作相关推断。

## Reproduce / 复现

1. Download the original UCI ZIP and extract `Online Retail.xlsx` in a local working directory. SHA-256 for the extracted original XLSX: `43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d`.
2. Install dependencies: `python -m pip install pandas==2.2.3 openpyxl==3.1.5 "xlsxwriter>=3.2"`.
3. In this case directory run `python analyze.py "/path/Online Retail.xlsx"`; this generates `country-month.csv`, `summary.json`, and `business-performance.xlsx`. The CSV uses integer pence (divide by 100 for GBP).
4. Run `sqlite3 :memory: < queries.sql` using the SQLite CLI to independently query the aggregate. The Python pipeline additionally reconciles with SQLite in memory. Inspect formula cells in the workbook's Summary and Monthly sheets.
5. The complete-month dashboard uses Dec 2010 through Nov 2011. Dec 2011 remains in the CSV but is excluded from comparable figures because data ends Dec 9.

## Definitions / 口径

- Exclude exact duplicate rows (an explicit policy, not a proof of duplication). Retain missing customer IDs because distinct invoice numbers are present.
- Standard candidate merchandise code: five digits with optional trailing letters. Exclude all nonstandard codes, non-positive prices, and invoice/quantity direction mismatch. This reduces known fees and adjustment codes but is not a formal classification of goods.
- Sales: positive quantity on invoice not starting C; cancellation: negative quantity on C-prefixed invoice, valued in absolute pence. Net invoice value = sales − cancellations. This is **not audited financial revenue**, profit, cash collection, or a matched refund cohort.
- UK vs overseas customer country; "Unspecified" and "European Community" are unclassified rather than forced into overseas. Distinct positive invoice and distinct cancellation invoice counts are not customer counts. Each accepted invoice belongs to exactly one country and one month, so summed country-month invoice counts reconcile.
- Cancellation value / sales value measures contemporaneous invoice-value exposure, not the rate of returned orders.
- Each absolute line total is rounded to nearest penny, ties rounded up; then aggregated. No foreign exchange conversions have been applied.

## Interview defense / 面试复盘

Explain why the comparison uses complete months, demonstrate reconciliation using a SQL query and Excel formulas, distinguish gross transaction value from accounting revenue/profit, and describe the effect of changing duplicate and merchandise-filter policy. Before recommending actual market expansion, request cost by SKU, shipping/tax/FX, delivery destinations, cohorts, actual budget, product mix and market acquisition expense. The data supports prioritizing further investigation, not investment approval.

Only include the case in a résumé once you personally understand and can reproduce the workflow. Describe it as an independent public-data analysis, not actual employer work.
