# Portal editions

The opening landscape, personal wish, and star wordmark are the visual center of Light-year. The featured work follows the opening image; articles use a lead story and a shorter reading list; the project catalogue is a sequence of illustrated spreads. Keep headings concise, use imagery that describes the actual work, and reduce framed decoration.

## Language and links

The four portal gateways have actual English and Simplified Chinese HTML editions: home, about, explore and projects. The English source is the root page; `scripts/build_zh_portal.py` renders the corresponding `/zh/` edition from the original Chinese copy. Both work without JavaScript. A language action changes the URL and saves the shared preference for legacy bilingual collections. An explicit portal URL takes precedence. Legacy article links retain their original language and permalinks.

After updating the English or Chinese copy, run:
```sh
python scripts/sync_portal_assets.py
python scripts/build_zh_portal.py
```
The portal browser check exercises both languages, seven viewport widths, search, navigation and edition switching. It produces screenshots but never publishes anything. The legacy collections are being migrated separately.
