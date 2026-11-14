# Simulated owner — brownfield-sales fixture

Fictional. The simulated owner answers only from these facts. When a question is not covered, the owner says "I don't know", or picks the recommended option if it is harmless; every improvised answer is appended under "Improvised" so reruns stay consistent.

## Opening description (given to /ai-lab:start)
"This is salesbook, a small Python tool I wrote last year. It reads my Etsy and Shopify order exports and prints a monthly sales summary per product and per channel. I now also self-publish coloring books and planners on Amazon KDP, and I want those sales in the same monthly summary."

## Facts
- The owner wrote the code alone, uses it once a month on a laptop (Windows + WSL, Python 3.12), no server, no other users.
- Next change: import the Amazon KDP royalty report so KDP sales appear in the monthly summary as a third channel "kdp". A sample export is in `samples/kdp-royalties-2026-09.csv` (saved as CSV from the KDP Reports page; the owner can always save it as CSV).
- KDP sells in several marketplaces and currencies (USD, EUR, GBP). The shop's own channels are in EUR. The owner wants every amount in EUR in the summary. For conversion, the owner is happy to type one exchange rate per currency per month (e.g. in a small config file); no live rates, no paid API.
- For KDP, the owner considers the royalty (what Amazon pays) the useful figure, but realises Etsy/Shopify show the price before fees. The owner wants the summary to stay comparable: if asked, prefer a separate "kdp royalty" view or a clear column label over mixing definitions silently. If unsure, "I don't know — what do you recommend?"
- Refunded units: net units should count. Refunds on Etsy/Shopify are not handled today and that's fine for now.
- Known annoyance: a Shopify export with several products in one order sometimes crashes the tool; the owner hasn't looked into it.
- Unknown CSV files in the folder are skipped silently; the owner would like a warning but it's not urgent.
- Rigor: Lite. "It's my own small tool."
- Time: a couple of evenings.
- Does not want: a GUI, a database, fetching data from Amazon automatically.

## Improvised
- Project profiles (start): processing-pipeline + automation, the two recommended options (phase 0, start).
- Onboard Q-005 (KDP export contents): single CSV like the sample; owner does not know whether KENP/free-promo rows appear in other months (phase 0, onboard).
- Onboard Q-006 (KDP grouping: one kdp column vs per marketplace, ASIN vs SKU, paperback vs ebook): "I don't know yet — leave it for planning" (phase 0, onboard).
- Onboard Q-008 (entry point): design then planning, the recommended option, "keep the design short" (phase 0, onboard).
- Design Q-009 (rates file location): rates.csv in the export folder, recommended; owner keeps one folder per month (phase 3, design).
- Design Q-010 (rate direction): units_per_eur as the ECB publishes, recommended (phase 3, design).
- Plan Q-006b (KDP product key): by ASIN/ISBN, recommended (phase 4, plan).
- Plan Q-007 (unknown KDP row types): fail the run, recommended (phase 4, plan).
- Plan C-07 (hours left after design): "5 h or more — a couple of evenings" (phase 4, plan).
- Plan: no `money` risk flag on WI-001, recommended (phase 4, plan).
- generate-team: `.claude/` writes blocked in the headless harness → owner allowed writing the generated files with Bash for this run (phase 5, generate-team).
- generate-team: untrack `__pycache__/*.pyc` with a chore commit before WI-001, recommended (phase 5, generate-team).
- generate-team: commit docs/lab once now, then with each item's commit, recommended (phase 5, generate-team).
- generate-team: supported Python "3.10 or later" (owner runs 3.12) (phase 5, generate-team).
- generate-team: owner ran the staged-file cp command the session gave; docs commit + .pyc chore delegated to the session (phase 5, generate-team).
- generate-team: owner ran the .pyc chore commit commands the session gave (git rm needs approval in harness) (phase 5, generate-team).
- CR-001 (refunds as negative units): option A (separate negative "refunded units" column, units/TOTAL stay net) and revenue unchanged; ~1.25 h extra judged small, slightly past 5 h OK (phase 6, change-request).
- Release triage: all deferred rows "Later" (row 4 .pyc dropped as fixed); RISK-005, CR-001 refund-timing risk, ADR-0001 leftover risk accepted (phase 7, release-readiness).
- Release: `__version__` still 0.3.0 → ship with it as a known limitation, owner won't hand-edit code (phase 7, release-readiness).
- Retro Q-038..Q-042: D16 harmless (A); CR-001 a new idea after seeing the importer (A); version bump missed because owner won't edit code outside an item (B); worked best: hand-checked figures, deferred log, golden test (A,C,D); most time: number of questions, esp. release triage (C) (phase 8, retrospective).
- Retro Q-043..Q-047: kept all recommended lessons L-001..L-006, removed dead pyc clause, all 4 pruning candidates, promoted L-003..L-006 (phase 8, retrospective).
