"""Independent exact arithmetic and public pack provenance (not DAX execution)."""
import csv,io,json,zipfile,hashlib
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'career/cases/business-performance/company-quarter.csv'
archive=ROOT/'learn/power-bi/files/powerbi-quarterly.zip'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={'Quarter.csv','Financials.csv','source-company-quarter.csv','README.md','check.py','measures.txt','expected.json'}
    assert z.read('source-company-quarter.csv')==SRC.read_bytes()
    q=list(csv.DictReader(io.StringIO(z.read('Quarter.csv').decode())))
    f=list(csv.DictReader(io.StringIO(z.read('Financials.csv').decode())))
    expected=json.loads(z.read('expected.json'))
    assert len(q)==len(f)==len(expected['periods'])==19
    assert len({r['period_key'] for r in q})==19
    assert set(r['period_key'] for r in q)==set(r['period_key'] for r in f)
    measures=z.read('measures.txt').decode()
    assert measures.count('SELECTEDVALUE')==2 and measures.count('REMOVEFILTERS')==2
    assert measures.count("= Q - 4")==2
    assert len(measures.strip().split('\n\n'))==9
    assert 'DIVIDE([Gross Profit], [Revenue])' in measures
    source=list(csv.DictReader(io.StringIO(SRC.read_text())))
    for i,(r,dim,financial,result) in enumerate(zip(source,q,f,expected['periods'])):
        assert r['period']==dim['period']==result['period']
        for field in ('revenue','cogs','gross_profit','operating_profit','gmv'):assert financial[field]==r[field]
        assert int(financial['period_key'])==4*int(r['period'][:4])+int(r['period'][-1])
        revenue=int(r['revenue']);gross=int(r['gross_profit'])
        assert abs(Fraction(gross*100,revenue)-Fraction(result['margin_pct']))<Fraction(1,10**9)
        if i<4:
            assert result['prior_revenue'] is None and result['yoy_pct'] is None and result['margin_change_pp'] is None
        else:
            prev=source[i-4]; prior=int(prev['revenue'])
            assert result['prior_revenue']==prior
            assert abs(Fraction((revenue-prior)*100,prior)-Fraction(result['yoy_pct']))<Fraction(1,10**9)
            assert abs(100*(Fraction(gross,revenue)-Fraction(int(prev['gross_profit']),prior))-Fraction(result['margin_change_pp']))<Fraction(1,10**9)
    for r in expected['ytd']:
        subset=[row for row in source if row['period'][:4]==str(r['year']) and row['period'][-1] in '123']
        assert len(subset)==3
        rev=sum(int(row['revenue']) for row in subset);gross=sum(int(row['gross_profit']) for row in subset)
        assert rev==r['revenue'] and gross==r['gross_profit']
        assert abs(Fraction(100*gross,rev)-Fraction(r['weighted_margin_pct']))<Fraction(1,10**9)
print('Power BI: 19 exact real source quarter rows, 15 valid YoY, 4 blanks, both weighted 9-month margins, nine DAX measure texts and archive provenance verified.')
