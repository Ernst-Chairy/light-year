# Solar Atlas editorial source

The long one-page encyclopedia was split into an illustrated gateway,
eight individually addressable planetary profiles, comparison lab, energy budget chapter, scale,
worlds, moons, an evidence-led ocean worlds chapter and a Sun and space-weather lab, an exploration gateway with four collections, settlement,
environment comparison, water recovery ledger and sources. The independent light-time feature is
also retained. Source fragments here are editable HTML (bilingual), not
standalone page templates. Edit a fragment and run:

```sh
python scripts/build_universe.py
python scripts/build_universe.py --check
python scripts/test_universe.py
node infra/subdomain-router.test.mjs
python universe/test_atlas_browser.py  # requires Playwright Chromium
```

`manifest.json` defines the actual hierarchy, parent breadcrumbs and legacy
bookmark destinations. Add an exact public route to the edge router and its
test if a new chapter is created; do not open an arbitrary path prefix.
The generator does not fetch external resources or alter editorial text.
Before adding or moving sections, audit article counts, all data/source
links and the existing interactions. Never hand-edit generated HTML.
The 2026-12-29 migration compared all 70 original article texts and 92
distinct external reference links against the generated views; all were
retained. The eight duplicate concise overview cards are deliberate
navigation previews; their full details live only in the individual
planetary profiles. The source path is not a route on the public subdomain.
