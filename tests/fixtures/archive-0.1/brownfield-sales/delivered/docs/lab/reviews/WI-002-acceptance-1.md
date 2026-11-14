---
id: WI-002-acceptance-1
type: review
subject: WI-002
kind: acceptance
verdict: ACCEPT
reviewer: ai-lab:acceptance-reviewer
basis: []
date: 2026-10-17
---

# acceptance review — WI-002

## Verdict
ACCEPT — AC-1 to AC-4 MET, each by a test asserting the stated outcome and passing in evidence WI-002-1; every applicable DoD line MET; no blocker.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | quality.md D16 | Evidence used substitute checks for D16 because the DoD's literal command can never print nothing. Already logged at deferred.md:17; not this delivery's fault | none for this item; triage the existing deferred row |

No scope breach. No tests deleted or weakened. `Author Name` never read. `REQUIRED` (8 columns) is not a subset of the Etsy or Shopify header. No 3.11+ APIs used.

Deferred candidate: `salesbook/importers/kdp.py:40-44` `_day_or_none` catches only `ValueError`; an unknown-type row whose `Royalty Date` cell is missing gets `None` from `csv.DictReader`, and `date.fromisoformat(None)` raises `TypeError` instead of giving `day=None`. Malformed-row case outside AC-4, adjacent to the existing malformed-row deferral.

## Per criterion
| Criterion (AC-n / D-n) | Result | Evidence |
|---|---|---|
| AC-1 | MET | Evidence row AC-1 (exit 0); `tests/test_kdp.py:45-53` `Detect.test_detection_matrix` reads the real KDP, `tests/data/etsy-sold-orders.csv` and `tests/data/shopify-orders.csv` headers; kdp.detect true only for KDP; etsy/shopify detect false for it |
| AC-2 | MET | Evidence row AC-2 (exit 0); `tests/test_kdp.py:59-72` asserts 4 Sales, units [3,2,4,4] = 13, (revenue, currency) [(2697,USD),(1698,EUR),(1596,GBP),(1796,EUR)], royalty [612,386,970,1027], `order_id == ""`; hand-checked against the fixture |
| AC-3 | MET | Evidence row AC-3 (exit 0); `tests/test_kdp.py:78-92` channel `kdp` everywhere, sku [B0FAKE0001×2, B0FAKE0002×2]; `test_identical_without_author_name` |
| AC-4 | MET | Evidence row AC-4 (exit 0); `tests/test_kdp.py:98-128` `Excluded(kdp, 2026-09-20, "KENP Read", 4)` and `Excluded(kdp, None, "Free Promotion", 6)`, no Sale from them, 3 known rows parse |
| D1 | MET | all ACs |
| D2 | MET | Verification 1–3: 30 tests OK; `git diff --stat tests/test_salesbook.py` empty; nothing staged; grep no match |
| D3 | MET | code/test changes are exactly the 3 `files`; others under `docs/lab/` only; `importers/__init__.py` untouched (kdp not registered) |
| D4 | MET | `docs/lab/deferred.md:19` (Q-018) |
| D5 | MET | `Python 3.14.4`, test command recorded, `cmp` byte copy; fixture committed with the item (Q-017) |
| D6 | N/A | summary output not changed |
| D7 | N/A | CLI output not changed |
| D8 | MET | `kdp.py:6-9` stdlib + project imports only; no manifest |
| D9 | N/A | CLI output not changed |
| D10 | MET | no `open`/write in `kdp.py` |
| D11 | N/A | no CLI failure path added |
| D12 | N/A | no network call |
| D13 | N/A | no conversion in this item |
| D14 | MET | 30 OK; `git diff --stat v0.3.0 -- tests/test_salesbook.py tests/data` empty |
| D15 | N/A | kdp not registered; Etsy/Shopify path untouched; test_salesbook passes |
| D16 | MET | nothing staged; `git ls-files '*.pyc'` empty; literal command defect already at deferred.md:17 |
