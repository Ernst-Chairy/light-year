"""Offline refresh invariants; source HTML is a synthetic schema fixture, never a copied page."""
from copy import deepcopy
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import subprocess,sys,tempfile,unittest
from refresh_matchday import FIXTURES,DETAILS,SOURCES,CODES,refresh,RefreshError

def clean(s): return escape(s,quote=True)
def score(v):return "–".join(map(str,v)) if v is not None else ""
def fake_sources(data):
    pl=[m for m in data["matches"] if m["competition"]=="premier-league"]
    lookup={(m["home"],m["away"]):m for m in pl}
    grid=['<meta charset="utf-8"><a id="unused"></a><div id="t-permalink"><a href="/w/index.php?oldid=10001">permanent</a></div><table><tr><th>Home \\ Away</th>']
    grid.extend(f"<th>{k}</th>" for k in CODES);grid.append("</tr>")
    for home in CODES.values():
        grid.append(f"<tr><th>{clean(home)}</th>")
        for away in CODES.values():grid.append("<td>"+("—" if away==home else score(lookup[(home,away)]["score"]["ft"]))+"</td>")
        grid.append("</tr>")
    grid.append("</table>")
    source_pl={"matches":[{"round":m["round"],"date":m["date"],"time":m.get("source_time"),"team1":m["home"],"team2":m["away"],"score":{k:v for k,v in m["score"].items() if k in ("ft","ht") and v is not None}} for m in pl]}
    boxes=['<meta charset="utf-8"><div id="t-permalink"><a href="/w/index.php?oldid=10002">permanent</a></div>'];summary=[]
    for n in range(1,9):
        rnd=f"Matchday {n}"
        games=[m for m in data["matches"] if m["competition"]=="champions-league" and m["round"]==rnd]
        boxes.append(f"<h3>{rnd}</h3>")
        summary.append('<table class="sports-series"><tr><th>Home team</th><th>Score</th><th>Away team</th></tr>')
        for m in games:
            s=score(m["score"]["ft"]) or "v"
            # Source matches use CET/CEST; convert stored equivalent UTC times.
            from datetime import datetime
            from zoneinfo import ZoneInfo
            t=datetime.fromisoformat(m["kickoff_utc"].replace("Z","+00:00")).astimezone(ZoneInfo("Europe/Paris")).strftime("%H:%M") if m["kickoff_utc"] else ""
            boxes.append(f'<div class="footballbox"><span class="dtstart">{m["date"]}</span><div class="ftime">{t}</div><table><tr><th class="fhome">{clean(m["home"])}</th><th class="fscore">{s}</th><th class="faway">{clean(m["away"])}</th></tr></table></div>')
            summary.append(f'<tr><td>{clean(m["home"])}</td><td>{s}</td><td>{clean(m["away"])}</td></tr>')
        summary.append("</table>")
    return {"pl":json.dumps(source_pl).encode(),"pl-wiki":"".join(grid).encode(),"ucl":"".join(summary+boxes).encode()}

class RefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(FIXTURES.read_text()); cls.overlay=json.loads(DETAILS.read_text())
        cls.now=datetime(2027,1,2,23,30,tzinfo=timezone.utc)
    def setUp(self):
        self.data=deepcopy(self.__class__.data);self.overlay=deepcopy(self.__class__.overlay)
        # Stable synthetic scheduled fixture even after this actual match is
        # played in future hourly refreshes. Do not alter the published data.
        m=next(m for m in self.data["matches"] if m["id"]=="premier-league-arsenal-ipswich-town")
        m.update(date="2027-01-02",kickoff_utc="2027-01-02T15:00:00Z",source_time="15:00",source_timezone="Europe/London",status="scheduled")
        m["score"]={"ft":None,"ht":None,"penalties":None,"extra_time":None};m["provenance"]["score"]=None;m["provenance"]["halftime"]=None
        self.overlay["matches"].pop(m["id"],None)
        self.base=deepcopy(self.data)
    def get(self,id):return next(m for m in self.data["matches"] if m["id"]==id)
    def observe(self,m,**extra):
        return dict(id=m["id"],home_id=m["home_id"],away_id=m["away_id"],competition=m["competition"],source_name="Premier League official factual test",source_url="https://www.premierleague.com/en/news/test-only",**extra)
    def test_real_jan1_and_no_change(self):
        m=self.get("premier-league-leeds-united-everton")
        self.assertEqual(m["score"]["ft"],[3,1]);self.assertEqual(m["score"]["ht"],[3,0]);self.assertEqual(m["status"],"finished")
        self.assertEqual(m["kickoff_utc"],"2027-01-01T20:00:00Z")
        self.assertIn("premierleague.com",m["reference_url"])
        out,changes=refresh(self.data,self.overlay,fake_sources(self.data),now=self.now)
        self.assertEqual(changes,[]);self.assertEqual(out,self.base);self.assertEqual(self.data,self.base)
    def test_licensed_matrix_result_and_idempotence(self):
        m=self.get("premier-league-arsenal-ipswich-town")
        self.assertEqual(m["status"],"scheduled")
        after=deepcopy(self.data);next(x for x in after["matches"] if x["id"]==m["id"])["score"]["ft"]=[2,1]
        src=fake_sources(after)
        out,changes=refresh(self.data,self.overlay,src,now=self.now)
        x=next(x for x in out["matches"] if x["id"]==m["id"])
        self.assertEqual(x["score"]["ft"],[2,1]);self.assertIsNone(x["score"]["ht"])
        self.assertEqual(x["status"],"finished");self.assertTrue(changes)
        again,second=refresh(out,self.overlay,src,now=self.now);self.assertEqual(second,[]);self.assertEqual(again,out)
        self.assertEqual(self.data,self.base)
    def test_official_postponement_and_reschedule(self):
        m=self.get("premier-league-arsenal-ipswich-town")
        postponement=self.observe(m,status="postponed")
        out,changes=refresh(self.data,self.overlay,official=[postponement],now=self.now)
        x=next(x for x in out["matches"] if x["id"]==m["id"]);self.assertEqual(x["status"],"postponed");self.assertIsNone(x["score"]["ft"])
        reschedule=self.observe(m,status="scheduled",date="2027-01-09",time="15:00",timezone="Europe/London")
        out,changes=refresh(out,self.overlay,official=[reschedule],now=self.now)
        x=next(x for x in out["matches"] if x["id"]==m["id"]);self.assertEqual(x["kickoff_utc"],"2027-01-09T15:00:00Z");self.assertEqual(x["status"],"scheduled")
    def test_protected_score_conflict(self):
        matchid=next(iter(self.overlay["matches"]));m=self.get(matchid)
        o=self.observe(m,status="finished",ft=[99,99])
        with self.assertRaises(RefreshError):refresh(self.data,self.overlay,official=[o],now=self.now)
        self.assertEqual(self.data,self.base)
    def test_sources_conflict_and_failure_keep_original(self):
        src=fake_sources(self.data)
        raw=json.loads(src["pl"]);target=next(m for m in raw["matches"] if m["team1"]=="Leeds United" and m["team2"]=="Everton")
        target["score"]["ft"]=[9,9];src["pl"]=json.dumps(raw).encode()
        with self.assertRaises(RefreshError):refresh(self.data,self.overlay,src,now=self.now)
        self.assertEqual(self.data,self.base)
        src=fake_sources(self.data);src["pl-wiki"]=b"<html>blocked or source changed</html>"
        with self.assertRaises(RefreshError):refresh(self.data,self.overlay,src,now=self.now)
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);fixtures=d/"fixtures.json";fixtures.write_bytes(FIXTURES.read_bytes());before=fixtures.read_bytes()
            for k,v in src.items():(d/(k+(".json" if k=="pl" else ".html"))).write_bytes(v)
            result=subprocess.run([sys.executable,str(Path(__file__).with_name("refresh_matchday.py")),"--source-dir",str(d),"--fixtures",str(fixtures),"--write"],capture_output=True)
            self.assertNotEqual(result.returncode,0);self.assertEqual(fixtures.read_bytes(),before)
    def test_future_score_identity_and_draw(self):
        m=self.get("premier-league-arsenal-ipswich-town")
        early=datetime(2027,1,2,10,tzinfo=timezone.utc)
        with self.assertRaises(RefreshError):refresh(self.data,self.overlay,official=[self.observe(m,status="finished",ft=[1,1])],now=early)
        wrong=self.observe(m,status="scheduled");wrong["home_id"]="everton"
        with self.assertRaises(RefreshError):refresh(self.data,self.overlay,official=[wrong],now=self.now)
        draw=dict(id="fa-cup-manchester-city-everton-test-round",home_id="manchester-city",away_id="everton",competition="fa-cup",round="Test round",date="2027-03-01",time="19:45",timezone="Europe/London",status="scheduled",source_name="FA test fixture",source_url="https://www.thefa.com/test-only")
        out,changes=refresh(self.data,self.overlay,official=[draw],now=self.now)
        self.assertEqual(len(out["matches"]),len(self.data["matches"])+1)
        x=next(x for x in out["matches"] if x["id"]==draw["id"]);self.assertIsNone(x["score"]["ft"]);self.assertEqual(x["focus"],["manchester-city"])
        again,second=refresh(out,self.overlay,official=[draw],now=self.now);self.assertEqual(second,[]);self.assertEqual(again,out)
if __name__=="__main__":unittest.main()
