# The Light-Year reading room · 光年视觉规范

**One family, several rooms.** The portal is the cover, not a template for every page. Journal opens with writing; Learn opens with available courses; the atlases open with tools and primary sources. Compact gateways should not compete with the material they introduce.

| Decision | Shared convention | Local expression |
| --- | --- | --- |
| Ground and ink | Midnight `#080e1d`, quiet navy surfaces, near-white body copy and cool secondary text | Epoch keeps warm paper and dark print beneath a midnight binding; Fusheng keeps its original illustrations and neutral reading sheet. |
| Hierarchy | Small kicker → descriptive title → next useful action. Keep first content in view. | Solar has orbital graphics, Learn uses course marks, Career retains its compass; mobile treats decorations as subordinate. |
| Wayfinding | Light-Year star and wordmark, section label, local links, language switch with a visible focus ring. Use real anchors. | The Solar topic bar scrolls horizontally on narrower screens. The specialist apps keep their original controls. |
| Type | Self-hosted Cormorant wordmark with CJK serif fallback; system sans for interface and plain prose. | Maths remains KaTeX with its own fonts and line breaking. No global heading or equation reset. |
| Space | Up to 74rem for navigation, 65ch for long passages, 1.1–4.5rem side gutters. Cards use a 14px radius; controls use a 10px radius. | The catalogue shows three courses side-by-side on desktop and readable stacked cards on phones. |
| Colour | Amber is a small brand cue, never a default for paragraphs. Do not convey state by colour alone. | Mineral blue for astronomy, sage for study, ink and paper for historical sources. |

**Implementation.** Reusable tokens and explicitly opted-in masthead controls live in [home/design.css](home/design.css). Domain stylesheets own their compositions. Home, About, the editorial sections and the legacy lab pages already share the portal palette via home.css. The quantitative textbook stays self-contained: its tested contents, formula layout and fonts do not depend on the site stylesheet. The public Career route allows only the exact design stylesheet, licensed wordmark font and existing star asset, not a folder of resources.

**Regression checks.** Run `python scripts/test_design.py` with the project’s Playwright/Chromium installed. It visits 17 entries at 390, 820 and 1440 CSS pixels, checks overflow and compact entry points, and optionally writes screenshots with `DESIGN_SHOTS`. On pull requests CI also captures the base revision under identical settings for a before/after comparison. Existing interaction tests remain authoritative for atlas filters, language choice, journal search, lesson flow and mathematics.
