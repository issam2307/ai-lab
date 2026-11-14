---
id: WI-050
type: work-item
status: draft
version: 0.2
depends_on: [WI-037, WI-038, WI-062, WI-039, WI-049, design, ADR-0007]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-06
traces: [R-012]
kind: modify
execution: todo
risk_flags: [external-party]
files: [pipeline/tools/wclab/queue.py, pipeline/tools/tests/test_queue.py, pipeline/RUNBOOK.md]
size: S
---

# WI-050: Bootstrap character CH-01 candidates and the owner's pick list

## Goal
`wclab queue --purpose character-bootstrap --character CH-01` generates W1 candidates with the fixed description block. The owner has curated them into a pick list of 10–20 consistent kept candidates.

## Context
- [quality § DoR](../quality.md#definition-of-ready) — R2: KC-03 and KC-01 passed, `publishers/stage2-open.txt` complete.
- [design § W3 character-set](../../03-design/design.md#w3-character-set) — step 1 "Bootstrap": W1 unchanged + the description block; normal records; `curate`; 10–20 consistent kept candidates without visible artifacts. Every Stage 2 hour counts against the 12 h.
- [design § identifiers](../../03-design/design.md#identifiers) — bootstrap candidates are `D-nnnn-cnn` with `purpose: character-bootstrap`, `character: CH-01`.
- [ADR-0007 § Consequences](../../decisions/ADR-0007-stage2-character-input.md#consequences) — bootstrapping trains nothing; never publisher art unless KC-01 / Q-016 confirm model use in writing.
- [WI-037](WI-037-wclab-queue-finalize.md) — current `queue`: usage, trigger prefix, Stage 2 gate, `queue.json`.
- [WI-038](WI-038-wclab-record-curate.md) — `record` copies `purpose` and `character` from `queue.json`. [WI-062](WI-062-wclab-curate.md) — the Stage 2 resemblance question ("…other than the CH-nn description?").
- Planner decisions:
  - **Flags:** `--character CH-nn` is required with `--purpose character-bootstrap | publisher-set` and refused with `--purpose shop`; `characters/CH-nn/description.txt` must exist.
  - **Block:** file content with leading/trailing whitespace removed and each run of whitespace (newlines included) turned into one space. Positive = `<trigger>, <row prompt>, <block>`.
  - **Precondition (owner):** `description.txt` and `pipeline/prompts/CH-01-bootstrap.csv` (suggested ≤ 6 rows × 8 candidates to stay inside the 12 h), written by the owner.
  - **Pick list:** `<DATA>/characters/CH-01/picks.csv` (`candidate_id`).
  - Hours logged as `stage2` in `time.csv`.

## Acceptance criteria
### AC-1: Gate and flags hold
- Given `stage2-open.txt` missing or incomplete; then complete, with `--purpose character-bootstrap` without `--character`, and `--purpose shop --character CH-01`
- When `queue` runs
- Then every case is refused with a `Recovery:` line (DoR R2)
- Verify: `pipeline\tools\wclab.bat test test_queue`; the real `stage2-open.txt` content in the evidence

### AC-2: Description block and character recorded
- Given a complete `stage2-open.txt` and a fixture `description.txt` with extra spaces and newlines
- When the bootstrap queue runs against the fake server
- Then each posted positive equals `<trigger>, <prompt>, <normalised block>` and `queue.json` carries `purpose: character-bootstrap`, `character: CH-01`; a missing `description.txt` is refused
- Verify: `pipeline\tools\wclab.bat test test_queue`

### AC-3: Shop queueing unchanged
- Given the WI-037 tests
- When the full suite runs
- Then they pass unchanged, and a new test asserts a shop positive is exactly `<trigger>, <prompt>` (no block, no separator)
- Verify: `pipeline\tools\wclab.bat test test_queue` (regression)

### AC-4: Pick list
- Given bootstrap candidates generated and recorded on the PC
- When the owner curates them with `wclab curate` and fills `picks.csv`
- Then `picks.csv` lists 10–20 IDs, each with a `keep` record holding `review_date`, `resemblance_check`, `purpose: character-bootstrap`, `character: CH-01`
- Verify: `wclab record --check` on each pick; links to the picks (D7, D20)

## Files / components
- `pipeline/tools/wclab/queue.py` — `--character CH-nn`
- `pipeline/tools/tests/test_queue.py` — AC-1…AC-3
- `pipeline/RUNBOOK.md` — "Stage 2 — bootstrap"

## Behavior
- Current: `queue` refuses Stage 2 purposes without a complete `stage2-open.txt` and has no `--character`.
- Expected: with the file complete, `--character CH-nn` appends the normalised block and records the character; the flag rules above hold.
- Unchanged: the gate; shop posts are exactly as before (AC-3).

## Run specification
`wclab queue pipeline\prompts\CH-01-bootstrap.csv --purpose character-bootstrap --character CH-01`, W1 `wf_version` in use, `style_lora` from `local.toml`. Seeds recorded. Metric: 10–20 consistent kept picks.

## Out of scope
- The character manifest and training (WI-051, WI-052). Any publisher art as input.

## Verification
1. Check DoR R2 and R6. Owner approval of this item is recorded at readiness (`external-party`).
2. `pipeline\tools\wclab.bat test` — all pass. Then AC-4 on the PC.
3. D17 grep and `git diff --stat` are clean.

## Rollback
`git revert` the `queue.py` change (minutes). Delete the bootstrap design folders and `picks.csv`. Nothing is delivered or trained, so nothing reaches the publisher.
