---
id: WI-002
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, design, ADR-0003, backlog]
last_updated: 2026-10-17
profile: processing-pipeline
epic: none
traces: [R-001, R-002, R-003, R-007]
kind: new
execution: accepted
risk_flags: []
files: [salesbook/importers/kdp.py, tests/test_kdp.py, tests/data_kdp/kdp-royalties-2026-09.csv]
size: S
base_commit: 851d7bf
---

# WI-002: Add the KDP importer (detect, parse, `Excluded`)

## Goal
`salesbook/importers/kdp.py` recognises a KDP royalties header and turns each row into a native-currency `Sale` (channel `kdp`, keyed by ASIN/ISBN), or into an `Excluded` record when the transaction type is unknown.

## Context
- [design § KDP importer](../../03-design/design.md#kdp-importer) — the 8 `REQUIRED` columns (no `Marketplace`: the Q-006 channel does not read it), `KNOWN_TYPES`, the two seams.
- [design § Sale](../../03-design/design.md#sale) — KDP mapping: units = `Net Units Sold`; revenue = `to_cents(Avg. Offer Price without tax) × Net Units Sold` (native); royalty = `to_cents(Royalty)`; currency = `Currency`; `order_id = ""`.
- [design § Personal data](../../03-design/design.md#personal-data) — never read `Author Name`.
- [ADR-0003 § Decision](../../decisions/ADR-0003-unknown-kdp-rows.md#decision) — `Excluded` fields (from WI-001); `line` is 1-based with header = 1; `day=None` when unparsable; `parse` returns `Sale | Excluded`.
- [backlog § Planning decisions](../backlog.md#planning-decisions) — Q-006: `channel_of(row) = "kdp"`, `product_key(row) = ASIN/ISBN` (paperback and ebook are separate products); `Sale.sku = product_key(row)`.
- [conventions § Rules](../../05-enablement/conventions.md#rules) — importer interface, `REQUIRED` not a subset of another header, lowercase channel, KDP fixture outside `tests/data/` (RISK-001).
- Planner decisions: `day = date.fromisoformat(Royalty Date)`; `line` = index in `rows` + 2; title = `Title` stripped; the fixture is a byte copy of `samples/kdp-royalties-2026-09.csv`; do not register the importer (WI-003 registers it together with the summarize guard).

## Acceptance criteria
### AC-1: Only KDP headers are detected (R-001, RISK-005)
- Given the header of `tests/data_kdp/kdp-royalties-2026-09.csv` and the headers of the Etsy and Shopify files in `tests/data/`
- When `kdp.detect`, `etsy.detect` and `shopify.detect` are called on each
- Then `kdp.detect` is true only for the KDP header, and `etsy.detect` and `shopify.detect` are false for it
- Verify: unit test in `tests/test_kdp.py`

### AC-2: Sample rows parsed in native currency (R-002, R-003)
- Given the 4 rows of the fixture
- When `kdp.parse(rows)` runs
- Then it returns 4 `Sale`s with units 3, 2, 4, 4 (total 13), revenue 2697 USD, 1698 EUR, 1596 GBP, 1796 EUR, royalty 612, 386, 970, 1027, and `order_id == ""`
- Verify: unit test in `tests/test_kdp.py`

### AC-3: Q-006 grouping (R-001)
- Given the parsed fixture rows
- When channel and product key are read
- Then `channel_of(row) == "kdp"` and every `Sale.channel == "kdp"`; `Sale.sku` is `B0FAKE0001` for rows 1–2 and `B0FAKE0002` for rows 3–4; the result is identical when the `Author Name` key is removed from every row
- Verify: unit test in `tests/test_kdp.py`

### AC-4: Unknown types become `Excluded`, never `Sale` (R-007)
- Given in-test rows mixing known rows, a `KENP Read` row dated `2026-09-20` at index 2, and a `Free Promotion` row with `Royalty Date` = `n/a`
- When `kdp.parse(rows)` runs
- Then each unknown row becomes `Excluded(channel="kdp", day, row_type=<raw type>, line=<index + 2>)`, with `day=None` for `n/a`; no `Sale` comes from them, and the known rows still parse
- Verify: unit test in `tests/test_kdp.py`

## Files / components
- `salesbook/importers/kdp.py` (new) — `REQUIRED`, `KNOWN_TYPES`, `detect`, `parse`, `channel_of`, `product_key`.
- `tests/test_kdp.py` (new) — AC-1 to AC-4.
- `tests/data_kdp/kdp-royalties-2026-09.csv` (new) — copy of the sample.

## Run specification
Entry point `python3 -m unittest discover -s tests` from the repo root. Python 3 stdlib only (`csv`, `datetime`); record `python3 --version` in evidence. No seed or config. Input: the committed fixture and in-test rows. Metric: exact native cents and units per row (AC-2); threshold is equality.

## Out of scope
- Registering `kdp` in `IMPORTERS`, `load`, `summarize`, `render` (WI-003); the CLI (WI-004); EUR conversion (WI-001).
- Per-marketplace channels or SKU mapping (Q-006 answered otherwise).
- New entries in `KNOWN_TYPES` (KENP, free promotions): a change request (ADR-0003).
- Handling malformed known rows, such as an empty `Net Units Sold` ([deferred](../../deferred.md)).

## Verification
1. `python3 -m unittest discover -s tests` — all pass; `tests/test_salesbook.py` still passes unchanged (nothing new in `tests/data/`).
2. `git diff --stat tests/test_salesbook.py` — no output; `git diff --cached --name-only` lists no `.pyc` (D16).
3. `grep -n "Author Name" salesbook/importers/kdp.py` — no match.
