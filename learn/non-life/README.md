# Non-life actuarial science — a reading-first course

The public entry is [learn.light-year.space/non-life/](https://learn.light-year.space/non-life/). The same static pages are reachable under /learn/non-life/ on GitHub Pages. The root is a concise four-unit route map; the twelve-chapter directory and saved progress have their own page. Content and tools are not stacked into a monolith.

## Structure

- **chapters/** — searchable 12-chapter directory, local progress by chapter.
- **models/** — frequency, severity, contract, aggregate, simulation.
- **inference/** — maximum likelihood, goodness of fit, Bayesian estimation.
- **ratemaking/** — utility and rating.
- **credibility/** — limited fluctuation and Bühlmann.
- Each chapter's default route teaches concepts. Its **formulas/** and **practice/** provide independent formula and worked-problem pages; six chapters have **lab/** for their interactive diagrams and calculators. Three longer lessons are distinct pages: **models/severity/normal/**, **inference/bayes/prediction/**, and **ratemaking/rating/rate-level/**.
- **practice/**, **tools/** and **revision/** are independent course-wide resource indexes. All 36 original worked questions, six diagrams and three calculators remain. A learner can navigate via genuine links even without JavaScript. Contextual links connect prerequisites, e.g. likelihood to MLE and Beta normalization to the relevant formula reference.
- No teacher material, private question stem, or personal record is published. Number references are just study indices. Review progress remains in the same localStorage key.
- **course.js** moves old bookmarks, including course-level and first-generation chapter fragments, to the exact new page with its fragment. All 54 pages and public font assets are allowlisted on the existing Worker; route boundaries remain exact.

## Typesetting decision

The user requested readable, chat-like text and mathematics rather than dense boxes of formulas. Mathematical expressions need clear fractions, sums, roots, scripts and integrals, no CDN dependency, accessible semantic markup, and mobile-safe layout.

- [MDN: MathML](https://developer.mozilla.org/en-US/docs/Web/MathML) and [mathematical fonts](https://developer.mozilla.org/en-US/docs/Web/MathML/Guides/Fonts) explain modern native markup. The prior implementation rendered presentation MathML. Although fractions were correct, the user found the visual density and appearance unsuitable.
- [KaTeX server-side rendering](https://katex.org/docs/api.html) and [output options](https://katex.org/docs/options.html) allow a fixed TeX authoring input to yield static visual HTML together with semantic MathML. **Pinned KaTeX 0.19.4, output htmlAndMathml, pre-rendered at authoring time**, is now selected. It produces consistent TeX-style visual forms using locally hosted CSS and unchanged WOFF2 fonts; no client-side math JavaScript, package installation, third-party resource request or CDN. MIT and SIL OFL license files are bundled. Previous DejaVu Math assets remain for compatibility.
- [MathJax line breaking](https://docs.mathjax.org/en/stable/output/linebreaks.html) offers sophisticated responsive breaking. A larger browser runtime is unnecessary for this curated static course. Very long expressions should be authored as meaningful separate display lines; isolated horizontal scrolling, not page overflow, is the fallback.
- Each expression retains editable LaTeX in its application/x-tex annotation. For an updated page, author the formula as TeX in a single semantic MathML element with that annotation, and render the page using scripts/render_nonlife_math.mjs with KATEX_MODULE pointing to the pinned package's dist/katex.js. The utility checks version, trusts no raw input, throws on invalid TeX, and only renders unconverted source expressions on pages not yet fully converted. For edits to a rendered page, regenerate the replacement expression from the same pinned renderToString API and replace its entire .katex-display (display) or .katex (inline) element. Do not hand-edit KaTeX's generated visual spans or semantic annotation independently.
- Typesetting is only part of the design: a centered approximately 790px textbook reading column; one independent formula line at a time; ample separation of derivation and explanatory prose; numbered steps, non-gold readable text, and quiet result highlights. The overview, concepts, formulas, problems, and labs are separate destinations rather than hidden sections of a long page.

## Quality gates

Check independently solved answers with the stated assumptions and parameterizations, preserve the 12 review weights totaling 100%, and distinguish probability/density, units, conditional/unconditional means, likelihood vs posterior and predictive distribution. CI checks all route aliases and static links, exact course structure, 36 questions, 309 original TeX-source expressions and actual KaTeX visual layout at desktop and mobile viewport widths. CI saves visual audit screenshots of the overview and representative derivations for review. The live smoke test verifies hostname retention, exact routes and representative learner flows after publish.
