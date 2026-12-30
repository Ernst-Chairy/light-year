import unittest
from unittest.mock import patch
import proxy_pages_hosts as p

HOST=p.HOSTS[0];ZONE="/zones/test"
def rec(proxied=False,ttl=300,id="exact"):
    return {"name":HOST,"type":"CNAME","content":p.TARGET,"proxied":proxied,"ttl":ttl,"id":id}
class ProxyTests(unittest.TestCase):
    def test_exact_scope(self):
        self.assertTrue(p.exact(rec(),HOST))
        for r in [dict(rec(),name="other.light-year.space"),dict(rec(),content="wrong.github.io"),dict(rec(),type="A"),dict(rec(),id="")]:
            self.assertFalse(p.exact(r,HOST))
        with patch.object(p,"get_records",return_value=[rec(),rec()]),self.assertRaises(AssertionError):p.record(ZONE,HOST,"secret")
    def test_route_conflicts(self):
        for pattern in [HOST+"/*","*.light-year.space/*"]:
            with patch.object(p,"cf",return_value=[{"pattern":pattern}]),self.assertRaises(AssertionError):p.routes_clear(ZONE,HOST,"secret")
    def test_only_partial_patch(self):
        after=rec(True,1)
        with patch.object(p,"record",side_effect=[rec(),after]),patch.object(p,"cf") as api:
            self.assertEqual(p.patch(ZONE,rec(),HOST,"secret",True,1),after)
            import json
            args=api.call_args.args
            self.assertEqual(args[0:2],("PATCH",ZONE+"/dns_records/exact"))
            self.assertEqual(json.loads(args[3]),{"proxied":True,"ttl":1})
    def test_stale_record_no_patch(self):
        with patch.object(p,"record",return_value=rec(id="other")),patch.object(p,"cf") as api,self.assertRaises(AssertionError):p.patch(ZONE,rec(),HOST,"secret",True,1)
        api.assert_not_called()
    def test_origin_invalid_no_write(self):
        with patch.object(p,"routes_clear"),patch.object(p,"record",return_value=rec()),patch.object(p,"origin_healthy",return_value=False),patch.object(p,"patch") as change,self.assertRaises(AssertionError):p.transition(ZONE,HOST,"secret",["ns"])
        change.assert_not_called()
    def test_success_and_rollback(self):
        before,after=rec(),rec(True,1)
        for edge in (True,False):
            with patch.object(p,"routes_clear"),patch.object(p,"record",side_effect=[before,after]),patch.object(p,"origin_healthy",return_value=True),patch.object(p,"healthy",return_value=True),patch.object(p,"edge_healthy",return_value=edge),patch.object(p,"patch",return_value=after) as change:
                if edge:p.transition(ZONE,HOST,"secret",["ns"]);self.assertEqual(change.call_count,1)
                else:
                    with self.assertRaises(AssertionError):p.transition(ZONE,HOST,"secret",["ns"])
                    self.assertEqual(change.call_count,2)
                    self.assertEqual(change.call_args.args[-2:],(False,300))
    def test_already_proxied_no_patch(self):
        with patch.object(p,"routes_clear"),patch.object(p,"record",return_value=rec(True,1)),patch.object(p,"origin_healthy",return_value=True),patch.object(p,"healthy",return_value=True),patch.object(p,"edge_healthy",return_value=True),patch.object(p,"patch") as change:p.transition(ZONE,HOST,"secret",["ns"])
        change.assert_not_called()
if __name__=="__main__":unittest.main()
