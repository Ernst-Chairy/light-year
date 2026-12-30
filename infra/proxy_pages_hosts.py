"""Explicit owner-authorized migration of ONLY Finance and Atlas to Cloudflare proxy."""
from __future__ import annotations
import fnmatch, ipaddress, json, os, pathlib, re, shutil, subprocess, tempfile, time, urllib.parse
from deploy_subdomain_router import cf, healthy, DOMAIN, get_records

TARGET="ernst-chairy.github.io"
HOSTS=("finance."+DOMAIN, "atlas."+DOMAIN)
MARKERS={HOSTS[0]: (("/",b"Market Atlas"),("/portfolio/",b"Portfolio")), HOSTS[1]: (("/",b"Lost Land Atlas"),("/editor.html",b"lost-land-atlas-v1"))}
ORIGIN_IPS={"185.199.108.153","185.199.109.153","185.199.110.153","185.199.111.153"}

def exact(rec, host):
    return rec.get("name")==host and rec.get("type")=="CNAME" and str(rec.get("content","")).rstrip(".").lower()==TARGET and rec.get("id") and rec.get("proxied") in (True,False)

def record(zone,host,token):
    rows=get_records(zone,host,token)
    assert len(rows)==1 and exact(rows[0],host), f"{host}: unexpected record; no change"
    return rows[0]

def routes_clear(zone,host,token):
    routes=cf("GET",zone+"/workers/routes",token)
    assert not any(fnmatch.fnmatchcase(host,r["pattern"].split("://")[-1].split("/")[0].lower()) for r in routes), f"{host}: existing Worker route; no change"

def http_check(host, path, marker, *, ip=None, edge=False):
    with tempfile.TemporaryDirectory() as t:
        dst=pathlib.Path(t)/"body"; hdr=pathlib.Path(t)/"headers"
        args=["curl","-sS","--max-time","16","--proto","=https","-D",str(hdr),"-o",str(dst),"-w","%{http_code} %{ssl_verify_result}","https://"+host+path]
        if ip:args[1:1]=["--resolve",f"{host}:443:{ip}"]
        r=subprocess.run(args,capture_output=True,text=True)
        return r.returncode==0 and r.stdout.strip()=="200 0" and dst.exists() and marker.lower() in dst.read_bytes().lower() and (not edge or hdr.exists() and re.search(rb"(?im)^cf-ray:\s*[^\r\n]+",hdr.read_bytes()) is not None)

def origin_healthy(host):
    # Known GitHub Pages origin addresses; strict TLS, correct Host/SNI and content.
    return any(all(http_check(host,p,m,ip=ip) for p,m in MARKERS[host]) for ip in sorted(ORIGIN_IPS))

def public_edge_ip(host,servers):
    for ns in servers:
        r=subprocess.run(["dig","+short","+time=3","+tries=1","@"+ns,host,"A"],capture_output=True,text=True)
        if r.returncode:continue
        vals=[]
        for line in r.stdout.splitlines():
            try:a=ipaddress.ip_address(line.strip())
            except ValueError:continue
            if a.version==4 and a.is_global and str(a) not in ORIGIN_IPS:vals.append(str(a))
        if vals:return vals[0]
    return None

def edge_healthy(host,servers):
    # Authoritative query bypasses stale public recursive answers. Verify actual
    # TLS and Cloudflare edge response, not merely the control-plane proxy flag.
    for _ in range(12):
        ip=public_edge_ip(host,servers)
        if ip and all(http_check(host,p,m,ip=ip,edge=True) for p,m in MARKERS[host]):return True
        time.sleep(5)
    return False

def patch(zone,before,host,token,proxied,ttl):
    current=record(zone,host,token)
    assert current["id"]==before["id"] and current["proxied"]==before["proxied"] and current.get("ttl")==before.get("ttl"),f"{host}: record changed concurrently"
    endpoint=zone+"/dns_records/"+before["id"]
    try:
        cf("PATCH",endpoint,token,json.dumps({"proxied":proxied,"ttl":ttl}).encode())
    except Exception:
        # Ambiguous network failure: re-read the same exact record; no assumptions.
        actual=record(zone,host,token)
        if actual["id"]!=before["id"] or actual["proxied"] is not proxied or actual.get("ttl")!=ttl:raise
    actual=record(zone,host,token)
    assert actual["id"]==before["id"] and actual["proxied"] is proxied and actual.get("ttl")==ttl,f"{host}: readback mismatch"
    return actual

def transition(zone,host,token,servers):
    routes_clear(zone,host,token)
    before=record(zone,host,token)
    assert origin_healthy(host),f"{host}: origin HTTPS/marker not healthy; no change"
    assert healthy(), "Existing primary hosts not healthy; no change"
    if before["proxied"]:
        assert edge_healthy(host,servers),f"{host}: existing proxy failed check; no changes"
        print(f"{host}: already proxied; edge TLS and content verified.")
        return
    old_ttl=before.get("ttl")
    assert isinstance(old_ttl,int) and old_ttl>=1
    changed=None
    try:
        changed=patch(zone,before,host,token,True,1)
        assert edge_healthy(host,servers),f"{host}: proxied TLS or content verification failed"
        assert healthy(), "Existing primary host regression"
    except Exception:
        # Never touch a different record or a changed target. Re-read after ambiguous patch.
        actual=record(zone,host,token)
        if actual["id"]==before["id"] and actual["proxied"] is True and actual.get("ttl")==1:
            patch(zone,actual,host,token,False,old_ttl)
            print(f"{host}: rolled back only its proxy flag and TTL.")
        raise
    print(f"{host}: exact proxy flag enabled, authoritative Cloudflare edge HTTPS verified.")

def main():
    token=os.environ["CLOUDFLARE_API_TOKEN"]
    assert token and shutil.which("dig"),"DNS tool or token unavailable; no changes"
    zs=cf("GET","/zones?"+urllib.parse.urlencode({"name":DOMAIN}),token)
    assert len(zs)==1 and zs[0]["name"]==DOMAIN and zs[0]["status"]=="active"
    z=zs[0];zone="/zones/"+z["id"]
    servers=z.get("name_servers",[])
    assert servers and all(re.fullmatch(r"[a-z0-9-]+\.ns\.cloudflare\.com",s) for s in servers)
    # Validate both records/Worker routing and the original HTTPS service before any writes.
    for host in HOSTS:
        record(zone,host,token);routes_clear(zone,host,token)
        assert origin_healthy(host),f"{host}: origin HTTPS failed before any changes"
    for host in HOSTS:transition(zone,host,token,servers)
    assert healthy()
    print("Finance and Atlas only: both exact records confirmed proxied; primary hosts healthy.")
if __name__=="__main__":main()
