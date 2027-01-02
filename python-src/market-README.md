# Python · real market evidence / Python 真实市场数据
This is a frozen copy of the public Light-Year Career World Bank WDI snapshot:
https://career.light-year.space/cases/market-entry-project/market-data.csv
Five countries, nine indicators, 2010–2025, 720 country/year/indicator keys. 713 nonmissing values.
WDI sources and update/retrieval dates are retained in every original row. World Bank data: https://data.worldbank.org/ and https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation.
Use the same Python environment as the course (pandas and Matplotlib, SQLite is built in). Run starter.py first, then implement the five TODOs. Compare against solution.py and expected.json after doing the work.
Windows PowerShell:
  py -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt
  .\.venv\Scripts\python.exe starter.py
  .\.venv\Scripts\python.exe solution.py
  .\.venv\Scripts\python.exe solution.py --out output-2
The first run requires dependencies. Later analysis is offline. The reference refuses to overwrite an existing output directory. No remote execution in the webpage.
Do not impute missing values as zero. The negative Thailand 2020 FDI/GDP observation is retained. Manufacturing levels are constant 2015 USD; compute growth only against the exact preceding year's positive base. Port traffic in 2025 is unavailable for all five; use 2024 as common last available observation, separately dated, not a 2025 estimate. Do not invent business outcomes or infer market attractiveness from a single indicator.
