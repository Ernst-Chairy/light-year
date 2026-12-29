import unittest
from unittest.mock import patch
import json
import deploy_finance as d

ZONE="/zones/z"
ROUTES=[{"pattern":"learn.light-year.space/*","script":"previous-worker"}]
RECORD={"name":d.HOST,"type":"CNAME","content":"www.light-year.space","proxied":True,"id":"new-dns"}
SIBLING={"name":"learn."+d.DOMAIN,"type":"CNAME","content":"www.light-year.space","proxied":True}
ROUTE={"pattern":d.PATTERN,"script":d.SCRIPT,"id":"new-route"}

def mock_api(routes=ROUTES, records=None, workers=None):
    calls=[]
    def cf(method,path,token,body=None,content_type=None):
        calls.append((method,path,body))
        if path.startswith("/zones?"):return [{"name":d.DOMAIN,"status":"active","id":"z","account":{"id":"a"}}]
        if path==ZONE+"/workers/routes" and method=="GET":return routes
        if path==ZONE+"/dns_records?name="+d.HOST:return records or []
        if path=="/accounts/a/workers/scripts":return workers or []
        raise AssertionError((method,path))
    return cf,calls

class TestFinanceDeployment(unittest.TestCase):
    def test_preflight_is_readonly(self):
        api,calls=mock_api()
        with patch.object(d,"cf",side_effect=api):
            self.assertEqual(d.preflight("dns","scripts",b"src"),(ZONE,"/accounts/a/workers/scripts/"+d.SCRIPT,False))
        self.assertTrue(all(x[0]=="GET" for x in calls))
    def test_refuse_conflicting_existing_state(self):
        for opts in ({"routes":[{"pattern":d.PATTERN,"script":"other"}]},
                     {"routes":[{"pattern":"*.light-year.space/*","script":"other"}]},
                     {"records":[RECORD]},{"workers":[{"id":d.SCRIPT}]}):
            api,calls=mock_api(**opts)
            with patch.object(d,"cf",side_effect=api),patch.object(d,"confirmed_source",return_value=False), self.assertRaises(AssertionError):d.preflight("dns","scripts",b"src")
            self.assertTrue(all(x[0]=="GET" for x in calls))
    def test_reuse_only_exact_unattached_script(self):
        api,calls=mock_api(workers=[{"id":d.SCRIPT}])
        with patch.object(d,"cf",side_effect=api),patch.object(d,"confirmed_source",return_value=True):
            self.assertEqual(d.preflight("dns","scripts",b"src"),(ZONE,"/accounts/a/workers/scripts/"+d.SCRIPT,True))
        with patch.object(d,"cf",side_effect=api),patch.object(d,"confirmed_source",return_value=False),self.assertRaises(AssertionError):
            d.preflight("dns","scripts",b"src")
        api,calls=mock_api(routes=[{"pattern":"other.light-year.space/*","script":d.SCRIPT}],workers=[{"id":d.SCRIPT}])
        with patch.object(d,"cf",side_effect=api),patch.object(d,"confirmed_source",return_value=True),self.assertRaises(AssertionError):
            d.preflight("dns","scripts",b"src")
    def test_origin_failure_performs_no_writes(self):
        with patch.dict(d.os.environ,{"CLOUDFLARE_API_TOKEN":"dns","CLOUDFLARE_API_TOKEN_SCRIPTS":"script"}),patch.object(d,"origin_ready",return_value=False),patch.object(d,"cf") as cf,self.assertRaises(AssertionError):
            d.main()
        cf.assert_not_called()
    def test_create_and_rollback_confirmed_exact_ids(self):
        created={};writes=[];stored={}
        def api(method,path,token,body=None,content_type=None):
            if method=="GET" and path==ZONE+"/workers/routes":return []
            if method=="GET" and path==ZONE+"/dns_records?name=learn."+d.DOMAIN:return [SIBLING]
            if method=="GET" and path.startswith(ZONE+"/dns_records?"):return []
            if method=="POST":
                writes.append((method,path));p=json.loads(body)
                if path.endswith("dns_records"):
                    self.assertEqual(p["name"],d.HOST);self.assertEqual(p["content"],SIBLING["content"]);stored.update(RECORD,comment=p["comment"]);return stored
                self.assertEqual(p,{"pattern":d.PATTERN,"script":d.SCRIPT});return ROUTE
            if method=="GET":return stored if "dns_records" in path else ROUTE
            if method=="DELETE":writes.append((method,path));return {}
            raise AssertionError((method,path))
        with patch.object(d,"cf",side_effect=api):
            d.create_route(ZONE,"dns",created)
            d.rollback(ZONE,"dns",created)
        self.assertEqual(writes,[("POST",ZONE+"/dns_records"),("POST",ZONE+"/workers/routes"),
           ("DELETE",ZONE+"/dns_records/new-dns"),("DELETE",ZONE+"/workers/routes/new-route")])
    def test_mismatch_cannot_delete(self):
        with patch.object(d,"cf",return_value={**RECORD,"comment":"unrelated"}) as cf,self.assertRaises(AssertionError):
            d.rollback(ZONE,"dns",{"dns":"record","comment":"ours"})
        self.assertEqual(cf.call_count,1)

if __name__=="__main__":unittest.main()
