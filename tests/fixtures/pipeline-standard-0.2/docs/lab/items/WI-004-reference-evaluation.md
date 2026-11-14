---
id: WI-004
type: item
status: approved
version: 1.0
depends_on: [plan, WI-003]
last_updated: 2026-11-14
type_profile: automation
traces: [Q-02, R-002, Q-14]
kind: new
execution: todo
risk_flags: []
files: [src/pod/eval.py, src/pod/normalise.py, src/pod/cli.py, tests/test_eval.py, eval/README.md]
size: S
hours: 2
---

# WI-004: Measure transcript quality on the reference set

## Goal
`pod eval reference` reports the clean WER, the raw WER, name accuracy and the cleaning change count on the 3 reference excerpts against their thresholds. This gives the first reading on the stop-if well before 12 December.

## Context
- [plan § Quality measure and reference set](../plan.md#quality-measure-and-reference-set) — what `eval/reference/` holds, the frozen normalisation, the name counting rule, and the refusal when dev and reference audio share a checksum.
- [plan § Decisions](../plan.md#decisions) — D-13: jiwer (Apache-2.0) with the frozen French normalisation.
- [plan § Shared rules](../plan.md#shared-rules) — rows Evaluation sets (file names), Commands, Licence register (jiwer row).
- [brief § Stop if](../brief.md#stop-if) — S-02: the best setup cannot reach 12% WER. [brief § Quality requirements](../brief.md#quality-requirements) — Q-02: ≤ 8%, names ≥ 95%. Q-14: ≤ 2% after proofreading.
- Before this item starts, the owner has written the reference set to the cleaning rules (A-006, A-045, about 3 h, A-054).

## Acceptance criteria
### AC-1: Normalisation is frozen
- Given fixed test sentences with case, punctuation, curly and straight apostrophes, hyphens and digits
- When `normalise()` runs on them
- Then it lowercases, strips punctuation, unifies apostrophes and hyphens, and keeps digits as written, giving exactly the expected strings
- Verify: `uv run pytest -q tests/test_eval.py -k normalise`

### AC-2: Tuning audio never leaks into the reference
- Given an `eval/dev/` file whose sha256 equals a reference excerpt's
- When `pod eval reference` runs
- Then it exits 1 and names both files
- Verify: `uv run pytest -q tests/test_eval.py -k leak`

### AC-3: The report gives every number
- Given 3 excerpts with `<id>.ref.txt`
- When `pod eval reference` runs
- Then it runs ingest and the transcript stage on each excerpt in a temporary folder (not under `episodes/`). It prints, per excerpt and overall: clean WER, raw WER, name accuracy (a glossary name counts as correct when the hypothesis has it at the aligned position) and the cleaning change count
- Verify: `uv run pytest -q tests/test_eval.py -k report` on a fixture with a known WER

### AC-4: Measured against the thresholds
- Given the owner's real reference set
- When `uv run pod eval reference` runs
- Then the output marks WER ≤ 8% and names ≥ 95% as pass or fail, and flags a WER above 12% as the stop-if level
- Verify: `uv run pod eval reference`; its output is saved in the evidence (quality-metric, DONE-6)

### AC-5: Proofread mode
- Given `<id>.proofread.txt` files
- When `pod eval reference --proofread` runs
- Then it scores the proofread text against `<id>.ref.txt` with the same normalisation and marks ≤ 2% as pass or fail
- Verify: `uv run pytest -q tests/test_eval.py -k proofread` (the real measurement happens in WI-010)

## Files
- `src/pod/eval.py` — `eval reference [--proofread]`
- `src/pod/normalise.py` — the frozen normalisation
- `src/pod/cli.py` — the `eval` subcommand
- `tests/test_eval.py` — the tests above, with small text fixtures
- `eval/README.md` — the layout the owner fills, copied from Shared rules (Evaluation sets)

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: by hand, after any change to the glossary, the fillers, the paragraph settings or the model. Input: `eval/reference/`. Output: printed numbers only; nothing is written under `episodes/`. Safe to re-run. Quality measure: Q-02 on the reference set, which is never used for tuning.

## Out of scope
- Tuning the glossary or the cleaning to the reference set (use `eval/dev/` only).
- `pod eval chapters` (WI-005).
- Writing the reference texts (owner's work, A-054).

## Verification
1. `uv run pytest -q` — all tests pass.
2. `uv run pod eval reference` — prints the numbers with pass or fail.
3. `uv run python scripts/check_licences.py` — exits 0 with the jiwer row.

## Rollback
<!-- optional -->
