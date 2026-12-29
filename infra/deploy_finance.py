"""One-time guarded, isolated finance host addition. Never touches root or existing worker."""
from __future__ import annotations
import fnmatch
from email import policy
from email.parser import BytesParser
import urllib.request
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.parse
import uuid
from deploy_subdomain_router import cf, upload, healthy, DOMAIN, API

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

def confirmed_source(worker, token, expected):
    # Read only the exact isolated script, never other scripts or secret bindings.
    try:
        request=urllib.request.Request(API+worker,headers={"Authorization":"Bearer "+token})
        with urllib.request.urlopen(request,timeout=25) as response:
            data=response.read()
            content_type=response.headers.get("Content-Type","")
    except Exception:
        return False
    if data==expected:return True
    if content_type.lower().startswith("multipart/"):
        msg=BytesParser(policy=policy.default).parsebytes(("Content-Type: "+content_type+"\r\nMIME-Version: 1.0\r\n\r\n").encode()+data)
        parts=list(msg.iter_parts())
        return len(parts)==1 and parts[0].get_payload(decode=True)==expected
    return False

def preflight(dns, scripts, source):
    zones=cf("GET","/zones?"+urllib.parse.urlencode({"name":DOMAIN}),dns)
    assert len(zones)==1 and zones[0]["name"]==DOMAIN and zones[0]["status"]=="active"
    zone=zones[0]; zone_path="/zones/"+zone["id"]; account="/accounts/"+zone["account"]["id"]
    routes=cf("GET",zone_path+"/workers/routes",dns)
    assert not matching_route(routes),"Existing route might match finance; no overwrite"
    assert not get_records(zone_path,HOST,dns),"Existing finance DNS name; no overwrite"
    workers=cf("GET",account+"/workers/scripts",scripts)
    worker=account+"/workers/scripts/"+SCRIPT
    existing=any(w.get("id")==SCRIPT or w.get("name")==SCRIPT for w in workers)
    if existing:
        assert not any(r.get("script")==SCRIPT for r in routes),"Existing script has a live route"
        assert confirmed_source(worker,scripts,source),"Existing isolated script differs or verification unavailable; no overwrite"
        print("Reusing exact unattached script from the rolled-back provisioning.")
    return zone_path,worker,existing

def check_url(url,marker=None,header=False,status=200,diagnostic=False):
    # No credentials, no redirect. Fail closed if the origin is not ready.
    result=subprocess.run(["curl","-sS","--max-time","7","-i",url],capture_output=True,text=True)
    if result.returncode:
        if diagnostic:print(f"Check {url}: curl exit {result.returncode}",flush=True)
        return False
    # Separate possible proxy CONNECT response from HTTP response; no redirect.
    raw=result.stdout
    lines=raw.splitlines()
    http_lines=[i for i,l in enumerate(lines) if l.startswith("HTTP/")]
    if not http_lines:return False
    i=http_lines[-1];first=lines[i].split()
    if len(first)<2 or first[1]!=str(status):
        if diagnostic:print(f"Check {url}: HTTP {first[1] if len(first)>1 else 'unknown'} (expected {status})",flush=True)
        return False
    tail="\n".join(lines[i+1:]);head,_,body=tail.partition("\n\n")
    has_route="x-light-year-subdomain: finance" in head.lower()
    has_marker=marker is None or marker in body
    if diagnostic and ((header and not has_route) or not has_marker):
        print(f"Check {url}: HTTP {first[1]}, finance header={has_route}, marker={has_marker}",flush=True)
    return (not header or has_route) and has_marker

def origin_ready():
    return all(check_url(ORIGIN+p,marker) for p,marker in PATHS.items())

def public_ready(diagnostic=False):
    if not check_url("https://"+HOST+"/",PATHS["/"],header=True,diagnostic=diagnostic):return False
    checks=[check_url("https://"+HOST+p,marker,header=True,diagnostic=diagnostic) for p,marker in PATHS.items() if p!="/"]
    checks.extend(check_url("https://"+HOST+p,status=404,diagnostic=diagnostic) for p in ("/README.md","/data/synthetic_flows.csv","/assets/nope.js"))
    return all(checks)

def create_route(zone,dns,created):
    assert not get_records(zone,HOST,dns)
    assert not matching_route(cf("GET",zone+"/workers/routes",dns))
    # Existing verified DNS origin. Worker supplies exact project prefix.
    sibling=get_records(zone,"learn."+DOMAIN,dns)
    assert len(sibling)==1 and sibling[0]["type"] in ("A","AAAA","CNAME") and sibling[0].get("proxied") is True and sibling[0].get("content"),"Working Learn DNS target unavailable"
    payload={"type":sibling[0]["type"],"name":HOST,"content":sibling[0]["content"],"proxied":True,"ttl":1,"comment":"Light-Year Market Atlas "+uuid.uuid4().hex}
    try:
        record=cf("POST",zone+"/dns_records",dns,json.dumps(payload).encode())
    except Exception:
        matches=[r for r in get_records(zone,HOST,dns) if r.get("comment")==payload["comment"]]
        if len(matches)!=1:raise
        record=matches[0]
    assert record.get("id") and record["name"]==HOST and record.get("comment")==payload["comment"]
    created["dns"]=record["id"];created["comment"]=payload["comment"]
    assert record["type"]==payload["type"] and record["proxied"] is True and record["content"]==payload["content"]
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
    source=Path(__file__).with_name("finance-router.mjs").read_bytes()
    zone,worker,existing=preflight(dns,scripts,source)
    subprocess.run(["node",str(Path(__file__).with_name("finance-router.test.mjs"))],check=True)
    created={}
    try:
        if not existing:upload(worker,scripts,source)
        create_route(zone,dns,created)
        deadline=time.monotonic()+150
        attempt=0
        while time.monotonic()<deadline:
            if public_ready(diagnostic=attempt%3==0):break
            attempt+=1
            time.sleep(8)
        else:raise RuntimeError("Finance route failed HTTPS checks")
        assert healthy(),"Existing host regression"
        print("Finance origin, exact public paths, negative paths, and existing hosts verified.")
    except Exception:
        if created:rollback(zone,dns,created)
        print("Provisioning stopped. Any confirmed new route/DNS removed; inspect isolated script before retrying.")
        raise

if __name__=="__main__":main()
