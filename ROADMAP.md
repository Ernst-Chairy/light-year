# Light-Year Roadmap

## P0 — Foundation
- Inventory existing routes, links, static assets and deployment; preserve bilingual home and legacy blog URLs.
- Establish shared design tokens, responsive navigation/footer, accessible language switcher and shared testing.
- Confirm Pages settings, custom domain and DNS without changing existing records. Add reproducible CI for HTML/link checks and smoke tests before extending the site.
- Verify Cloudflare integration without revealing credentials; plan idempotent DNS changes with exact record allowlist, dry run, rollback, and explicit review for high-risk changes.

## P1 — Core applications
- Career: public portfolio and skills/resources first; job/company exploration, application tracking, resume/version and interview workflows only with appropriate local or authenticated storage. No real private records in Git history.
- Learn: practical Excel and staged SQL/Python/analytics, English/Japanese learning roadmaps, curated resources, practice and progress. Clearly distinguish local-only from authenticated sync.

## P2 — Content
- Blog: retain Hexo URLs, feed, tags/archive and existing articles, improve reading/search and bilingual navigation.
- Wiki: public knowledge articles on computing, economics, finance, history, philosophy and literature; private notes stay private.

## P3 — Lab
- Preserve and improve orrery, Fogharbor, postcards, existing universe and travel passport. Add meaningful visualizations, timelines, maps, simulations or small tools only after core flows are stable.

## Deployment milestones
Seven active subdomains serve journal, explore, projects, learn, universe, epoch and career. Keep verified root-domain routes as legacy paths. Future candidates: wiki and lab; api only when a real API is needed. Do not create a DNS record for an unprovisioned or unverified service. Evaluate origin routing, domain verification, TLS and origin-separated storage before moving a live route. Use free mature tools, user-owned GitHub/independent domain. No unrelated hosting.
