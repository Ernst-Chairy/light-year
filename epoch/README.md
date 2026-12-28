# Victoria Epoch · Historical atlas

A static, bilingual historical atlas (1789–1939) separate from the playable Victoria 3 mod project. The atlas focuses on institutional authority, political economy, international relations, and human consequences. No game mechanics are implemented here.

- `index.html`: self-contained chronicle and source catalogue; full Chinese chronicle remains available without JavaScript.
- `atlas.css`: responsive independent layout; no external fonts or dependencies.
- `atlas.js`: era, region, theme and bilingual keyword filtering; stores language preference using `light-year.language`.

Preview with `python -m http.server 8000` at repository root and browse `/epoch/`. To deploy independently to a future subdomain, publish this directory as the document root (relative assets are used). No DNS configuration is required by the atlas itself.

Historical entries are original summaries and analytic interpretations, with archival or institutional links for further reading. Review and expand the source catalogue as entries grow. The content does not present political repression or aggression as player objectives.

Separate mod source: https://github.com/Ernst-Chairy/victoria-epoch
