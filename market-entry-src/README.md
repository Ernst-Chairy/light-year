# Southeast Asian market entry: evidence lab
## 东南亚市场进入：证据实验室

Research question: Which of Indonesia, Malaysia, Thailand and Viet Nam warrants deeper primary research for a hypothetical industrial centrifugal-pump distributor? This is a training project, not real market entry advice.

The World Bank: World Development Indicators: GDP current USD (NY.GDP.MKTP.CD), real GDP annual growth (NY.GDP.MKTP.KD.ZG), manufacturing value added current USD (NV.IND.MANF.CD), total population (SP.POP.TOTL). Source providers: national statistical offices and/or central banks, OECD national accounts and World Bank staff estimates for GDP; national statistics, central banks and World Bank estimates for manufacturing; UN Population Division, NSOs, Eurostat and UN Statistics Division for population. The four indicator pages state CC BY 4.0. Retrieved 2026-12-30, WDI response lastupdated 2026-12-16. Values unchanged in the original JSON; tabulation and derived ratios are adaptations.
- https://www.worldbank.org/ext/en/legal/terms-conditions/datasets
- https://creativecommons.org/licenses/by/4.0/
- https://data.worldbank.org/indicator/NY.GDP.MKTP.CD
- https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG
- https://data.worldbank.org/indicator/NV.IND.MANF.CD
- https://data.worldbank.org/indicator/SP.POP.TOTL

No product-specific import values are distributed. The UN Comtrade license restricts reproduction and redistribution, while a documented public preview and downloads are available for permitted personal use. See https://comtrade.un.org/en/license-agreement and https://comtrade.un.org/en/trade-statistics. Check terms before using or publishing records; retain any authorised product data locally, do not commit credentials or licensed trade data to a public repository.
The blank trade template is original, not a data extract; missing values remain missing. Use HS 2017 code 841370 for centrifugal pumps for liquids not otherwise specified (https://unstats.un.org/unsd/classifications/Econ/Structure/Detail/EN/2089/841370). Classification is a statistical category, not a specific product model. Reporter = country, flow = imports, partner = world, year 2023/2024/2025, USD. Do not sum bilateral rows with world. Confirm coverage and import valuation, any revisions and converted classification. Record source and retrieval date for your authorised data. Do not confuse trade value with attainable sales.

## Local practice

Extract into a fresh folder, use Python 3.10–3.13 and pandas 2.2.3:
```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analysis.py
```
On macOS/Linux use .venv/bin/python for the last two commands. The reference performs no network requests; rerun with a new `--out` directory. If extending with trade data you are permitted to use, copy the blank template to your own file (do not overwrite the original) and run with `--trade your-local-file.csv --out second-output`. No product numbers in the default report. It checks keys, dimensions, provenance, missing/free data and produces a coverage report; it does not claim all trade values are present or correct.

Output: macro_long.csv, macro_wide.csv, trade_coverage.csv, source_log.json. The macro table reproduces the SQL conditional aggregation and compares row values with pandas. Import the CSVs into Excel or Power BI and compare original values and ratios. WDI is revisable; frozen 2022–25 values are historical, not forecasts; nominal USD changes reflect prices and exchange rates. Manufacturing value added is not imports, turnover or pump demand. Any ranking is a macro lens, not a decision rule.

## Financial scenario lab / 财务模型练习

The fictional USD inputs are independent of WDI or product-level evidence. One row per scenario-month, 24 rows in four cases (base, upside, downside, lag-only). No assumed real exchange rate, price quote, orders, market share or loan offer. Unit landed cost is an all-in fictional USD cost paid at shipment, and overhead and launch expense are paid and expensed in the indicated month. Revenue is recognised on shipment; whole-month collection lag is constant within each scenario, with no defaults. Six-month horizon, zero opening cash/AR, no inventory, tax, financing or capex. Month-end shortfall omits intra-month liquidity risk.

Run `python financial_model.py` (Python standard library; no network); it exports financial_output.csv without overwriting existing files. Compare to financial_reference.csv. Copy financial_inputs.csv to a new file before changing prices, volumes or payment terms and use `python financial_model.py --inputs my_inputs.csv --out my_output.csv`. Base: revenue 234,000; operating profit 34,000; maximum month-end shortfall 39,000; ending cash −20,000; AR 54,000. Lag-only: same profit, maximum shortfall 78,500. Independently verify cash equals profit minus AR. Build your Excel version using the seven input columns excluding scenario, and link these assumptions to evidence requirements rather than treating them as forecasts.
