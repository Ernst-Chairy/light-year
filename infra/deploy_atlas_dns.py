"""Bind the already-configured GitHub Pages custom domain with one DNS-only CNAME."""
from __future__ import annotations
import fnmatch
import json
import os
import subprocess
from urllib.parse import urlsplit, urlencode
import uuid
from deploy_subdomain_router import cf, healthy, DOMAIN

HOST="atlas."+DOMAIN
TARGET="ernst-chairy.github.io"
PAGES="https://"+TARGET+"/lost-land-atlas/"
PATTERN=HOST+"/*"

def pages_response(path):
    r=subprocess.run(["curl","-sS","--max-time","15","-o","/dev/null","-w","%{http_code} %{redirect_url}",PAGES+path],capture_output=True,text=True)
    return r.stdout.strip() if r.returncode==0 else ""

def exact_redirect(response,path):
    parts=response.split(maxsplit=1)
    if len(parts)!=2 or parts[0] not in ("301","302","307","308"):return False
    url=urlsplit(parts[1])
    return url.scheme in ("http","https") and url.netloc==HOST and url.path==path and not url.query and not url.fragment

def bound_to_atlas():
    """Require exact Pages binding, tolerating a cached root 200 only with TWO known-path redirects."""
    root=pages_response("")
    if exact_redirect(root,"/"):return True
    # Previously verified public origin can serve its cached root for 600 seconds.
    # Both actual independent published assets must redirect to the identical intended host.
    # Never accept a wrong root redirect, generic error, or a single ambiguous redirect.
    return root=="200" and exact_redirect(pages_response("editor.html"),"/editor.html") and exact_redirect(pages_response("maps/world.svg"),"/maps/world.svg")

def records(zone, token):
    result=cf("GET",zone+"/dns_records?"+urlencode({"name":HOST}),token)
    assert all(x["name"]==HOST for x in result),"Unexpected DNS scope"
    return result

def correct(record):
    return record.get("name")==HOST and record.get("type")=="CNAME" and record.get("content","").rstrip(".").lower()==TARGET and record.get("proxied") is False

def preflight(token):
    zones=cf("GET","/zones?"+urlencode({"name":DOMAIN}),token)
    assert len(zones)==1 and zones[0]["name"]==DOMAIN and zones[0]["status"]=="active"
    zone="/zones/"+zones[0]["id"]
    routes=cf("GET",zone+"/workers/routes",token)
    assert not any(fnmatch.fnmatchcase(HOST,x["pattern"].split("://")[-1].split("/")[0].lower()) for x in routes),"Worker route may already match atlas; do not change DNS"
    existing=records(zone,token)
    if existing:
        assert len(existing)==1 and correct(existing[0]),"Conflicting existing DNS; no overwrite"
    return zone,existing

def create(zone, token, created):
    existing=records(zone,token)
    if existing:
        assert len(existing)==1 and correct(existing[0]),"Conflicting existing DNS; no overwrite"
        return existing[0]
    routes=cf("GET",zone+"/workers/routes",token)
    assert not any(fnmatch.fnmatchcase(HOST,x["pattern"].split("://")[-1].split("/")[0].lower()) for x in routes)
    payload={"name":HOST,"type":"CNAME","content":TARGET,"ttl":300,"proxied":False,"comment":"Light-Year Lost Land Atlas Pages direct "+uuid.uuid4().hex}
    try:record=cf("POST",zone+"/dns_records",token,json.dumps(payload).encode())
    except Exception:
        matching=[x for x in records(zone,token) if x.get("comment")==payload["comment"]]
        if len(matching)!=1:raise
        record=matching[0]
    assert record.get("id") and record.get("name")==HOST and record.get("comment")==payload["comment"],"Unconfirmed creation; inspect manually"
    created.update(id=record["id"],comment=payload["comment"])
    assert correct(record),"Created record differs from intended config"
    return record

def rollback(zone,token,created):
    if not created:return
    endpoint=zone+"/dns_records/"+created["id"]
    current=cf("GET",endpoint,token)
    assert current.get("name")==HOST and current.get("comment")==created["comment"],"Ownership mismatch; do not delete"
    cf("DELETE",endpoint,token)

def main():
    token=os.environ["CLOUDFLARE_API_TOKEN"]
    assert token,"DNS token unavailable"
    assert bound_to_atlas(),"GitHub Pages has not redirected to the exact bound atlas hostname; do not add DNS"
    assert healthy(),"Existing hosts unhealthy before update"
    zone,existing=preflight(token)
    created={}
    try:
        record=create(zone,token,created) if not existing else existing[0]
        assert record.get("id") and correct(record)
        confirmed=cf("GET",zone+"/dns_records/"+record["id"],token)
        assert correct(confirmed),"Control-plane DNS confirmation failed"
        assert healthy(),"Existing site regression"
    except Exception:
        if created:rollback(zone,token,created)
        raise
    print("Verified exact DNS-only CNAME atlas.light-year.space -> ernst-chairy.github.io. Existing root and seven hosts healthy.")
    # A bound, live Pages service exists. Allow normal DNS and GitHub TLS issuance.
    # Never delete and recreate an already-correct record just because recursive
    # DNS or certification is pending. The scheduled HTTPS verification is separate.
    r=subprocess.run(["curl","-sS","--max-time","12","-o","/dev/null","-w","%{http_code}","https://"+HOST+"/"],capture_output=True,text=True)
    print("Public HTTPS status:",r.stdout.strip() if r.returncode==0 else f"pending (curl exit {r.returncode})")
    print("Keep DNS while propagation or GitHub Pages certificate issuance is pending.")

if __name__=="__main__":main()
