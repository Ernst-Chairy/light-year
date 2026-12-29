"""Offline tests for the only authorized host-addition scope. No real API calls."""
import unittest
from unittest.mock import patch
import json
import deploy_subdomain_router as deploy

ZONE="/zones/test-zone"
PATH="/accounts/test-account/workers/scripts/"+deploy.WORKER
OLD_ROUTES=[{"pattern": h+"."+deploy.DOMAIN+"/*", "script":deploy.WORKER,"id":h} for h in deploy.OLD_HOSTS]
NEW_ROUTE={"pattern":deploy.CAREER_PATTERN,"script":deploy.WORKER,"id":"new-route"}
SIBLING={"name":"learn."+deploy.DOMAIN,"type":"CNAME","content":"www."+deploy.DOMAIN,"proxied":True}
def api(routes=None, records=None, sibling=None):
    calls=[]
    def call(method,path,token,body=None,content_type="application/json"):
        calls.append((method,path,body))
        if path.startswith("/zones?"):return [{"name":deploy.DOMAIN,"status":"active","id":"test-zone","account":{"id":"test-account"}}]
        if path=="/accounts/test-account/workers/scripts":return [{"id":deploy.WORKER}]
        if path==ZONE+"/workers/routes" and method=="GET":return OLD_ROUTES if routes is None else routes
        if path.startswith(ZONE+"/dns_records?name=learn."):return [SIBLING] if sibling is None else sibling
        if path.startswith(ZONE+"/dns_records?name=career."):return [] if records is None else records
        raise AssertionError((method,path))
    return call,calls

class CareerGuardTests(unittest.TestCase):
    def test_first_scope_and_payload(self):
        call,calls=api()
        with patch.object(deploy,"cf",side_effect=call):
            worker,zone,payload=deploy.verify_scope("dns","scripts",first_career=True)
        self.assertEqual((worker,zone),(PATH,ZONE))
        self.assertEqual(payload["name"],deploy.CAREER)
        self.assertEqual(payload["content"],SIBLING["content"])
        self.assertTrue(payload["proxied"])
        self.assertEqual(payload["ttl"],1)
        self.assertTrue(payload["comment"].startswith(deploy.CAREER_CNAME_COMMENT))
        self.assertTrue(all(c[0]=="GET" for c in calls))

    def test_normal_update_requires_seven(self):
        call,_=api(OLD_ROUTES+[NEW_ROUTE])
        with patch.object(deploy,"cf",side_effect=call):
            self.assertEqual(deploy.verify_scope("dns","scripts"),(PATH,ZONE,None))
        call,_=api()
        with patch.object(deploy,"cf",side_effect=call):
            with self.assertRaises(AssertionError):deploy.verify_scope("dns","scripts")

    def test_abort_existing_exact_or_wildcard_route(self):
        for pattern in (deploy.CAREER_PATTERN,"*.light-year.space/*","https://career.light-year.space/private*"):
            call,calls=api(OLD_ROUTES+[{"pattern":pattern,"script":"another-worker"}])
            with patch.object(deploy,"cf",side_effect=call):
                with self.assertRaises(AssertionError):deploy.verify_scope("dns","scripts",first_career=True)
            self.assertTrue(all(c[0]=="GET" for c in calls))

    def test_refuse_existing_dns_or_missing_sibling(self):
        for kwargs in ({"records":[{"name":deploy.CAREER,"type":"TXT"}]},
                       {"sibling":[]},
                       {"sibling":[{**SIBLING,"proxied":False}]}):
            call,calls=api(**kwargs)
            with patch.object(deploy,"cf",side_effect=call):
                with self.assertRaises(AssertionError):deploy.verify_scope("dns","scripts",first_career=True)
            self.assertTrue(all(c[0]=="GET" for c in calls))

    def test_add_and_rollback_only_exact_created_ids(self):
        call,calls=api()
        created={}
        payload={"name":deploy.CAREER,"type":"CNAME","content":SIBLING["content"],"ttl":1,"proxied":True,"comment":"unique"}
        record={**payload,"id":"new-dns"}
        def mock(method,path,token,body=None,content_type="application/json"):
            if method=="POST":
                calls.append((method,path,body))
                if path==ZONE+"/dns_records":
                    self.assertEqual(json.loads(body),payload)
                    return record
                if path==ZONE+"/workers/routes":
                    self.assertEqual(json.loads(body),{"pattern":deploy.CAREER_PATTERN,"script":deploy.WORKER})
                    return NEW_ROUTE
            if path==ZONE+"/dns_records/new-dns":
                calls.append((method,path,body))
                return record
            if path==ZONE+"/workers/routes/new-route":
                calls.append((method,path,body))
                return NEW_ROUTE
            return call(method,path,token,body,content_type)
        with patch.object(deploy,"cf",side_effect=mock):
            deploy.add_career_host(ZONE,"dns",payload,created)
            self.assertEqual(created,{"dns":"new-dns","route":"new-route","comment":"unique"})
            deploy.rollback_career(ZONE,"dns",created)
        writes=[(m,p) for m,p,_ in calls if m!="GET"]
        self.assertEqual(writes,[("POST",ZONE+"/dns_records"),("POST",ZONE+"/workers/routes"),
                                 ("DELETE",ZONE+"/dns_records/new-dns"),("DELETE",ZONE+"/workers/routes/new-route")])

    def test_ambiguous_dns_create_reconciles_only_unique_comment(self):
        created={}
        payload={"name":deploy.CAREER,"type":"CNAME","content":SIBLING["content"],"ttl":1,"proxied":True,"comment":"unique"}
        record={**payload,"id":"new-dns"}
        for matching in (record,{**record,"comment":"different"}):
            with self.subTest(matching=matching["comment"]):
                created.clear()
                def mock(method,path,token,body=None,content_type="application/json"):
                    if path.startswith(ZONE+"/dns_records?"):return [matching] if created.get("attempt") else []
                    if path==ZONE+"/workers/routes" and method=="GET":return OLD_ROUTES
                    if path==ZONE+"/dns_records" and method=="POST":
                        created["attempt"]=True
                        raise TimeoutError("response unknown")
                    if path==ZONE+"/workers/routes" and method=="POST":return NEW_ROUTE
                    raise AssertionError((method,path))
                with patch.object(deploy,"cf",side_effect=mock):
                    if matching["comment"]=="unique":
                        deploy.add_career_host(ZONE,"dns",payload,created)
                        self.assertEqual(created["dns"],"new-dns")
                    else:
                        with self.assertRaises(TimeoutError):deploy.add_career_host(ZONE,"dns",payload,created)
                        self.assertNotIn("dns",created)

if __name__=="__main__":
    unittest.main()
