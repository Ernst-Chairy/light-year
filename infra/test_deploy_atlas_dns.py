import unittest
from unittest.mock import patch
from types import SimpleNamespace
import json
import deploy_atlas_dns as d
ZONE="/zones/z"
GOOD={"name":d.HOST,"type":"CNAME","content":d.TARGET,"proxied":False,"id":"new-record"}
def sim(routes=(),records=()):
    trace=[]
    def cf(method,path,token,body=None,content_type=None):
        trace.append((method,path,body))
        if path.startswith("/zones?"):return [{"name":d.DOMAIN,"status":"active","id":"z"}]
        if path==ZONE+"/workers/routes":return list(routes)
        if path.startswith(ZONE+"/dns_records?"):return list(records)
        raise AssertionError((method,path))
    return cf,trace
class DirectDNSTests(unittest.TestCase):
    def test_exact_binding(self):
        for text,want in [("301 http://atlas.light-year.space/",True),("308 https://atlas.light-year.space/",True),("200",False),("302 https://tlas.light-year.space/",False),("302 https://atlas.light-year.space.evil/",False),("301 https://atlas.light-year.space:443/",False),("301 https://atlas.light-year.space/other",False)]:
            with patch.object(d.subprocess,"run",return_value=SimpleNamespace(returncode=0,stdout=text)):
                self.assertEqual(d.bound_to_atlas(),want)
    def test_cached_root_requires_two_exact_known_paths(self):
        for responses,want in [
            (["200","301 http://atlas.light-year.space/editor.html","301 https://atlas.light-year.space/maps/world.svg"],True),
            (["200","301 http://atlas.light-year.space/editor.html","301 https://atlas.light-year.space.evil/maps/world.svg"],False),
            (["200","301 http://atlas.light-year.space/editor.html","404"],False),
            (["200","301 http://atlas.light-year.space/other","301 https://atlas.light-year.space/maps/world.svg"],False),
            (["302 http://universe.light-year.space/","301 http://atlas.light-year.space/editor.html","301 https://atlas.light-year.space/maps/world.svg"],False)]:
            with patch.object(d,"pages_response",side_effect=responses):
                self.assertEqual(d.bound_to_atlas(),want)
    def test_preflight(self):
        mock,trace=sim()
        with patch.object(d,"cf",side_effect=mock):self.assertEqual(d.preflight("dns"),(ZONE,[]))
        self.assertTrue(all(x[0]=="GET" for x in trace))
    def test_exact_existing_only(self):
        mock,trace=sim(records=[GOOD])
        with patch.object(d,"cf",side_effect=mock):self.assertEqual(d.preflight("dns"),(ZONE,[GOOD]))
        self.assertTrue(all(x[0]=="GET" for x in trace))
        for rec in ({**GOOD,"proxied":True},{**GOOD,"content":"www.light-year.space"},{**GOOD,"type":"TXT"}):
            mock,trace=sim(records=[rec])
            with patch.object(d,"cf",side_effect=mock),self.assertRaises(AssertionError):d.preflight("dns")
    def test_reject_worker(self):
        for pattern in (d.PATTERN,"*.light-year.space/*"):
            mock,tr=sim(routes=[{"pattern":pattern,"script":"other"}])
            with patch.object(d,"cf",side_effect=mock),self.assertRaises(AssertionError):d.preflight("dns")
            self.assertTrue(all(x[0]=="GET" for x in tr))
    def test_origin_not_bound_refuses_before_dns(self):
        with patch.dict(d.os.environ,{"CLOUDFLARE_API_TOKEN":"test"}),patch.object(d,"bound_to_atlas",return_value=False),patch.object(d,"cf") as cf,self.assertRaises(AssertionError):d.main()
        cf.assert_not_called()
    def test_create_only_exact_name_target_and_proxy(self):
        created={};stored={}
        def mock(method,path,token,body=None):
            if method=="GET" and path.startswith(ZONE+"/dns_records?"):return []
            if method=="GET" and path.endswith("workers/routes"):return []
            if method=="POST" and path==ZONE+"/dns_records":
                p=json.loads(body)
                self.assertEqual((p["name"],p["type"],p["content"],p["proxied"],p["ttl"]),(d.HOST,"CNAME",d.TARGET,False,300))
                stored.update(GOOD,comment=p["comment"]);return stored
            if method=="GET" and path==ZONE+"/dns_records/new-record":return stored
            if method=="DELETE":self.assertEqual(path,ZONE+"/dns_records/new-record");return {}
            raise AssertionError((method,path))
        with patch.object(d,"cf",side_effect=mock):
            self.assertEqual(d.create(ZONE,"dns",created),stored)
            self.assertEqual(created["id"],"new-record")
            d.rollback(ZONE,"dns",created)
    def test_no_unknown_delete(self):
        with patch.object(d,"cf",return_value={**GOOD,"comment":"different"}) as cf,self.assertRaises(AssertionError):d.rollback(ZONE,"dns",{"id":"new-record","comment":"ours"})
        self.assertEqual(cf.call_count,1)

if __name__=="__main__":unittest.main()
