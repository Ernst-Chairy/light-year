# Matchday · data and reuse

2026/27 season snapshot, January 1, 2027. This is a personal noncommercial football archive, not a live score service or an official club, league or UEFA site.

## Sources and coverage
- The normalized fixture/score snapshot is in `fixtures.json`: 632 unique match records, 369 completed results, 240 scheduled fixtures, and 23 historical UEFA Champions League result gaps. The Manchester City/United men's first-team filters have 56 and 54 published fixtures respectively (including recorded friendlies); future knockout matches are not invented.
- OpenFootball is CC0; the derived Wikimedia material in the compiled fixture snapshot is distributed under CC BY-SA 4.0. The JSON lists exact source/revision URLs, source dates, licenses and transformations; the visible source section links them. No original provider article text, imagery, branding, player photographs or full restricted database is copied.
- `match-details.json` is a separate independently recorded, narrow factual supplement from the two official club match reports; its per-match source links are displayed. As reviewed on January 1, 2027, it contains selected details for 19 completed matches (10 Manchester City and 9 Manchester United), including 18 matches with both confirmed starting XIs, 18 with verified goal chronologies and half-time scores, and 11 with at least one paired technical statistic. Of those, 10 provide total attempts, 9 shots on target, 11 corners, and 11 possession. Four explicitly documented team formations come from official match sources. Reported and derived half-time scores are distinguished; goal-time discrepancies between an official headline and prose are noted. Actual paired metrics and the exact individual source links are preserved, not estimated. Its source rights are separate from the CC BY-SA fixture snapshot. Missing formation/positions or statistics are not inferred and no zero is substituted for unknown. This is not tracking data.
- The stadium image is an original Etihad-inspired architectural impression, not an official photograph or a literal match. The gateway illustration and each room’s geometric backgrounds are original. The data-driven tactical detail never claims unobserved positions.

## Refresh
Review source freshness, reuse permission, club/competition coverage, kickoff changes and results before replacing either normalized file. Maintain accurate source IDs and date, unique fixture IDs, explicitly labelled nulls, and the separate overlay. Never overwrite valid last-known facts with guessed values or unreviewed bulk data. Then run `python scripts/build_matchday.py` and `python scripts/build_matchday.py --check` from the repository root. This updates the shared records.js dataset used by all twelve native HTML pages, while the original JSON remains available for download. Do not commit raw fetched source pages, credentials or private material.

The companion gateway is `explore/` and the edge worker permits only the reviewed public Matchday paths.

## Presentation additions

Original panoramic illustrations (Etihad-inspired midfield, Manchester canal, tactical stadium) are not official photographs. Chinese team names are display aliases keyed to stable club IDs; every source club and English name is preserved. Team W/D/L uses the published full-time/extra-time score, while penalty shootout wins/losses are counted separately. Goals exclude shootout kicks. Technical statistics only appear when documented.

Manchester City vs Hull City (19 Dec 2026): manually recorded official match-statistics facts and goal minutes from the club's match page, distinct from the CC-licensed fixtures. Total shots not calculated; blocked-shot category unreported. No opponent XI is inferred.

The 16 additional reviewed match records are stored with date, verified final score, per-field sources and bilingual evidence notes. Manchester United total shots derived from on-target, off-target and blocked attempts only where the source clearly provides all three. Incomplete opponent metrics and unconfirmed formations remain null; a single-sided observation is documented in its note rather than converted into a two-team comparison.

## Club identifiers
The optional matchday-only crest directory consists of 41 independently matched club IDs, covering all 20 current Premier League teams and 41 of 42 clubs in the two Manchester clubs’ recorded fixtures. The images are linked, not stored in this repository. They are shown solely for noncommercial informational fan use, with visible attribution to [football-logos.cc](https://football-logos.cc/) and its [usage disclaimer](https://football-logos.cc/license/). All marks belong to their respective owners; this site is not affiliated with or endorsed by any club, league or provider. A neutral original abbreviation is shown when a verified crest is missing or cannot load. Additional clubs will be checked individually.
