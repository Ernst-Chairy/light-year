"""Verify the published chapter structure, math semantics and worked exercise coverage."""
from pathlib import Path
from html.parser import HTMLParser
from math import exp,log,sqrt,isclose
from fractions import Fraction
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]/"learn/non-life"
GROUPS={"models":["frequency","severity","contract","aggregate","simulation"],"inference":["mle","fit","bayes"],"ratemaking":["utility","rating"],"credibility":["limited","buhlmann"]}

class Page(HTMLParser):
    def __init__(self,path):
        super().__init__();self.count=Counter();self.ids=[];self.weight=0;self.chapter=[];self.math_display=0
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self,tag,attrs):
        a=dict(attrs);classes=a.get("class","").split()
        self.count.update(classes+[tag])
        if "id" in a:self.ids.append(a["id"])
        if "done-check" in classes:self.weight+=int(a["data-weight"])
        if tag=="math" and a.get("display")=="block":self.math_display+=1
        if tag=="annotation" and a.get("encoding")=="application/x-tex":self.count["tex-source"]+=1

def run():
    total=Counter();weight=0;ids=[]
    overview=Page(ROOT/"index.html")
    assert overview.count["unit-card"]==4 and overview.count["course"]==0
    assert overview.count["practice-card"]==0 and overview.count["math"]==0
    assert Page(ROOT/"chapters/index.html").count["course"]==12
    assert len(list(ROOT.rglob("index.html")))==54
    for unit,lessons in GROUPS.items():
        assert Page(ROOT/unit/"index.html").count["category-card"]==len(lessons)
        for lesson in lessons:
            folder=ROOT/unit/lesson
            page=Page(folder/"index.html");weight+=page.weight
            assert page.count["practice-card"]==0 and page.count["lesson-path"]==1
            assert page.count["done-check"]==1 and "concept" in page.ids
            fp=Page(folder/"formulas/index.html")
            assert fp.count["math"]>=3 and fp.count["practice-card"]==0
            pp=Page(folder/"practice/index.html")
            assert pp.count["practice-card"]==3 and pp.count["teaching-steps"]>=3
            assert pp.count["math"]>=10 and pp.count["done-check"]==0
            ids += [i for i in pp.ids if i.startswith("work-")]
            for path in folder.rglob("index.html"):
                part=Page(path);count=part.count
                assert len(part.ids)==len(set(part.ids)),path
                assert count["code"]==0 and count["math"]==count["tex-source"]==count["katex"],path
                assert part.math_display==count["katex-display"],path
                total.update(count)
    assert weight==100 and len(ids)==len(set(ids))==36
    assert total["practice-card"]==36 and total["visual-chart"]==6 and total["calc"]==3
    assert total["mfrac"]>100 and total["msqrt"]>0 and total["msup"]>100
    assert total["math"]==309
    assert Page(ROOT/"practice/index.html").count["link-list"]==12
    assert Page(ROOT/"tools/index.html").count["resource-grid"]==2
    assert len(list((ROOT/"katex/fonts").glob("*.woff2")))==20
    assert all(x.read_bytes()[:4]==b"wOF2" for x in (ROOT/"katex/fonts").glob("*.woff2"))
    assert "MIT" in (ROOT/"katex/LICENSE.txt").read_text()
    assert "SIL OPEN FONT LICENSE" in (ROOT/"katex/FONT-LICENSE.txt").read_text()
    # Independent arithmetic for representative new derivations and retained
    # answers across all 12 modules. These are original inputs, not private data.
    assert isclose(1-.88**40,.993984013043)
    assert isclose(800*exp(-.5),485.22452777)
    assert isclose(500*(exp(-.4)-exp(-1)),151.22030243)
    assert 3*(100**2+200**2)==150000
    assert isclose(-400*log(.25),554.51774445)
    assert sum([0,1,0,2,1])/5==.8 and 1800/3==600
    assert sum((o-e)**2/e for o,e in zip([30,40,30],[25,50,25]))==4
    assert isclose(max(max(i/3-u,u-(i-1)/3) for i,u in enumerate([.1,.45,.9],1)),7/30)
    assert Fraction(13*14,20*21)==Fraction(13,30)
    assert Fraction(2+3,2+4+10)==Fraction(5,16)
    assert Fraction(11*12,16*17)==Fraction(33,68)>Fraction(11,16)**2
    assert isclose(1000-1000**.75*400**.25,204.72927123)
    assert isclose((330+20)/(1-.20-.05),466.6666666667)
    average=Fraction(4,10)*1+Fraction(6,10)*Fraction(12,10)
    multiplier=Fraction(12,10)/average
    assert average==Fraction(28,25) and multiplier==Fraction(15,14)
    assert 112000*multiplier==120000==112000/(1/multiplier)
    assert "rate-level" in Page(ROOT/"ratemaking/rating/rate-level/index.html").ids
    assert isclose((1.645/.05)**2*(1+.6**2),1472.0776)
    assert (3*800+4*600)/7==4800/7 and (15*3+7)/16==3.25
    print(f"54 actual course pages, 12 reviewed modules, 36 original problems, {total['math']} static KaTeX expressions with accessible MathML and TeX source, 6 labs and 3 calculators verified.")

if __name__=="__main__":run()
