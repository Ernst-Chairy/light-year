"""One-time guarded, isolated finance host addition. Never touches root or existing worker."""
from __future__ import annotations
import fnmatch
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.parse
import uuid
from deploy_subdomain_router import cf, upload, healthy, DOMAIN

HOST="finance."+DOMAIN
SCRIPT="light-year-market-atlas-v1"
PATTERN=HOST+"/*"
ORIGIN="https://ernst-chairy.github.io/market-atlas"
PATHS={"/":"Market Atlas","/flows/":"Flow Observatory","/methodology/":"Method","/assets/site.css":"--surface","/assets/flow-ui.mjs":"reconcile","/assets/flows.mjs":"parseAmount","/assets/lang.mjs":"market-language"}

def get_records(zone_path,name,token):
    records=cf("GET",zone_path+"/dns_records?"+urllib.parse.urlencode({"name":name}),token)
    assert all(r["name"]==name for r in records)
    return records

def matching_route(routes):
    return any(fnmatch.fnmatchcase(HOST,r["pattern"].split("://")[-1].split("/")[0].lower()) for r in routes)

def preflight(dns, scripts):
    zones=cf("GET","/zones?"+urllib.parse.urlencode({"name":DOMAIN}),dns)
    assert len(zones)==1 and zones[0]["name"]==DOMAIN and zones[0]["status"]=="active"
    zone=zones[0]; zone_path="/zones/"+zone["id"]; account="/accounts/"+zone["account"]["id"]
    routes=cf("GET",zone_path+"/workers/routes",dns)
    assert not matching_route(routes),"Existing route might match finance; no overwrite"
    assert not get_records(zone_path,HOST,dns),"Existing finance DNS name; no overwrite"
    workers=cf("GET",account+"/workers/scripts",scripts)
    assert not any(w.get("id")==SCRIPT or w.get("name")==SCRIPT for w in workers),"Finance script already exists; inspect before retrying"
    return zone_path,account+"/workers/scripts/"+SCRIPT

def check_url(url,marker=None,header=False,status=200):
    # No credentials, no redirect. Fail closed if the origin is not ready.
    result=subprocess.run(["curl","-sS","--max-time","15","-i",url],capture_output=True,text=True)
    if result.returncode: return False
    # Separate possible proxy CONNECT response from HTTP response; no redirect.
    raw=result.stdout
    lines=raw.splitlines()
    http_lines=[i for i,l in enumerate(lines) if l.startswith("HTTP/")]
    if not http_lines:return False
    i=http_lines[-1];first=lines[i].split()
    if len(first)<2 or first[1]!=str(status):return False
    tail="\n".join(lines[i+1:]);head,_,body=tail.partition("\n\n")
    if header and "x-light-year-subdomain: finance" not in head.lower(): return False
    return marker is None or marker in body

def origin_ready():
    return all(check_url(ORIGIN+p,marker) for p,marker in PATHS.items())

def public_ready():
    return all(check_url("https://"+HOST+p,marker,header=True) for p,marker in PATHS.items()) and all(check_url("https://"+HOST+p,status=404) for p in ("/README.md","/data/synthetic_flows.csv","/assets/nope.js"))

def create_route(zone,dns,created):
    assert not get_records(zone,HOST,dns)
    assert not matching_route(cf("GET",zone+"/workers/routes",dns))
    # Existing verified DNS origin. Worker supplies exact project prefix.
    payload={"type":"CNAME","name":HOST,"content":"ernst-chairy.github.io","proxied":True,"ttl":1,"comment":"Light-Year Market Atlas "+uuid.uuid4().hex}
    try:
        record=cf("POST",zone+"/dns_records",dns,json.dumps(payload).encode())
    except Exception:
        matches=[r for r in get_records(zone,HOST,dns) if r.get("comment")==payload["comment"]]
        if len(matches)!=1:raise
        record=matches[0]
    assert record.get("id") and record["name"]==HOST and record.get("comment")==payload["comment"]
    created["dns"]=record["id"];created["comment"]=payload["comment"]
    assert record["type"]=="CNAME" and record["proxied"] is True and record["content"]==payload["content"]
    try:
        route=cf("POST",zone+"/workers/routes",dns,json.dumps({"pattern":PATTERN,"script":SCRIPT}).encode())
    except Exception:
        matches=[r for r in cf("GET",zone+"/workers/routes",dns) if r["pattern"]==PATTERN and r.get("script")==SCRIPT]
        if len(matches)!=1:raise
        route=matches[0]
    assert route.get("id") and route["pattern"]==PATTERN and route.get("script")==SCRIPT
    created["route"]=route["id"]

def rollback(zone,dns,created):
    if "dns" in created:
        path=zone+"/dns_records/"+created["dns"]
        record=cf("GET",path,dns)
        assert record["name"]==HOST and record.get("comment")==created["comment"]
        cf("DELETE",path,dns)
    if "route" in created:
        path=zone+"/workers/routes/"+created["route"]
        route=cf("GET",path,dns)
        assert route["pattern"]==PATTERN and route.get("script")==SCRIPT
        cf("DELETE",path,dns)
    # Keep the isolated new script if uploaded; no destructive speculative cleanup.
    # No other service, route or DNS record is modified.

def main():
    dns=os.environ["CLOUDFLARE_API_TOKEN"];scripts=os.environ["CLOUDFLARE_API_TOKEN_SCRIPTS"]
    assert dns and scripts
    assert origin_ready(),"Independent Pages origin not live. No DNS changes."
    assert healthy(),"Existing production hosts unhealthy; abort"
    zone,worker=preflight(dns,scripts)
    source=Path(__file__).with_name("finance-router.mjs").read_bytes()
    subprocess.run(["node",str(Path(__file__).with_name("finance-router.test.mjs"))],check=True)
    created={}
    try:
        upload(worker,scripts,source)
        create_route(zone,dns,created)
        for _ in range(12):
            if public_ready():break
            time.sleep(5)
        else:raise RuntimeError("Finance route failed HTTPS checks")
        assert healthy(),"Existing host regression"
        print("Finance origin, exact public paths, negative paths, and existing hosts verified.")
    except Exception:
        if created:rollback(zone,dns,created)
        print("Provisioning stopped. Any confirmed new route/DNS removed; inspect isolated script before retrying.")
        raise

if __name__=="__main__":main()
