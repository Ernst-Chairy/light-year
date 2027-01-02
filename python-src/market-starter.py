"""Complete these steps before checking solution.py."""
from pathlib import Path
import pandas as pd
raw=pd.read_csv(Path(__file__).resolve().parent/'market-data.csv')
print(raw.head())
print('Rows:',len(raw),'Nonmissing:',raw.value.count())
# TODO 1: Inspect the country/year/indicator grain, units, source date and missing values.
# TODO 2: Build the indicator-level coverage table; preserve missing and negative observations.
# TODO 3: Pivot to one country/year row; self-join manufacturing on exact prior calendar year.
# TODO 4: Compare 2025 manufacturing and latest common port observation (not a mixed-year ranking).
# TODO 5: Independently reconcile with SQLite and export evidence and a labelled plot.
