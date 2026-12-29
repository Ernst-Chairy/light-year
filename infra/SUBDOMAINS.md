# Real subdomains (active)
 
The previous `universe` and `epoch` entries were HTTP redirects. A narrowly routed Cloudflare Worker now serves six collections while retaining their hostnames and preserving the one GitHub Pages origin. Source content still lives in this repo; the Worker only selects and rewrites public static paths.

| Host | Origin collection |
| --- | --- |
| journal.light-year.space | /blog/ and dated articles |
| explore.light-year.space | /explore/ and interaction pages |
| projects.light-year.space | /projects/ |
| learn.light-year.space | /learn/ catalogue; /non-life/ maps to /learn/non-life/; /japanese/ maps to /learn/japanese/; /english/ maps to /learn/english/ |
| universe.light-year.space | /universe/ |
| epoch.light-year.space | /epoch/ |

## Verified status (2026-12-29)

- Public read-only [audit 52385136118](https://github.com/Ernst-Chairy/light-year/actions/runs/52385136118) confirmed all six public recursive HTTPS requests returned 200, matching `X-Light-Year-Subdomain` and preserved final hostnames.
- Follow-up [asset repair audit 52385818069](https://github.com/Ernst-Chairy/light-year/actions/runs/52385818069) confirmed the exact shared `/blog/blog.css` and `/blog/blog.js` return 200 on Explore/Projects without exposing `/blog/`, raw post content or metadata; all six roots and www remained 200.
- All six exact host routes are active. Previous universe/epoch Single Redirect rules are disabled, not deleted, to retain rollback options. Root/www DNS, DNSSEC and billing were unchanged. No wildcard route was configured.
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
