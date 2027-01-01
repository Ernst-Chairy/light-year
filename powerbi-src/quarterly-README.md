# Global-e real financial report practice / 真实财报 Power BI 练习

All values here are publicly reported operating/financial data, USD thousands.
The frozen original is the existing public Career case source-company-quarter.csv:
https://career.light-year.space/cases/business-performance/company-quarter.csv
See that file's per-period issuer source URL and release/comparative columns.
Coverage: 2022Q1–2026Q3, 19 quarterly financial statements. No 2026Q4.
The 2022 records cite issuer 2023 comparable-period reports, not a point-in-time trading feed.
Financials.csv is an exact subset, with an added integer key (year × 4 + quarter).
Quarter.csv is a continuous quarter dimension covering these 19 observations only.
No missing-quarter imputation, no fictional company, no user information.

1. Power BI Desktop (Windows): import Quarter.csv and Financials.csv as named
   tables Quarter and Financials. Set period_key, year, quarter, and all financial
   values to whole number; period to text. Sort Quarter[period] by period_key.
2. Build active single-direction one-to-many Quarter[period_key] (1) to
   Financials[period_key] (*). Current fact has one row per key. If auto detection
   makes it one-to-one, explicitly select one-to-many with Quarter on the one
   side; verify unique dimension and exact matching keys.
3. Create each DAX measure separately using measures.txt. In a quarter slicer
   choose one quarter. Revenue etc. are USD thousands; Gross Margin,
   Operating Margin and Revenue YoY should format as Percentage. Gross Margin
   Change pp is a decimal number, not percentage formatting.
4. Make a revenue column chart and gross margin line/secondary-axis chart by
   Quarter[period], separate labelled units; add selected-quarter cards and a
   table of all 19 periods. Use a single-select slicer. For a first-year quarter
   or multi-period context, YoY and margin change are BLANK, not zero.
5. For a separate Q1–Q3 comparison, use year plus quarter filters (1,2,3).
   Compare sums and the ratio of sums, not averages of quarterly margins.
   2026 is incomplete; do not label the difference full-year growth.
6. Run python check.py (Python standard library) and compare expected.json
   independently. It checks SQLite results, not actual DAX execution.
   Save your own local PBIX only after recreating and checking the report.

No PBIX is supplied. Desktop/DAX engine has not been run in this environment.
The browser is an independent reference exhibit, not Power BI itself.
Use issuer statements/rules for interpretation; this is a training exercise.
