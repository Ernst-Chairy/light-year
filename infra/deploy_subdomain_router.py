"""Protected-main public router update; one exact, guarded Career host addition.

Normal updates only upload tested router code. The one-time Career transition
may add its absent DNS record and exact Worker route, but never edit an existing
record, other host, TLS, redirects, billing, or private service.
Repository secrets are supplied only by the post-merge Actions workflow.
"""
from __future__ import annotations

import json
import fnmatch
import os
import pathlib
import re
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

DOMAIN = "light-year.space"
WWW = "www." + DOMAIN
WORKER = "light-year-public-router-20261229"
OLD_HOSTS = ("journal", "explore", "projects", "learn", "universe", "epoch")
HOSTS = OLD_HOSTS + ("career",)
CAREER = "career." + DOMAIN
CAREER_PATTERN = CAREER + "/*"
CAREER_CNAME_COMMENT = "Light-Year public Career Compass route"
CAREER_MARKER = b'career: "/career/"'
API = "https://api.cloudflare.com/client/v4"
ROOT = pathlib.Path(__file__).resolve().parents[1]
ROUTER = ROOT / "infra/subdomain-router.mjs"


def cf(method, path, token, body=None, content_type="application/json"):
    request = urllib.request.Request(
        API + path,
        data=body,
        method=method,
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": content_type,
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        try:
            codes = [item.get("code") for item in json.load(error).get("errors", [])]
        except Exception:
            codes = []
        raise RuntimeError(f"Cloudflare operation HTTP {error.code}, codes={codes}") from None
    if not result.get("success"):
        raise RuntimeError("Cloudflare refused operation")
    return result.get("result")


def get_records(zone_path, name, token):
    result = cf("GET", zone_path + "/dns_records?" + urllib.parse.urlencode({"name": name}), token)
    assert all(record["name"] == name for record in result), "Unexpected DNS record scope"
    return result


def verify_scope(dns_token, scripts_token, *, first_career=False):
    zones = cf("GET", "/zones?" + urllib.parse.urlencode({"name": DOMAIN}), dns_token)
    assert len(zones) == 1 and zones[0]["name"] == DOMAIN and zones[0]["status"] == "active"
    zone = zones[0]
    account = "/accounts/" + zone["account"]["id"]
    scripts = cf("GET", account + "/workers/scripts", scripts_token)
    assert any(s.get("id") == WORKER or s.get("name") == WORKER for s in scripts), "Expected Worker missing"
    zone_path = "/zones/" + zone["id"]
    routes = cf("GET", zone_path + "/workers/routes", dns_token)
    expected = {host + "." + DOMAIN + "/*" for host in (OLD_HOSTS if first_career else HOSTS)}
    actual = [route["pattern"] for route in routes if route.get("script") == WORKER]
    assert len(actual) == len(expected) and set(actual) == expected, "Worker route scope differs; refusing to deploy"
    payload = None
    if first_career:
        # Refuse any exact/wildcard route that could already serve this host,
        # including routes assigned to another script or with no script.
        for route in routes:
            hostname = route["pattern"].split("://")[-1].split("/")[0].lower()
            assert not fnmatch.fnmatchcase(CAREER, hostname), "Existing route may match proposed Career host"
        assert not get_records(zone_path, CAREER, dns_token), "Career DNS name already exists; no overwrite"
        # Reuse the public origin DNS target of the working Learn sibling. Never
        # copy unrelated fields, private DNS, comments, or record identifiers.
        sibling = get_records(zone_path, "learn." + DOMAIN, dns_token)
        assert len(sibling) == 1, "Expected one Learn public DNS record"
        record = sibling[0]
        assert record["type"] in ("A", "AAAA", "CNAME") and record.get("proxied") is True, "Unexpected Learn DNS type or proxy state"
        assert record.get("content"), "Missing existing public origin target"
        payload = {"type": record["type"], "content": record["content"], "name": CAREER,
                   "ttl": 1, "proxied": True, "comment": CAREER_CNAME_COMMENT + " " + uuid.uuid4().hex}
    return account + "/workers/scripts/" + WORKER, zone_path, payload


def add_career_host(zone_path, token, payload, created):
    # Create only the absent new name, immediately followed by its exact route.
    # Retain response IDs so rollback never deletes a pre-existing record.
    assert not get_records(zone_path, CAREER, token), "Career DNS appeared during preflight"
    routes = cf("GET", zone_path + "/workers/routes", token)
    for route in routes:
        hostname = route["pattern"].split("://")[-1].split("/")[0].lower()
        assert not fnmatch.fnmatchcase(CAREER, hostname), "Career route appeared during preflight"
    # A unique comment ties any ambiguous DNS-create response to this run.
    try:
        record = cf("POST", zone_path + "/dns_records", token, json.dumps(payload).encode())
    except Exception:
        matching = [x for x in get_records(zone_path, CAREER, token)
                    if x.get("comment") == payload["comment"]]
        if len(matching) != 1:
            raise
        record = matching[0]
    assert record and record.get("id"), "Career DNS creation returned no ID"
    created["dns"] = record["id"]
    created["comment"] = payload["comment"]
    assert record["name"] == CAREER and record["type"] == payload["type"] and record["proxied"] is True
    route = cf("POST", zone_path + "/workers/routes", token,
               json.dumps({"pattern": CAREER_PATTERN, "script": WORKER}).encode())
    assert route and route.get("id"), "Career route creation returned no ID"
    created["route"] = route["id"]
    assert route["pattern"] == CAREER_PATTERN and route["script"] == WORKER


def rollback_career(zone_path, token, created):
    # Only delete IDs returned by this run, and check that they still point
    # to the exact added configuration. No deletion of existing resources.
    # DNS first, so a failed route cleanup never leaves a published name.
    for key, path in (("dns", "/dns_records/"), ("route", "/workers/routes/")):
        if key not in created:
            continue
        endpoint = zone_path + path + created[key]
        current = cf("GET", endpoint, token)
        if key == "dns":
            assert current["name"] == CAREER and current.get("comment") == created["comment"]
        else:
            assert current["pattern"] == CAREER_PATTERN and current.get("script") == WORKER
        cf("DELETE", endpoint, token)
        print("Removed confirmed new Career " + key + " after failed verification.")


def upload(path, token, source):
    boundary = "light-year-" + uuid.uuid4().hex

    def part(name, data, media, filename=None):
        disposition = 'Content-Disposition: form-data; name="' + name + '"'
        if filename:
            disposition += '; filename="' + filename + '"'
        return (
            b"--" + boundary.encode() + b"\r\n" + disposition.encode()
            + b"\r\nContent-Type: " + media.encode() + b"\r\n\r\n" + data + b"\r\n"
        )

    metadata = json.dumps(
        {
            "main_module": "router.mjs",
            "compatibility_date": "2026-12-28",
            "bindings": [],
            "observability": {"enabled": False},
        }
    ).encode()
    body = (
        part("metadata", metadata, "application/json")
        + part("router.mjs", source, "application/javascript+module", "router.mjs")
        + b"--" + boundary.encode() + b"--\r\n"
    )
    cf("PUT", path, token, body, "multipart/form-data; boundary=" + boundary)


def public(host, path="/", marker=None):
    """Direct HTTPS request, no redirects or credential forwarding."""
    with tempfile.TemporaryDirectory() as directory:
        p = pathlib.Path(directory)
        result = subprocess.run(
            ["curl", "-sS", "--connect-timeout", "5", "--max-time", "15",
             "-D", str(p / "h"), "-o", str(p / "b"), "-w", "%{http_code}",
             "https://" + host + path],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            return False
        headers = (p / "h").read_text(errors="replace").lower()
        body = (p / "b").read_text(errors="replace") if marker else ""
        expected_header = (
            "x-light-year-subdomain: " + host.split(".")[0] in headers
            if host != WWW else True
        )
        return result.stdout.strip() == "200" and expected_header and (not marker or marker in body)


def healthy(hosts=HOSTS):
    return all(public(host + "." + DOMAIN) for host in hosts) and public(WWW)


def main():
    dns = os.environ["CLOUDFLARE_API_TOKEN"]
    token = os.environ["CLOUDFLARE_API_TOKEN_SCRIPTS"]
    assert dns and token, "Required repository secrets missing"
    before_sha = os.environ["PREVIOUS_MAIN_SHA"]
    assert re.fullmatch(r"[0-9a-f]{40}", before_sha) and before_sha != "0" * 40
    previous = subprocess.check_output(
        ["git", "show", before_sha + ":infra/subdomain-router.mjs"], cwd=ROOT
    )
    source = ROUTER.read_bytes()
    assert source != previous, "No Worker code change; refusing unnecessary upload"
    # The regular required verify check also runs these tests on the PR.
    subprocess.run(["node", str(ROOT / "infra/subdomain-router.test.mjs")], check=True)
    first_career = CAREER_MARKER not in previous and CAREER_MARKER in source
    existing = OLD_HOSTS if first_career else HOSTS
    path, zone_path, career_payload = verify_scope(dns, token, first_career=first_career)
    assert healthy(existing), "Existing public hosts unhealthy before update; abort without changes"
    if first_career:
        assert public(WWW, "/career/", "CAREER COMPASS"), "Public Career content not live; no changes"
    print("Preflight: exact existing routes and live roots healthy.")
    uploaded = False
    created = {}
    try:
        upload(path, token, source)
        uploaded = True
        for _ in range(8):
            if healthy(existing):
                break
            time.sleep(4)
        else:
            raise RuntimeError("Existing host regression after router update")
        # Explore and Projects require these two carefully allow-listed assets.
        for host in ("explore", "projects"):
            for file in ("blog.css", "blog.js"):
                assert public(host + "." + DOMAIN, "/blog/" + file), "Shared public asset regression"
        print("Existing HTTPS roots, main and shared assets healthy.")
        if first_career:
            add_career_host(zone_path, dns, career_payload, created)
            for _ in range(12):
                if (public(CAREER, "/", "CAREER COMPASS") and
                        public(CAREER, "/career/career.css") and
                        public(CAREER, "/career/career.js")):
                    break
                time.sleep(5)
            else:
                raise RuntimeError("New Career HTTPS route or assets failed verification")
            verify_scope(dns, token)
            assert healthy(), "Existing or new host regression after Career route addition"
            print("Career HTTPS root, CSS and JS verified; all seven exact routes healthy.")
        # GitHub Pages deploys independently. Verify the pretty route as soon as
        # its source is live, otherwise let the final visitor check wait for Pages.
        if (ROOT / "learn/non-life/index.html").exists():
            if public(WWW, "/learn/non-life/", "非寿险"):
                assert public("learn." + DOMAIN, "/non-life/", "非寿险"), "Course alias regression"
                print("Non-life course pretty URL verified.")
            else:
                print("Course source deployment pending; final live smoke test will verify the new page.")
    except Exception:
        # A failed create response may be ambiguous. Do not guess an ID or
        # delete an unconfirmed record; the job reports failure for review.
        try:
            if created:
                rollback_career(zone_path, dns, created)
        finally:
            if uploaded:
                upload(path, token, previous)
                print("Router update failed verification; restored previous protected-main script.")
        raise


if __name__ == "__main__":
    main()
