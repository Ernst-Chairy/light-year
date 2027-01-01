# Matchday · data and reuse

2026/27 season snapshot, January 1, 2027. This is a personal noncommercial football archive, not a live score service or an official club, league or UEFA site.

## Sources and coverage
- The normalized fixture/score snapshot is in `fixtures.json`: 632 unique match records, 369 completed results, 240 scheduled fixtures, and 23 historical UEFA Champions League result gaps. The Manchester City/United men's first-team filters have 56 and 54 published fixtures respectively (including recorded friendlies); future knockout matches are not invented.
- OpenFootball is CC0; the derived Wikimedia material in the compiled fixture snapshot is distributed under CC BY-SA 4.0. The JSON lists exact source/revision URLs, source dates, licenses and transformations; the visible source section links them. No original provider article text, imagery, branding, player photographs or full restricted database is copied.
- `match-details.json` is a separate independently recorded, narrow factual supplement from the two official club match reports; its per-match source links are displayed. It includes 2 verified starting XIs, one verified technical summary and one explicitly derived halftime score. Its source rights are separate from the CC BY-SA fixture snapshot. Missing formation/positions or statistics are not inferred and no zero is substituted for unknown. This is not tracking data.
- The original stadium background and the separate gateway illustration are original works, not league logos, official photographs or literal tactical data.

## Refresh
Review source freshness, reuse permission, club/competition coverage, kickoff changes and results before replacing either normalized file. Maintain accurate source IDs and date, unique fixture IDs, explicitly labelled nulls, and the separate overlay. Never overwrite valid last-known facts with guessed values or unreviewed bulk data. Then run `python scripts/build_matchday.py` and `python scripts/build_matchday.py --check` from the repository root. This updates the embedded snapshots in both native HTML editions atomically; the original JSON remains available for download. Do not commit raw fetched source pages, credentials or private material.

The companion gateway is `explore/` and the edge worker permits only the reviewed public Matchday paths.
