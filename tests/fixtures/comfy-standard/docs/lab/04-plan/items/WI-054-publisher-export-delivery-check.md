---
id: WI-054
type: work-item
status: draft
version: 0.1
depends_on: [WI-041, WI-045, WI-049, WI-053, design, ADR-0004, ADR-0007]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-06
traces: [R-005, R-013, NFR-004, NFR-012]
kind: modify
execution: todo
risk_flags: [external-party, intent-gap]
files: [pipeline/tools/wclab/export.py, pipeline/tools/wclab/checks.py, pipeline/tools/tests/test_publisher.py, pipeline/RUNBOOK.md]
size: M
---

# WI-054: Add publisher export and the delivery check

## Goal
`wclab export --size WxH [--retouched <file>]` writes publisher masters. `wclab delivery-check` refuses any set without the KC-01 confirmation, and for Publisher A without the AI-use disclosure and the prior written approval on file. The first CH-01 set passes both.

## Context
- [quality § DoR](../quality.md#definition-of-ready) — R2 (Stage 2 open), R5 (Q-040 pixel size answered in writing).
- [design § W3 character-set](../../03-design/design.md#w3-character-set) — last paragraph: 300 dpi TIFF/PNG sRGB; `--size` has no default for publisher masters; `--retouched` keeps both hashes; the retouched master is the archived deliverable.
- [design § master export](../../03-design/design.md#master-export) — the five steps stay; step 3 checks the `--size` pixel size.
- [nfr § requirements](../../02-definition/nfr.md#requirements) — NFR-004: 0 deliveries without KC-01 on file; Publisher A: disclosure + prior written approval.
- [design § evaluation](../../03-design/design.md#evaluation) — M-06 `logs/retouch.csv`; M-07 `publishers/<publisher>/<set>/` + `logs/publisher.csv`.
- [ADR-0004 § Decision](../../decisions/ADR-0004-a3-upscale-export.md#decision) — export changes no pixels. W2b scales to 3508 × 4961 only: [NEEDS CLARIFICATION: how does a publisher master get the Q-040 pixel size — a W2b variant per publisher size, or resizing inside `export` (which the design rules out)?]
- [WI-041](WI-041-wclab-export-first-a3.md), [WI-045](WI-045-listing-check.md) — current `export` and `listing-check`.
- Planner decisions:
  - `wclab delivery-check <publisher> <set>` reads `publishers/<publisher>/<set>/set.csv` (`candidate_id`).
  - It expects `publishers/<publisher>/kc01-confirmation.*` (named in `stage2-open.txt`); for Publisher A also `<set>/disclosure.*` and `<set>/approval.*`.
  - On a pass it writes the disclosure reference into each record's `disclosure`.

## Acceptance criteria
### AC-1: Publisher export
- Given a fixture `purpose: publisher-set` record
- When `export` runs without `--size`, then with `--size WxH`, then with `--retouched <file>`
- Then the first is refused; the second writes a 300 DPI sRGB PNG/TIFF of exactly W × H; the third records both the pre-retouch and the retouched hash
- Verify: `pipeline\tools\wclab.bat test test_publisher` (NFR-012, D14)

### AC-2: Delivery-check refusals
- Given fixture sets missing in turn: the KC-01 confirmation, Publisher A's disclosure, Publisher A's approval, a keep mark or review date, a master block
- When `delivery-check` runs
- Then each is refused with a `Recovery:` line; Publisher B needs only KC-01 + trace
- Verify: `pipeline\tools\wclab.bat test test_publisher` (NFR-004, D20, D21)

### AC-3: Shop behaviour unchanged
- Given the WI-041 and WI-045 tests
- When the full suite runs
- Then they pass unchanged: shop export output is identical and `listing-check` still refuses `purpose` ≠ shop
- Verify: `pipeline\tools\wclab.bat test` (regression)

### AC-4: First set checked
- Given the 12 kept CH-01 images, retouched by the owner and timed in `retouch.csv`
- When each is exported at the Q-040 size and `delivery-check` runs on the set
- Then it passes, each record names its disclosure, and `publisher.csv` gets the set row on sending (the owner sends by hand)
- Verify: check output + `retouch.csv` minutes (M-06) in the evidence (D19, D21)

## Files / components
- `pipeline/tools/wclab/export.py` — `--size`, `--retouched`
- `pipeline/tools/wclab/checks.py` — `delivery-check`
- `pipeline/tools/tests/test_publisher.py` — AC-1, AC-2
- `pipeline/RUNBOOK.md` — "Publisher export", "Delivery"

## Behavior
<!-- optional -->
- Current: `export` writes shop A3 masters only; `checks.py` has `listing-check` only.
- Expected: publisher sizes and retouched files are exported; `delivery-check` gates every publisher delivery.
- Unchanged: shop export pixels and metadata; every `listing-check` rule (AC-3).

## Run specification
Entry points `wclab export D-nnnn-cnn --size WxH [--retouched <file>]`, `wclab delivery-check <publisher> <set>`. Pinned: Pillow in the env lock. Inputs: the WI-053 set, the Q-040 sizes, the archived confirmations. Metric: NFR-004, 0 deliveries without the documents; M-06 ≤ 30 min per image.

## Out of scope
- Sending the set and the publisher's answer (M-07, the owner's job). Q-017 acceptance criteria.

## Verification
1. Check DoR R2 and R5.
2. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9). Then AC-4.
3. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
`git revert` the change (minutes); shop behaviour is untouched (AC-3). Before sending, a refused or wrong set is simply not sent. After sending, a correction goes through the publisher and the archived masters + records.
