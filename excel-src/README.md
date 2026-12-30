# Excel for business / 商业分析 Excel
All CSV records are invented, not company records or personal information. Orders contain an exact duplicate, an unmatched SKU and a cancelled order for explicit reconciliation practice. All money is assumed to be USD; unit cost is fixed for the simplified case and excludes non-product operating expenses.
Build and independently verify the lessons with `python scripts/build_excel.py` and `python scripts/build_excel.py --check`. The source CSVs are the single truth for public downloads and computed answers. No web uploads or student record storage.

## Offline workbook pair
The two generated XLSX files reuse the exact same source CSVs. Practice contains blank answer grids; Reference includes editable formulas, cached independent calculations, reviewed exclusions and a chart. The workbook intentionally does not prebuild a PivotTable or automatically reselect changed populations. Install `excel-src/requirements.txt` and run `python scripts/build_excel_workbooks.py` (or `--check`). The reader verifies both formula and cached result views; native desktop Excel execution is not claimed.

## Learning resource guide
The independent `/learn/excel/resources/` room connects short Chinese videos and illustrated Excel Easy tutorials to four original practice stages, starting with a thirty-minute session. Microsoft Support is retained only as an optional syntax reference. External examples and files are not copied or hosted here. The original workbooks and their calculations are unchanged.
