# Architecture and baseline audit

界面布局与共享设计标记 / Public interface conventions: [DESIGN.md](DESIGN.md).

Baseline: 2026-12-29 Beijing time, main commit `5f92decf74071846a3cbaefd8118ffee9452bc4c`. [Latest successful Pages run for this commit](https://github.com/Ernst-Chairy/light-year/actions/runs/52353840585).

| Route / path | Current implementation |
|---|---|
| / | Bilingual HTML portal; `home/home.css`, `home/home.js`, illustrated sections, feed/search |
| /about/ | Standalone bilingual public introduction on the main site |
| /blog/, /2024/…, /2025/…, /2026/… | Static journal: four preserved original posts, eight AI-assisted retrospectives, two new series entries and two legacy pages; search, category and chronology controls precede all entries |
| /blog/observations/, /blog/fusheng/ | Dedicated journal series; actual publication dates and separate subject chronology; filters scoped to each series, original post and Atom IDs preserved |
| /archives/, /tags/ | Legacy URL compatibility only; lightweight redirects to filtered journal views canonical to /blog/, not duplicate navigation destinations |
| /explore/, /projects/ | Dedicated bilingual collection landing pages; home navigation and cards link to them |
| /learn/ | Bilingual course catalogue and general learning roadmap; seven open courses (non-life, Japanese, English, Excel, project delivery, SQL and Python), explicitly planned future learning areas |
| /learn/non-life/ | Four-unit course overview, separate searchable chapter directory, 12 actual concepts pages, 12 formula pages, 12 exercise pages, six labs and three deep walkthroughs (54 public pages total). Static KaTeX 0.19.4 visual HTML and semantic MathML from editable TeX, bundled licensed WOFF2; 36 exercises, six diagrams and three calculators; contextual knowledge links, backward-compatible hash routes, local-only progress. |
| /learn/japanese/ | Independent Japanese gateway and ten exact child routes; kana/sound-pattern chart, five original mini-lessons (conversation, particles, polite verb forms), independent starter and grammar practice rooms (12+8 questions), roadmap; generate from japanese-src, retain old bookmarks and separate local-only state |
| /learn/english/ | Independent English gateway and seven exact child routes; four authored speaking lessons including a data briefing, 12 original quiz questions unchanged with local-only progress, official resource roadmap, canonical fragments in english-src and preserved bookmarks |
| /learn/career-roadmap/ | Public four-week career study pathway, generated from roadmap-src/career.py; four independent week pages, 24 original practice tasks, two project deliverables, and local-only completion flags; no personal calendar or job records |
| /learn/excel/ | Bilingual practical Excel course, separate cleaning and analysis lessons, public fictional CSVs, source excel-src and deterministic scripts/build_excel.py; exact public paths and no personal workbook storage |
| /learn/project-management/ | Three independent bilingual pages covering deliverable-based WBS, RACI and critical-path scheduling, cost reconciliation, risk vs issue and an interactive recovery comparison. Four fictional CSVs reuse the Career rollout task graph; deterministic generator and precise public paths, no private inputs. |
| /learn/sql/ | Four independently readable bilingual pages, six relational tables derived from the fictional PM case, 16 actual SQLite-verified query results, seed/answer SQL and optional local read-only Python runner. Exact routes, no browser execution or remote storage. |
| /learn/python/ | Four independent bilingual pages: Python/pandas import, duplicate and missing values, validated merges, pivots, forecasts, charting and export. Deterministic ZIP reuses fictional PM/SQL case; actual pandas outputs reconciled with SQLite. Exact asset paths, no remote execution or personal data. |
| /universe/ | Independent bilingual Solar Atlas gateway and 22 generated pages plus /light-time/. Eight planetary profiles and comparison lab, scale, other worlds and 13 moons, exploration gateway with four independent collections (14 civilian launchers, 15 mission entries, history and updates), settlement/environment comparison, sources; generated from universe-src, exact routes and legacy bookmark mapping; self-hosted HTML/CSS/JS |
| /epoch/ | Bilingual Victoria Epoch historical chronicle, 1789–1939; 18 independently generated pages; 59 canonical records across six era pages, independent bilingual search index, seven individual deep dossiers, separate guides and sources; exact routes and legacy anchors, separate from the actual Victoria 3 mod |
| /orrery/, /harbor/, /postcards/ | Three native HTML/CSS/JS interactive apps |
| /second-page/, /second-page/daily-routine.html | Existing legacy pages, retained |
| /lab/ | Shared assets, navigation and orbital code; no index page yet |
| /career/ | Public bilingual career exploration; canonical host https://career.light-year.space/; four independent occupational practice paths, two worked case studies, six downloadable original synthetic datasets/templates and temporary in-memory evidence checklist. No personal data or authenticated tracking |
| /wiki/ | No dedicated entry page yet |

`CNAME` is `www.light-year.space`, and the repository has GitHub's dynamic Pages build/deployment runs; repo-owned static blog checks and Cloudflare infrastructure workflows; no Hexo source project (package manifest/config) in the historical audited tree. Existing generated pages should not be overwritten by a full Hexo deploy. The blog now generates from `blog/posts.json` and `blog/content/` using the standard-library-only `scripts/build_blog.py`; it is published as ordinary static HTML, with no Hexo runtime or build step on Pages.

**Audit:** all 18 HTML files were read at the baseline and have viewport metadata. Static relative/root-relative HTML href/src path inspection found one distinct missing target (`/favicon.png`, referenced by 12 legacy pages). This excludes generated JS links, fragments, external URLs and runtime behavior. Live HTTP, DNS, mobile rendering, application state and token checks still require verification. A successful Pages build is not equivalent to a complete browser test.

**State:** existing browser localStorage is origin-specific (see [home maintenance notes](home/README.md)). Moving apps to subdomains changes their origin and does not automatically migrate language, game progress or other state. Preserve and test existing behavior before considering explicit export/import or shared authenticated storage.

**Subdomain status:** verified host-retaining HTTPS routing is active on `journal`, `explore`, `projects`, `learn`, `universe`, `epoch` and `career.light-year.space`. The Cloudflare Worker selects public static collection paths on the existing GitHub Pages origin. The previous universe/epoch redirects are disabled, not deleted; root/www DNS, DNSSEC and billing were not changed. The public audit [52385136118](https://github.com/Ernst-Chairy/light-year/actions/runs/52385136118) confirmed 200, matching `X-Light-Year-Subdomain` and final hostname for each host. The subsequent [asset repair audit 52385818069](https://github.com/Ernst-Chairy/light-year/actions/runs/52385818069) verified shared blog CSS/JS on Explore and Projects (200) while restricted paths remain 404. See [routing and rollback](infra/SUBDOMAINS.md). Original paths and Atom entry IDs remain available.

**Editorial policy:** the public journal contains only non-sensitive, independently rewritten themes. Original source-note date controls archive chronology; publication metadata uses the actual editorial date. Article cards and pages distinguish AI-assisted retrospectives from the four original entries. Do not store private raw chats/OneNote text or private source links in the repository.
