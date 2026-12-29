# SQL for business delivery
The course uses SQLite 3.25+ queries, the same four fictional tables from pm-src, plus a derived task_status checkpoint and normalized dependencies table. The day-5 snapshot explicitly assumes A and C done, B in progress, D/E pending, and the confirmed three-day supplier slip. Dates are elapsed workdays, money CNY. Never present the synthetic project as real employment.
- snapshot.csv defines the sample checkpoint; actual_finish blank means not completed, not zero.
- queries.py contains executable examples, independently expected rows, and bilingual explanations.
- run_sql.py is a local Python standard-library practice shell. It initializes the bundled synthetic schema in memory, thereafter restricts to read-only queries. No network, accounts or persistent personal records.
- scripts/build_sql.py generates the schema, queries and pages, runs each answer in SQLite, checks against PM amounts and tests the independent answers; --check enforces deterministic bytes.
