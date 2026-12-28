# Development tasks

## Baseline completed
- [x] Read main repository metadata, full recursive tree and branch inventory.
- [x] Check open PRs (none at baseline), recent Actions (latest Pages deployment successful), CNAME and existing maintenance docs.
- [x] Identify 18 HTML pages, scan static internal href/src references and note missing favicon.

## Next
- [x] Verify live root/www HTTPS and canonical behavior, Cloudflare CDN and DNSSEC; maintain browser regression tests.
- [ ] Verify if an existing Career workbench exists elsewhere before building; do not publish personal data.
- [x] Replace Hexo theme references (including missing favicon), keep original article URLs and add a static link test.
- [x] Confirm production GitHub Pages deployment independently of Netlify; owner removed legacy Netlify project.
- [ ] Establish one shared navigation/design and accessible bilingual controls without breaking existing apps.
- [x] Verify DNS/Pages configuration and token; Cloudflare-only authoritative DNS, strict TLS and DNSSEC confirmed.
- [ ] Verify two new project routes and their alias subdomains after deployment; no dangling DNS records.
- [ ] Build public Career and Learn route MVPs; choose safe state storage and test import/export or authentication before adding private functionality.
- [ ] Continue with Blog/Wiki, then extend Lab.

## Coordination
At the start of each session read the latest main HEAD, PRs, Actions and these files; if another worker is writing, wait. Keep one feature branch per stage; verify the exact head, review the patch, test, merge, verify deployed URLs and update CHANGELOG/TASKS. Never create a second copy of an existing feature just because it is not yet documented.
