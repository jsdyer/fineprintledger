# Fine Print Ledger

[Search Canadian deceptive marketing cases](https://coolcode.ca/fineprintledger/) by company, keyword, recorded stage, issue and index year. [Cineplex timeline](https://coolcode.ca/fineprintledger/cases/cineplex-online-booking/) · [Ticket pricing settlements](https://coolcode.ca/fineprintledger/cases/ticket-fees/).

<!-- coolcode:guide -->
Search a company or practice and filter by the stage recorded in the Competition Bureau index. Compare the two Bell entries from 2015 and 2019, or open the Cineplex timeline to distinguish the Tribunal decision, the appeal decision and the later application for leave. Each source link opens the document associated with that entry. The date on a card is the Bureau index date. Text searches run locally and filter choices can be shared through the page URL.
<!-- /coolcode:guide -->

The reviewed December 2, 2026 edition covers 49 rows of the [Competition Bureau’s English case index](https://competition-bureau.canada.ca/en/deceptive-marketing-practices/cases-and-outcomes). Each row links to its announcement and carries a manually reviewed summary of the stage and practice. The index covers cases the Bureau made public from 2015 onward. It includes investigations, applications, settlements, judgments and sentences. Each stage describes the dated record. The index is not a complete court docket. The Cineplex guide also cites [Supreme Court of Canada file 42267](https://www.scc-csc.ca/cases-dossiers/search-recherche/42267/). Its editorial review date is separate from the automated index check. The basic case list, guide and official documents all work without JavaScript. There are no accounts, advertising, or third-party search requests.

## Expand or customize

The public records in `web/data/index.json` contain the name, product/service, date, document links and a SHA-256 of that row’s visible source cells. The corresponding `reviews.json` maps each signature to its reviewed stage, practice and short summary. Names can occur more than once. All filter options come from the current edition.

Run `python scripts/check_source.py` to check the official live index. A weekly workflow verifies the reviewed rows and advances the published check timestamp only after a successful match. A changed case, link, date or new row stops the check. The existing edition stays available. For an editorial update, use `fetch()` in `scripts/check_source.py` to read the new normalized index, follow the official documents, update both data files and set the edition date, count and entry date range in `web/data/status.json`. Run the checker against that reviewed edition and rerun the build and tests. Prior approved editions remain available in Git history. The court timeline in `scripts/ledger_pages.py` requires its own dated review.

Run `node --test tests/*.test.mjs`, `python -m unittest discover -s tests -v`, `python scripts/build.py` and `python tests/browser_smoke.py` (Chromium/Playwright). The default build works offline. Push the tested source to main for GitHub Pages. The scheduled workflow has a manual dispatch, a separate inactivity guard and a published retrieval timestamp for the CoolCode watchdog.
