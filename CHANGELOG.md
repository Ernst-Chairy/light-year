# Changelog

## 2026-12-29 — Independent Solar Atlas and Victoria Epoch chronicle
- Rebuilt `/universe/` as a bilingual space encyclopedia with planet profiles, launch vehicles, space exploration missions and carefully labeled future settlement scenarios, with dated primary source links.
- Added `/epoch/`, a bilingual interactive historical atlas from 1789 to 1939, with eras, region/theme/search filters and cited archival materials. It is a narrative companion, not the implemented Victoria 3 mod.
- Portal links and shared language preference updated; responsive interaction coverage added to browser CI.
- Cloudflare single-provider DNS, strict TLS, HTTPS redirects, CDN proxy and DNSSEC have been verified; no DNS edits in this content PR.

## 2026-12-29 — Mobile navigation fix
- Scoped the portal menu styles to its own masthead and restored blog header/previous-next navigation to document flow. Added viewport, scroll and overlap regression checks.

## 2026-12-29 — Static blog migration
- Migrated four original posts and two legacy pages to a responsive independent blog, with original text, dates, anchors and URLs retained, plus local full-text search, bilingual interface, tags/archive and feed.
- Added editable HTML bodies, JSON catalog, dependency-free static generator and automated tests. Old theme assets are not loaded; public asset paths are retained for compatibility.
- Pages serves the site directly; Netlify account linkage has not been changed.

## 2026-12-29 — Foundation audit and planning
- Documented the current static Pages architecture, route inventory, preservation requirements and phased roadmap.
- Audited 18 HTML files at `5f92decf`, including a static link-path scan; identified missing legacy favicon. No application code, DNS record or production domain settings were changed by this documentation update.
- Latest observed Pages run at the audit baseline: [success](https://github.com/Ernst-Chairy/light-year/actions/runs/52353840585). Runtime/mobile and DNS/token checks remain pending.

## Existing baseline
- Bilingual illustrated portal and retained Hexo blog at `ba75f1dc`.
- Orrery, Fogharbor and Star Mail with local travel passport at `5f92decf`.

## 2026-12-29 — Visitor experience, editorial journal and learning

- Separate Explore and Projects landing pages and visible Learn entry.
- Single Journal destination; search, category and date filters above posts with shareable query parameters. Old archive/tag permalinks remain compatible.
- Eight original editorial retrospectives with source chronology and actual release date; four prior original articles remain unmodified.
- Original bilingual non-life actuarial study guide: 12 learning modules, 12 example problems, three calculators and local-only progress.
- Prepared and locally tested a narrowly scoped subdomain route candidate; no live DNS or Worker changes in this release. Existing aliases remain redirects until independently verified host routing is ready.
