# SQL for business delivery
The course uses SQLite 3.25+ queries, the same four fictional tables from pm-src, plus a derived task_status checkpoint and normalized dependencies table. The day-5 snapshot explicitly assumes A and C done, B in progress, D/E pending, and the confirmed three-day supplier slip. Dates are elapsed workdays, money CNY. Never present the synthetic project as real employment.
- snapshot.csv defines the sample checkpoint; actual_finish blank means not completed, not zero.
- queries.py contains executable examples, independently expected rows, and bilingual explanations.
- run_sql.py is a local Python standard-library practice shell. It initializes the bundled synthetic schema in memory, thereafter restricts to read-only queries. No network, accounts or persistent personal records.
- scripts/build_sql.py generates the schema, queries and pages, runs each answer in SQLite, checks against PM amounts and tests the independent answers; --check enforces deterministic bytes.

## Fourth lesson: actual quarterly reporting
- quarterly.py reads the existing public career/cases/business-performance/company-quarter.csv (19 actual Global-e quarters, USD thousands) and retains each observation’s report URL/period/comparative flag. It constructs a separate seed and six original queries, independently verifies every expected row with Decimal, and generates a short bilingual management brief. A temporary filter of 2025Q2 demonstrates the LAG pitfall; the underlying source has no missing quarter.
- The existing run_sql.py default remains rollout.sql; `python run_sql.py quarterly` selects only quarterly.sql. Both fixed datasets are loaded into a new in-memory database and afterward restricted to read-only queries. No invented transactions, investment advice, or personal records.

## Fifth lesson: real market evidence
- market.py reads the existing public career/cases/market-entry-project/market-data.csv, 720 country-year-indicator keys (713 observed, seven NULL) across five Southeast Asian countries in 2010–2025. Three separate normalized tables, row provenance, five original SQL queries validated against independent Decimal calculations. Compare port traffic at the common 2024 year, exact-calendar real manufacturing growth, and negative FDI without inventing missing values. `python run_sql.py market` selects only the separate WDI seed; the original two datasets remain unchanged.
