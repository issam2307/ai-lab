---
id: WI-062
type: work-item
status: draft
version: 0.1
depends_on: [WI-038, design, ADR-0005]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-03
traces: [R-003, NFR-019, NFR-013]
kind: new
execution: todo
risk_flags: []
files: [pipeline/tools/wclab/curate.py, pipeline/tools/tests/test_curate.py, pipeline/RUNBOOK.md]
size: S
---

# WI-062: Build wclab curate

## Goal
`wclab curate D-nnnn` turns the owner's folder moves into keep/reject marks with a review date and a resemblance check, and can be re-run safely.

## Context
- [design § components](../../03-design/design.md#components) — `curate` writes keep/reject marks, review date and resemblance check from the owner's folder moves.
- [design § run record](../../03-design/design.md#run-record) — `keep` (keep/reject/null), `review_date`, `resemblance_check`; temp + rename.
- [design § storage layout](../../03-design/design.md#storage-layout) — `candidates/` (rejects: PNG 90 days, records forever) and `keep/`.
- [nfr § requirements](../../02-definition/nfr.md#requirements) — NFR-019: owner review incl. resemblance to known characters or brands.
- [WI-038](WI-038-wclab-record-curate.md) — record names and locations.
- Planner decisions:
  - **Owner step:** in Explorer, move each kept `D-nnnn-cnn.png` from `candidates/` to `keep/`, then run `curate D-nnnn`.
  - **Marks:** for each moved PNG, the record follows it to `keep/`; curate asks once "resembles a known character or brand? (no/yes)" — for `purpose: character-bootstrap | publisher-set` the question reads "…other than the CH-nn description?". "no" → `keep: keep`, `resemblance_check: no`; "yes" → `keep: reject`, `resemblance_check: yes`, PNG and record moved back to `candidates/`. Every other candidate with `keep: null` → `keep: reject`. All get `review_date` = today.
  - **Re-run:** records already marked are never changed; only `keep: null` records and newly moved PNGs are processed. A moved PNG whose record is already `reject` is refused with `Recovery:` (marks are final).
  - Designs never curated (e.g. held-out generations, WI-043) keep `keep: null`; `listing-check` refuses them.
  - Answers come from stdin, so tests feed them.

## Acceptance criteria
### AC-1: Marks from folder moves
- Given 8 fixture candidates, 2 moved to `keep/`, answers "no" then "yes"
- When `curate D-0001` runs
- Then 1 record is `keep` in `keep/` with `review_date` and `resemblance_check: no`; 7 are `reject` in `candidates/` with `review_date` (one with `resemblance_check: yes`, moved back)
- Verify: `pipeline\tools\wclab.bat test test_curate` (D20, NFR-019)

### AC-2: Safe re-run
- Given the AC-1 result, then one more PNG of a rejected candidate moved to `keep/`
- When `curate D-0001` runs twice
- Then the first re-run changes nothing; the second refuses the moved reject with a `Recovery:` line
- Verify: `pipeline\tools\wclab.bat test test_curate`

### AC-3: Stage 2 question
- Given a `purpose: character-bootstrap` fixture
- When it is curated
- Then the question names the CH-nn description, and the marks follow the AC-1 rules
- Verify: `pipeline\tools\wclab.bat test test_curate`

### AC-4: Interrupted write
- Given a failure injected between temp write and rename
- When `curate` runs, then runs again
- Then no record is half-written, and the re-run completes the marks
- Verify: `pipeline\tools\wclab.bat test test_curate` (D13)

## Files / components
- `pipeline/tools/wclab/curate.py` — `curate`
- `pipeline/tools/tests/test_curate.py` — AC-1…AC-4
- `pipeline/RUNBOOK.md` — "Curate" (owner steps, recovery anchors)

## Behavior
<!-- optional -->

## Run specification
Entry point `wclab curate D-nnnn`. Embedded Python, stdlib only, no GPU. Pass = all tests pass. First real curation in WI-039.

## Out of scope
- Records themselves (WI-038). Pick lists for Stage 2 (WI-050).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9). 2. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
