---
id: WI-045
type: work-item
status: draft
version: 0.2
depends_on: [WI-041, design, nfr]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-05
traces: [R-008, R-011, R-013, NFR-003, NFR-013, NFR-019]
kind: new
execution: todo
risk_flags: []
files: [pipeline/tools/wclab/checks.py, pipeline/tools/tests/test_checks.py, pipeline/RUNBOOK.md]
size: S
---

# WI-045: Build the listing check and the shop-test log

## Goal
`wclab listing-check` refuses any design that is not fully traced, kept, reviewed and labelled. Each pass records the owner's label confirmation and makes sure the design has exactly one row in the shop-test log.

## Context
- [design § verification strategy](../../03-design/design.md#verification-strategy) — NFR-003/NFR-004/NFR-013/NFR-019/M-09 row: the owner confirms the C-11 label is in the first lines; answer and date go to `disclosure.label_confirmed`; "no" fails.
- [design § master export](../../03-design/design.md#master-export) — refuse without a `master` block; re-hash the master on every call.
- [design § run record](../../03-design/design.md#run-record) — `purpose`: refuse anything but `shop`.
- [design § identifiers](../../03-design/design.md#identifiers) — the owner types the candidate ID into the Shopify SKU field.
- [brief § requirements](../../02-definition/brief.md#requirements) — R-011 log columns. [brief § constraints](../../02-definition/brief.md#constraints) — C-11 text.
- [design § evaluation](../../03-design/design.md#evaluation) — `logs/comments.csv` content.
- [backlog § delivery order](../backlog.md#delivery-order) — no first live listing before WI-047's restore test; `shop-test.csv` by hand until WI-048.
- [WI-041](WI-041-wclab-export-first-a3.md) — `master` block fields.
- [quality § DoD](../quality.md#definition-of-done) — D19, D20, D21.
- Planner decisions:
  - **`shop-test.csv`:** `candidate_id,run_record,check_date,listing_date,owner_minutes,listing_minutes,units_8w,comparator`; `run_record` = path relative to `<DATA>` (e.g. `designs/D-0001/keep/D-0001-c03.run.json`). A pass adds a row only when none exists for that `candidate_id`; the owner fills the rest.
  - **Re-run:** asks the label question again and updates `label_confirmed` to today; never a second row. The two writes (CSV via temp + rename, then the record via temp + rename) are idempotent: a re-run after a crash completes whichever is missing.
  - **Label answer timing:** at AC-3 the owner answers against an **unpublished** Shopify draft whose description starts with the C-11 text. At publish (after WI-047) the RUNBOOK requires a new run, which re-confirms against the live listing.
  - **Master re-hash:** SHA-256 of the master file bytes vs the `master` block's `sha256` (stdlib; no Pillow needed).
  - **`comments.csv`** header: `date,design_id,channel,text,mentions_ai` (no buyer names).
  - The label answer is read from stdin, so tests feed it.

## Acceptance criteria
### AC-1: Refusals
- Given fixture designs with, in turn: `purpose` ≠ shop; no `keep` (incl. `null`), `review_date` or `resemblance_check`; no `master` block; a master hash mismatch; a model without a register row; a missing LoRA manifest; the answer "no"
- When `listing-check` runs
- Then it fails with a `Recovery:` line and writes nothing
- Verify: `pipeline\tools\wclab.bat test test_checks` (M-09, D20)

### AC-2: Pass records the label and one log row
- Given a complete fixture design and "yes", run twice, and once with a failure injected after the CSV write
- When `listing-check D-0001-c03` runs
- Then `label_confirmed` holds today's date, `shop-test.csv` has exactly one row for it, and the re-run after the injected failure completes the record
- Verify: `pipeline\tools\wclab.bat test test_checks` (NFR-003, D21)

### AC-3: First real design checked
- Given the WI-041 master and an unpublished Shopify draft with the C-11 text as its first line
- When `listing-check` runs on the PC
- Then it passes, and from the SKU (the candidate ID) the master, record, LoRA and manifest are reached in ≤ 1 lookup
- Verify: check output + lookup path + a screenshot of the draft's description start (D19, NFR-013)

### AC-4: Listing steps written
- Given the RUNBOOK
- When the owner reads "Listing"
- Then it gives: SKU = candidate ID; the exact C-11 text as the description's first line; `listing-check` right before publishing; no first live listing before the WI-047 restore test; minutes in `shop-test.csv`; buyer comments in `comments.csv`
- Verify: the anchor test passes; the owner confirms the steps are copy-paste ready

## Files / components
- `pipeline/tools/wclab/checks.py` — `listing-check` (`delivery-check` in WI-054)
- `pipeline/tools/tests/test_checks.py` — AC-1, AC-2
- `pipeline/RUNBOOK.md` — "Listing", "Shop-test log", "Buyer comments"

## Behavior
<!-- optional -->

## Run specification
`wclab listing-check D-nnnn-cnn`. Embedded Python, stdlib only. Input: the WI-041 design. Metric: M-09, 100 % of listed designs pass.

## Out of scope
- Sales counts and the comparator (WI-048). Publisher deliveries (WI-054). Any Shopify automation (Q-001).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9).
2. AC-3 on the PC. 3. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
