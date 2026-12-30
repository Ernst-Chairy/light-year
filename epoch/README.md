# Victoria Epoch · Historical atlas

A static, bilingual historical atlas (1789–1939), separate from the playable Victoria 3 mod project. Explore institutional authority, political economy, international relations, and human consequences. No game mechanics are implemented here.

## Fourth edition · December 2026

The chronicle now includes 66 source-linked historical records across six eras, with eleven long-form dossiers connecting finance and representation, citizenship, labor and insurance, infrastructure and empire, East Asian state-building, the institutions of peace, the fiscal constraints of Haitian sovereignty, the British struggle over representation and fiscal authority (1832–1928), the Zollverein, Meiji land taxation, and the Treaty of Bern. The expanded record includes Haiti, Ireland, Ottoman reform, Egypt, Ethiopia, Australia, Mexico, and the social history of industrial society. Facts and institutional interpretations are labeled separately.

- `index.html`: compact illustrated gateway; `/chronicle/` searchable catalogue; six real era pages; `/dossiers/` directory and eleven independent full-text dossiers; separate sources and method. Bilingual text via `data-en`; Chinese full text readable without JS. The editable source fragments and manifest live in `epoch-src/`; build with `python scripts/build_epoch.py`, check with `--check`. The earlier root hash URLs redirect to the appropriate actual era or dossier page.
- `atlas.css`: responsive independent layout; system fonts and only the portal’s existing illustration and shared local font.
- `atlas.js`: era, region, theme and bilingual keyword filtering, cross-chapter links and language preference using `light-year.language`.
- `test_atlas.py`: validates all IDs, references, region/theme metadata, chronology, dossier links and assets.
- `test_atlas.mjs`: exercises filter, language and bookmark JS behavior using a local DOM fixture.

Preview from repository root:
```sh
python -m http.server 8000
python scripts/build_epoch.py --check
python epoch/test_atlas.py
node epoch/test_atlas.mjs
```

Browse `/epoch/` locally; the public host is [epoch.light-year.space](https://epoch.light-year.space/). The existing exact subdomain route serves this collection. No DNS changes are needed for ordinary content updates.

## Editorial convention

- Keep stable `eNN` and `dNN` identifiers; order the entries by starting date within the existing six periods, retaining broader events across overlapping years. Explicitly label analytical interpretations and avoid implying that a historical ending was inevitable.
- Add new factual summaries only with directly relevant credible sources, favoring digitized documents, legislation, treaties, archives and established institutions. Link to the sources next to entries and add new references to the bibliography. Quote only where essential and properly attributed; write summaries in original language.
- Dossiers should connect evidence and questions, giving particular attention to institutions, political authority, economic constraints, and civilians' experience. Do not invent historical dialogue, claim unimplemented simulation mechanics, or present persecution and aggression as player goals.
- Maintain bilingual parity, accessibility, responsive layout and filter coverage. Run both tests and the repository browser CI after changes. Keep the static entry count and dossier count on the cover consistent. No unsupported statistics or generated historical imagery presented as evidence.

Separate mod source: https://github.com/Ernst-Chairy/victoria-epoch
