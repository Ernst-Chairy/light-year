# Architecture and baseline audit

Baseline: 2026-12-29 Beijing time, main commit `5f92decf74071846a3cbaefd8118ffee9452bc4c`. [Latest successful Pages run for this commit](https://github.com/Ernst-Chairy/light-year/actions/runs/52353840585).

| Route / path | Current implementation |
|---|---|
| / | Bilingual HTML portal; `home/home.css`, `home/home.js`, illustrated sections, feed/search |
| /blog/, /archives/, /tags/, /2025/... | Independent static blog; four original articles, two legacy pages; retained tag/archive URLs and Atom feed |
| /universe/ | Independent bilingual Solar Atlas: solar system, civil launch vehicles, exploration missions and future settlement scenarios; static HTML/CSS/JS |
| /epoch/ | Bilingual Victoria Epoch historical chronicle, 1789–1939; era/region/theme/search filters; separate from the actual Victoria 3 mod |
| /orrery/, /harbor/, /postcards/ | Three native HTML/CSS/JS interactive apps |
| /second-page/, /second-page/daily-routine.html | Existing legacy pages, retained |
| /lab/ | Shared assets, navigation and orbital code; no index page yet |
| /career/, /learn/, /wiki/ | No dedicated entry pages in the audited main tree; check for existing work outside this repository before rebuilding |

`CNAME` is `www.light-year.space`, and the repository has GitHub's dynamic Pages build/deployment runs; no repository-owned `.github/workflows` files or Hexo source project (package manifest/config) in the historical audited tree. Existing generated pages should not be overwritten by a full Hexo deploy. The blog now generates from `blog/posts.json` and `blog/content/` using the standard-library-only `scripts/build_blog.py`; it is published as ordinary static HTML, with no Hexo runtime or build step on Pages.

**Audit:** all 18 HTML files were read at the baseline and have viewport metadata. Static relative/root-relative HTML href/src path inspection found one distinct missing target (`/favicon.png`, referenced by 12 legacy pages). This excludes generated JS links, fragments, external URLs and runtime behavior. Live HTTP, DNS, mobile rendering, application state and token checks still require verification. A successful Pages build is not equivalent to a complete browser test.

**State:** existing browser localStorage is origin-specific (see [home maintenance notes](home/README.md)). Moving apps to subdomains changes their origin and does not automatically migrate language, game progress or other state. Preserve and test existing behavior before considering explicit export/import or shared authenticated storage.
