# Changelog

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
