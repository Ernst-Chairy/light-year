# Real subdomains (deployment candidate)
 
The previous `universe` and `epoch` entries are **HTTP redirects**, not independently served sites. Do not claim otherwise. To serve each collection with an unchanged address bar while preserving the one GitHub Pages origin, use a narrowly routed, free-plan Cloudflare Worker. Source content still lives in this repo; the Worker only selects and rewrites public static paths.

| Host | Origin collection |
| --- | --- |
| journal.light-year.space | /blog/ and dated articles |
| explore.light-year.space | /explore/ and interaction pages |
| projects.light-year.space | /projects/ |
| learn.light-year.space | /learn/ |
| universe.light-year.space | /universe/ |
| epoch.light-year.space | /epoch/ |

## Status and prerequisites

This candidate is NOT deployed. The existing Cloudflare token returned HTTP 403 on read-only Workers scripts and Workers routes API requests (Actions run 52379207842); do not expand permissions without the owner's express consent. No GitHub repository-creation/admin API is available to the current connector, and GitHub Pages supports one configured custom domain per site. Keep the previous valid aliases until verification succeeds.

Use a **separate** short-lived/least-privilege Cloudflare API token if the owner authorizes it: Account Workers Scripts/Workers administration sufficient to create the one specifically named router, Zone Workers Routes Write scoped to light-year.space, and zone lookup as needed; do not change the existing DNS token or request global API key or all-account administrator credentials. Existing DNS and Single Redirect token can be used for a narrowly approved cutover. Store any new token only as GitHub Actions secret, never commit or print it. See the official [authorization documentation](https://developers.cloudflare.com/workers/authorization/workers/) and [routes documentation](https://developers.cloudflare.com/workers/configuration/routing/routes/).

## Sequence

1. Run `node infra/subdomain-router.test.mjs`, check all destination routes are actually on main and working, check current DNS and redirect rules read-only.
2. Review Worker code and use a free Worker with its own name, no data bindings, GET/HEAD only. Deploy as a candidate, without changing the root/www route; validate in an isolated test route, including mobile browser/assets, blog filters, language switch, links, non-root articles and unknown path behavior. The free plan has limits; do not upgrade without approval.
3. Configure only six exact subdomain host routes (no `*.light-year.space/*`). For existing universe/epoch aliases, back up the precise redirect rules; disable them only once Worker/route and DNS/cert coverage are ready. New names must not be created until their origin path is live. Do not modify existing root/www DNS, TLS, DNSSEC or redirects.
4. Verify HTTP and HTTPS each host, no Location to www for collection roots, final hostname equals expected host, title, assets, link navigation, deep articles, search, filters, accessibility and mobile no overflow. Then update the homepage and internal cross-collection links to canonical subdomain URLs. Preserve legacy main paths and feed IDs. If any check fails, restore only the relevant redirect or remove only the new host route/DNS. Maintain per-host rollback information.
5. The Worker uses no credentials in browser requests and never proxies other hosts. Cross-origin localStorage is separate; language preference across hostnames needs an explicit non-sensitive choice, e.g. a first-party language cookie or query propagation, tested before final links switch.

Alternative if the owner prefers no edge Worker: provision a separate public GitHub repository + HTTPS Pages custom domain for each collection, then generate/synchronize public content from main via a tightly scoped deployment workflow. Avoid keeping duplicate manual copies.
