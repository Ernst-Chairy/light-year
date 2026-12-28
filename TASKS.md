# Development tasks

## Baseline completed
- [x] Read main repository metadata, full recursive tree and branch inventory.
- [x] Check open PRs (none at baseline), recent Actions (latest Pages deployment successful), CNAME and existing maintenance docs.
- [x] Identify 18 HTML pages, scan static internal href/src references and note missing favicon.

## Next
- [ ] Verify actual live root/www HTTP status, page content, TLS and canonical behavior; check existing routes on desktop and mobile.
- [ ] Verify if an existing Career workbench exists elsewhere before building; do not publish personal data.
- [x] Replace Hexo theme references (including missing favicon), keep original article URLs and add a static link test.
- [ ] Confirm deployment and Netlify project/repository linkage before disconnecting any legacy service.
- [ ] Establish one shared navigation/design and accessible bilingual controls without breaking existing apps.
- [ ] Confirm DNS/Pages configuration and token via a minimal read-only secret-backed check. Do not alter DNS until target services are provisioned and tested.
- [ ] Build public Career and Learn route MVPs; choose safe state storage and test import/export or authentication before adding private functionality.
- [ ] Continue with Blog/Wiki, then extend Lab.

## Coordination
At the start of each session read the latest main HEAD, PRs, Actions and these files; if another worker is writing, wait. Keep one feature branch per stage; verify the exact head, review the patch, test, merge, verify deployed URLs and update CHANGELOG/TASKS. Never create a second copy of an existing feature just because it is not yet documented.
