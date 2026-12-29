# Power BI practice / Power BI 实战
All data are fictional and derived from the Light-Year five-task delivery case at day 5. The archive is not a PBIX file. No Power BI Desktop execution is claimed. The two flat CSVs are a prepared task dimension plus an expense fact table. Tasks embeds a one-to-one budget and checkpoint from the earlier SQL/Python labs; Expenses includes five unique rows from the original ledger. A missing expense row means zero incurred only because the exercise stipulates a complete ledger.

1. Open Power BI Desktop on Windows. Import Tasks.csv and Expenses.csv via Text/CSV, choose Transform Data, ensure IDs/status/role are text and all numerical fields are whole numbers. Check 5 unique task IDs, 5 unique expense IDs, and no unmatched expense task IDs.
2. Apply changes. In Model view delete only automatically inferred *incorrect* relationships in this new exercise file; create Tasks[task_id] (one) to Expenses[task_id] (many), active, single-direction from Tasks.
3. Add each measure in measures.txt separately (not all at once). Format Spend Ratio as Percentage. Create four cards Budget, Incurred, Forecast, Delayed Open Tasks; a status slicer from Tasks; a clustered bar chart with Tasks[task_id], Budget and Forecast; a task table.
4. Select pending: budget 11,000 CNY, incurred 0, forecast 11,000; two delayed open tasks. Clear filter: 48,000 / 31,000 / 48,000; three delayed open tasks. Check your work against expected.json or run `python check.py` (standard Python library).
5. Save locally as PBIX. Add your own short decision memo and a screenshot; use synthetic data only.

中文：请用 Windows 的 Power BI Desktop 亲自导入两张模拟表，任务表单向过滤费用表。行数、金额和筛选结果以 expected.json 为核对依据。度量值逐条创建，不要一次整段粘贴。支出率不是利润率、项目完成率或超支概率。尚未完成但预测较基准延迟只是风险信号，不等于违约。浏览器中的交互示范不是 Power BI 引擎；实际 DAX 与 PBIX 尚需自己在 Desktop 验证。
