"""Update only Light-Year's existing public edge router after protected-main merge.

No DNS, redirects, subscriptions, secrets or other Workers are modified.
Repository secrets are supplied only by the post-merge GitHub Actions workflow.
"""
from __future__ import annotations

import json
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
HOSTS = ("journal", "explore", "projects", "learn", "universe", "epoch")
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


def verify_scope(dns_token, scripts_token):
    zones = cf("GET", "/zones?" + urllib.parse.urlencode({"name": DOMAIN}), dns_token)
    assert len(zones) == 1 and zones[0]["name"] == DOMAIN and zones[0]["status"] == "active"
    zone = zones[0]
    account = "/accounts/" + zone["account"]["id"]
    scripts = cf("GET", account + "/workers/scripts", scripts_token)
    assert any(s.get("id") == WORKER or s.get("name") == WORKER for s in scripts), "Expected Worker missing"
    routes = cf("GET", "/zones/" + zone["id"] + "/workers/routes", dns_token)
    expected = {host + "." + DOMAIN + "/*" for host in HOSTS}
    actual = {route["pattern"] for route in routes if route.get("script") == WORKER}
    assert actual == expected, "Worker route scope differs; refusing to deploy"
    return account + "/workers/scripts/" + WORKER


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


def healthy():
    return all(public(host + "." + DOMAIN) for host in HOSTS) and public(WWW)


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
    path = verify_scope(dns, token)
    assert healthy(), "Existing public hosts unhealthy before update; abort without changes"
    print("Preflight: exact six routes and all live roots healthy. Updating script only.")
    uploaded = False
    try:
        upload(path, token, source)
        uploaded = True
        for _ in range(8):
            if healthy():
                break
            time.sleep(4)
        else:
            raise RuntimeError("Existing host regression after router update")
        # Explore and Projects require these two carefully allow-listed assets.
        for host in ("explore", "projects"):
            for file in ("blog.css", "blog.js"):
                assert public(host + "." + DOMAIN, "/blog/" + file), "Shared public asset regression"
        print("All six HTTPS roots, main, and shared assets healthy.")
        # GitHub Pages deploys independently. Verify the pretty route as soon as
        # its source is live, otherwise let the final visitor check wait for Pages.
        if (ROOT / "learn/non-life/index.html").exists():
            if public(WWW, "/learn/non-life/", "非寿险"):
                assert public("learn." + DOMAIN, "/non-life/", "非寿险"), "Course alias regression"
                print("Non-life course pretty URL verified.")
            else:
                print("Course source deployment pending; final live smoke test will verify the new page.")
    except Exception:
        if uploaded:
            upload(path, token, previous)
            print("Router update failed verification; restored previous protected-main script.")
        raise


if __name__ == "__main__":
    main()
