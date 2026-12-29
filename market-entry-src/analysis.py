"""Reproducible four-market screening from a fixed WDI snapshot.

This is an educational macro baseline, not a product demand estimate.
No UN Comtrade data are included or downloaded by this script.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
import sqlite3
from pathlib import Path
import pandas as pd

COUNTRIES={"IDN":"Indonesia","MYS":"Malaysia","THA":"Thailand","VNM":"Viet Nam"}
YEARS=range(2022,2026)
METRICS={"NY.GDP.MKTP.CD":"gdp_usd","NY.GDP.MKTP.KD.ZG":"gdp_growth_pct",
         "NV.IND.MANF.CD":"manufacturing_usd","SP.POP.TOTL":"population"}
RETRIEVED="2026-12-30"
PRODUCT="841370"

def normalize(path):
    meta,records=json.loads(Path(path).read_text(encoding="utf-8"))
    if meta["pages"]!=1 or meta["total"]!=len(records):
        raise ValueError("Incomplete paginated snapshot")
    rows=[]
    for r in records:
        iso,year,code=r["countryiso3code"],int(r["date"]),r["indicator"]["id"]
        if iso not in COUNTRIES or year not in YEARS or code not in METRICS:
            raise ValueError("Unexpected series, year or country")
        val=r["value"]
        if val is not None and (not isinstance(val,(int,float)) or isinstance(val,bool) or not math.isfinite(val)):
            raise ValueError("Non-numeric value")
        rows.append((iso,year,code,val,r.get("obs_status","")))
    long=pd.DataFrame(rows,columns=["iso3","year","indicator","value","obs_status"])
    if long.duplicated(["iso3","year","indicator"]).any():
        raise ValueError("Nonunique country-year-indicator")
    expected=pd.MultiIndex.from_product([COUNTRIES,YEARS,METRICS],names=["iso3","year","indicator"])
    present=pd.MultiIndex.from_frame(long[["iso3","year","indicator"]])
    if len(present.difference(expected)) or len(expected.difference(present)):
        raise ValueError("Missing record keys; do not interpret as zero")
    long=long.sort_values(["iso3","year","indicator"]).reset_index(drop=True)
    for c in ("NY.GDP.MKTP.CD","NV.IND.MANF.CD","SP.POP.TOTL"):
        if (long.loc[long.indicator==c,"value"].dropna()<=0).any():
            raise ValueError("Expected positive amount or observed population")
    wide=long.pivot(index=["iso3","year"],columns="indicator",values="value").rename(columns=METRICS).reset_index()
    wide.columns.name=None
    wide["country"]=wide.iso3.map(COUNTRIES)
    wide["manufacturing_share_pct"]=100*wide.manufacturing_usd/wide.gdp_usd
    wide["gdp_per_capita_usd"]=wide.gdp_usd/wide.population
    wide=wide[["iso3","country","year","gdp_usd","gdp_growth_pct","manufacturing_usd","population",
               "manufacturing_share_pct","gdp_per_capita_usd"]].sort_values(["iso3","year"])
    with sqlite3.connect(":memory:") as db:
        long.to_sql("wdi",db,index=False,if_exists="fail")
        actual=pd.read_sql_query("""SELECT iso3,year,
         MAX(CASE WHEN indicator='NY.GDP.MKTP.CD' THEN value END) AS gdp_usd,
         MAX(CASE WHEN indicator='NY.GDP.MKTP.KD.ZG' THEN value END) AS gdp_growth_pct,
         MAX(CASE WHEN indicator='NV.IND.MANF.CD' THEN value END) AS manufacturing_usd,
         MAX(CASE WHEN indicator='SP.POP.TOTL' THEN value END) AS population
         FROM wdi GROUP BY iso3,year ORDER BY iso3,year""",db)
        pd.testing.assert_frame_equal(wide[actual.columns].reset_index(drop=True),actual,check_dtype=False)
    return meta,long,wide

def local_trade(path):
    """Read the user's own authorised local records. Blank values stay missing."""
    d=pd.read_csv(path,dtype={"iso3":"string","hs_version":"string","hs6":"string","flow":"string","partner":"string","source_ref":"string","source_date":"string"})
    keys=["iso3","year","hs_version","hs6","flow","partner"]
    if d[keys].isna().any().any() or d.duplicated(keys).any():
        raise ValueError("Missing or duplicate trade keys")
    if not d.iso3.isin(COUNTRIES).all() or not d.year.isin([2023,2024,2025]).all():
        raise ValueError("Unexpected reporting geography or year")
    if not (d.hs_version.eq("HS2017") & d.hs6.eq(PRODUCT) & d.flow.eq("IMPORT") & d.partner.eq("WORLD")).all():
        raise ValueError("This template uses only the same edition, commodity, flow and world total")
    expected={(c,y) for c in COUNTRIES for y in [2023,2024,2025]}
    if set(zip(d.iso3,d.year)) != expected:
        raise ValueError("Keep all country-year rows, using blanks for unavailable values")
    d["value_usd"]=pd.to_numeric(d.value_usd,errors="raise")
    observed=d.value_usd.notna()
    if not d.value_usd.dropna().map(math.isfinite).all() or (d.value_usd.dropna()<0).any():
        raise ValueError("Negative import value")
    if d.loc[observed,["source_ref","source_date"]].isna().any().any():
        raise ValueError("Observed trade amounts need provenance")
    if observed.any():
        pd.to_datetime(d.loc[observed,"source_date"],format="%Y-%m-%d",errors="raise")
    return d.sort_values(["iso3","year"])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot",type=Path,default=Path(__file__).resolve().parent/"wdi_snapshot.json")
    parser.add_argument("--trade",type=Path,default=Path(__file__).resolve().parent/"trade_template.csv")
    parser.add_argument("--out",type=Path,default=Path("market-output"))
    args=parser.parse_args()
    if args.out.exists():parser.error("Output directory exists; choose a new --out")
    meta,long,wide=normalize(args.snapshot);trade=local_trade(args.trade)
    # Report coverage separately; no scoring or recommendation when product evidence is missing.
    coverage=trade.groupby("iso3",as_index=False).agg(observed=("value_usd","count"),expected=("year","size"))
    args.out.mkdir(exist_ok=False)
    long.to_csv(args.out/"macro_long.csv",index=False,encoding="utf-8-sig")
    wide.to_csv(args.out/"macro_wide.csv",index=False,encoding="utf-8-sig")
    coverage.to_csv(args.out/"trade_coverage.csv",index=False,encoding="utf-8-sig")
    (args.out/"source_log.json").write_text(json.dumps({"wdi_lastupdated":meta["lastupdated"],"retrieved":RETRIEVED,
      "license":"CC BY 4.0 plus World Bank Dataset Terms","source":"World Development Indicators",
      "api":"https://api.worldbank.org/v2/country/VNM;IDN;THA;MYS/indicator/NY.GDP.MKTP.CD;NY.GDP.MKTP.KD.ZG;NV.IND.MANF.CD;SP.POP.TOTL?source=2&date=2022:2025&format=json&per_page=100",
      "trade":"local only; no UN Comtrade values distributed"},indent=2)+"\n",encoding="utf-8")
    print(wide.loc[wide.year==2025].to_string(index=False));print(coverage.to_string(index=False))
    print("SQLite/pandas: PASS. Product data require independent verification.")

if __name__=="__main__":
    main()
