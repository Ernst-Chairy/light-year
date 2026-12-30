# Real subdomains (active)
 
The previous `universe` and `epoch` entries were HTTP redirects. A narrowly routed Cloudflare Worker now serves seven collections while retaining their hostnames and preserving the one GitHub Pages origin. Source content still lives in this repo; the Worker only selects and rewrites public static paths.

| Host | Origin collection |
| --- | --- |
| journal.light-year.space | /blog/ and dated articles |
| explore.light-year.space | /explore/ and interaction pages |
| projects.light-year.space | /projects/ |
| learn.light-year.space | /learn/ catalogue; /non-life/ maps to /learn/non-life/; /japanese/ maps to /learn/japanese/; /english/ maps to /learn/english/ |
| universe.light-year.space | /universe/ |
| epoch.light-year.space | /epoch/ |
| career.light-year.space | /career/ public guide, exact CSS/JS and star icon |

## Verified status (2026-12-29)

- Public read-only [audit 52385136118](https://github.com/Ernst-Chairy/light-year/actions/runs/52385136118) confirmed all six public recursive HTTPS requests returned 200, matching `X-Light-Year-Subdomain` and preserved final hostnames.
- Follow-up [asset repair audit 52385818069](https://github.com/Ernst-Chairy/light-year/actions/runs/52385818069) confirmed the exact shared `/blog/blog.css` and `/blog/blog.js` return 200 on Explore/Projects without exposing `/blog/`, raw post content or metadata; all six roots and www remained 200.
- The original six exact host routes were active at the initial audit. Previous universe/epoch Single Redirect rules are disabled, not deleted, to retain rollback options. Root/www DNS, DNSSEC and billing were unchanged. No wildcard route was configured.
- Deployment uses the separately scoped GitHub Actions secret `CLOUDFLARE_API_TOKEN_SCRIPTS`. Never expose credentials in logs or source. Existing DNS token is separate. See [Cloudflare Workers authorization](https://developers.cloudflare.com/workers/authorization/workers/) and [route configuration](https://developers.cloudflare.com/workers/configuration/routing/routes/).
- Browser localStorage is scoped per hostname. Language preference, passport stamps and other progress are not automatically migrated or synchronized. Visitors retain access to the legacy Pages paths if they need previous local state.

## Learn route cutover

The portal branch adds exact public course path `/non-life/`, mapping to `/learn/non-life/`, plus the two course UI assets and their legacy origin paths. Other unpublished course routes and unrelated repository paths remain blocked. Publish the catalogue and course branch together, then deploy code-only router update to the already configured Worker; keep all six host routes unchanged. Verify `/non-life/`, `/non-life/course.css`, `/non-life/course.js`, and negative paths using `node infra/subdomain-router.test.mjs` and `python scripts/test_subdomains_live.py --browser` after deployment. Existing portal fragments like `#modules` and `#sprint` redirect into the course in browser JavaScript. No DNS changes are needed.

## Review and rollback sequence for future changes

1. Run `node infra/subdomain-router.test.mjs`, check all destination routes are actually on main and working, check current DNS and redirect rules read-only.
2. Review Worker code and use a free Worker with its own name, no data bindings, GET/HEAD only. Test modifications as a candidate, without changing the root/www route; validate in an isolated test route, including mobile browser/assets, blog filters, language switch, links, non-root articles and unknown path behavior. The free plan has limits; do not upgrade without approval.
3. Configure only six exact subdomain host routes (no `*.light-year.space/*`). For existing universe/epoch aliases, back up the precise redirect rules; disable them only once Worker/route and DNS/cert coverage are ready. New names must not be created until their origin path is live. Do not modify existing root/www DNS, TLS, DNSSEC or redirects.
4. Verify HTTP and HTTPS each host, no Location to www for collection roots, final hostname equals expected host, title, assets, link navigation, deep articles, search, filters, accessibility and mobile no overflow. Only update user-facing links after the candidate passes public checks. Preserve legacy main paths and feed IDs. If any check fails, restore only the relevant redirect or remove only the new host route/DNS. Maintain per-host rollback information.
5. The Worker uses no credentials in browser requests and never proxies other hosts. Cross-origin localStorage is separate; language preference across hostnames needs an explicit non-sensitive choice, e.g. a first-party language cookie or query propagation, tested before final links switch.

Alternative if the owner prefers no edge Worker: provision a separate public GitHub repository + HTTPS Pages custom domain for each collection, then generate/synchronize public content from main via a tightly scoped deployment workflow. Avoid keeping duplicate manual copies.

Japanese course routing uses exactly `/japanese/`, `/japanese/index.html`, `course.css` and `course.js` (and the corresponding `/learn/japanese/` origin paths). Unrelated assets and unpublished courses remain restricted. This code-only change does not modify DNS or hostname routes. The new English path uses the same exact per-course file restrictions, with no change to DNS or host routes. The live smoke test checks all three published course paths.


## Career route addition (separate, guarded transition)

The public guide at /career/ was deployed and verified before this router extension
(PR #26). The next protected-main router change may add only the absent
`career.light-year.space` DNS record and corresponding exact Worker route.
The existing six host patterns and their origin routing must be healthy and match
exactly before the update. The deployment checks the new guide at the existing www
URL, refuses any pre-existing DNS record or matching route, and reuses only the
working public Learn DNS target, with proxy enabled. The route accepts the guide,
its two exact assets and the public star icon, rejecting unrelated paths.
The job verifies HTTPS and assets, then all seven exact routes and hosts. If
verification fails it rolls back the confirmed new record and route IDs and
restores the previous Worker code; ambiguous API results require inspection and
must not trigger speculative deletions. No existing DNS entry, root/www,
redirect, TLS, DNSSEC, billing or private service is changed. Root navigation was kept at /career/ during provisioning and is now cut over to the verified dedicated host. The old path remains available.

References: [Workers Routes](https://developers.cloudflare.com/workers/configuration/routing/routes/),
[Create Worker route](https://developers.cloudflare.com/api/workers/routes/methods/create/),
[Create DNS record](https://developers.cloudflare.com/api/dns/records/methods/create/).

Career provisioned successfully by [run 52457734064](https://github.com/Ernst-Chairy/light-year/actions/runs/52457734064) (29 December 2026). The live browser confirmed the canonical hostname, actual guide assets, all four paths, English/Chinese switch and interactive checklist. Normal future updates require exactly seven Worker routes and healthy public hosts. No further DNS changes are required for this guide.

### Chaptered non-life reader

The protected router now permits the nineteen exact published directories beneath /non-life/ (four unit indexes, twelve chapter directories, and practice/tools/revision indexes), each with slashless and index.html aliases and matching /learn/non-life/ origin paths. Two additional exact assets are math.woff2 and math-font-LICENSE.txt. No arbitrary folder, file, or new host access is introduced. Update the existing Worker code only after protected-main tests pass, and confirm new links through the learn hostname.

## Market Atlas: independent project origin and isolated edge

The repository [Ernst-Chairy/market-atlas](https://github.com/Ernst-Chairy/market-atlas) publishes only its `docs/` folder through its own GitHub Pages workflow. The independently verified origin is `https://ernst-chairy.github.io/market-atlas/`. The finance hostname is provisioned separately from the seven existing shared-worker routes: a new script `light-year-market-atlas-v1`, exactly `finance.light-year.space/*`, and one proxied DNS record using the existing Learn sibling's verified public target (the isolated Worker fetches the live Pages origin).

The main Pages site and existing router/records are untouched. The finance worker maps only three public pages and four published assets to the fixed repository prefix; it does not forward cookies, authorization, query parameters or arbitrary origin URLs. It refuses unrelated paths and methods, exposes no repository source or fixtures, and keeps relative navigation on finance. Every future published route needs a reviewed allowlist extension; never widen to arbitrary origins. The main repository carries only the edge glue, not a duplicate copy of the research code.

The protected-main workflow first verifies all seven origin pages/assets, checks seven existing collection hosts and www, and aborts if any existing record, matching route, or script could collide. Only new resources may be created. It checks the new finance routes, assets, explicit 404s and prior public hosts. On a failed check, it removes only the new, verified DNS/route IDs; the isolated script can remain for investigation. Following rollback, a retry may reuse only the exact byte-verified isolated script with no existing route or DNS; otherwise fail closed. The second attempt logs only HTTP status, header and marker checks, never content or secrets. Future code changes need a separate guarded update. No billing, TLS mode, DNSSEC, root/www, or other records are altered. Do not add a portal link until production HTTPS has been verified.

### Finance: switched to native Pages custom domain (current plan)

The isolated Worker approach rolled back its newly created route and DNS after recursive resolution failed. The old isolated, unrouted script is not used or modified. The owner has configured the exact custom domain in the independent GitHub Pages repository; the default Pages URL redirects to that hostname. The protected workflow now **only** creates and verifies one DNS-only CNAME, finance.light-year.space → ernst-chairy.github.io, retaining GitHub's normal domain validation and certificate issuance. It refuses conflicting DNS or a matching Worker route, checks the default Pages redirect and existing hosts, and leaves the already-correct record in place during propagation/certificate issuance. The dormant Worker workflow no longer deploys any scripts. No new account permissions, billing, DNSSEC or other records are changed. Final HTTPS verification and the public portal link follow once the domain is reachable.

### Lost Land Atlas (planned independent Pages host)

`atlas.light-year.space` is reserved for the independently hosted Lost Land Atlas repository. The main site only provides a bilingual entry on About; no atlas source or novel manuscript is published by the main repository. The Atlas DNS workflow triggers only on its protected main-branch provisioning change or manual dispatch. It refuses to add DNS until the independent Pages origin proves the exact custom-domain binding: the root redirect, or a cached root 200 plus two exact redirects for the known editor and map asset. It creates only a DNS-only CNAME to `ernst-chairy.github.io`, refuses conflicting DNS or routes, and protects the existing hosts. Until the independent repository, binding, and public HTTPS are verified, the About entry is explicitly marked in preparation.

### Explicitly requested proxy upgrade

The owner requested enabling Cloudflare proxying for both independently hosted Pages sites, Finance and Atlas, after each origin passed HTTPS verification. The dedicated protected-main workflow verifies the exact existing CNAME records, no overlapping Worker routes, strict TLS at GitHub Pages, and existing host health. It patches only the two proxy flags and sets automatic TTL; verifies real Cloudflare edge HTTPS/content through authoritative DNS; rolls back only the corresponding record on failed verification. It changes no zone TLS mode, security rule, Worker route, or unrelated DNS.
