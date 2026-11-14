---
id: WI-009
type: item
status: approved
version: 1.0
depends_on: [plan, WI-007, WI-008]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, R-006, Q-01, Q-06, Q-07]
kind: new
execution: todo
risk_flags: []
files: [src/pod/regen.py, src/pod/cli.py, tests/test_regen.py]
size: M
hours: 2.5
---

# WI-009: Regenerate one output alone and prove the pipeline end to end

## Goal
`pod regen EPISODE --only X` rebuilds one output and what depends on it, and leaves the others untouched. Three real episodes show the full pipeline meets its run time, repeatability and failure reporting.

## Context
- [plan § Pipeline flow](../plan.md#pipeline-flow) — how `regen --only X` reruns X and every later stage that depends on X, copying unchanged earlier outputs by checksum from `approved/` or the latest finished run.
- [plan § Shared rules](../plan.md#shared-rules) — rows Output names (dependency order transcript → chapters → notes → cover), Run record, Run report, GPU child process (`POD_TEST_FILL_VRAM`), Commands.
- [plan § How it is checked](../plan.md#how-it-is-checked) — rows Q-01, Q-06, Q-07, "R-001, R-006 end to end" and G-01.
- [assumptions](../assumptions.md#assumptions) — A-056: in the Q-06 comparison, cover seeds and cover checksums may differ, because they come from the run number. Everything else must be equal.

## Acceptance criteria
### AC-1: Regenerate one output
- Given an episode with transcript, chapters and notes approved
- When `pod regen EPISODE --only cover` runs, and separately `--only chapters`
- Then a new run is made. For `cover`, the transcript, chapters and notes are copied by checksum, only the cover stage runs, and it draws the next seeds. For `chapters`, the transcript is copied and chapters, notes and cover run again. `approved/` is unchanged
- Verify: `uv run pytest -q tests/test_regen.py -k only`

### AC-2: End to end on a real episode
- Given one real episode
- When `pod run` runs, then `pod regen --only` for each of the four outputs in turn
- Then every run is `done`, each `review.md` is complete, and the outputs not asked for keep their checksums
- Verify: the run log and the four `review.md` files in the evidence (integration-test)

### AC-3: Run time and the owner's minutes
- Given 3 real episodes of about 60 minutes
- When each goes through `pod run`, review and approval
- Then the sum of `stages.*.seconds` is ≤ 2700 s for each, and the owner writes their hands-on minutes in each `review.md` against the ≤ 30-minute target
- Verify: the stage seconds from the three `run.json` files and the three minutes fields in the evidence (run-log, DONE-12)

### AC-4: Two runs are the same
- Given two runs of the same episode
- When their `run.json` files are compared
- Then they differ only in run id, times, seconds and the cover seeds and cover checksums (A-056)
- Verify: `git diff --no-index <episode>/runs/r001/run.json <episode>/runs/r002/run.json` shows only those fields

### AC-5: Every failure path is named
- Given corrupt audio, Ollama stopped, and `POD_TEST_FILL_VRAM=1` (which hits the transcript stage first)
- When `pod run` runs in each case
- Then each exits 1, `review.md` opens with the episode, the stage and the cause, and nothing is marked `done`. The licence check passes
- Verify: the three runs' first lines in the evidence; `uv run python scripts/check_licences.py` exits 0 (DONE-5, DONE-7)

## Files
- `src/pod/regen.py` — `regen --only`, copying by checksum and running the dependent stages
- `src/pod/cli.py` — the `regen` subcommand
- `tests/test_regen.py` — the tests above

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: the owner runs `pod regen` after reading `review.md`. Input: the episode and one output name. Output: a new run folder. Safe re-run key: a new run number; the source of each copied file is recorded by checksum. Off switch: Ctrl-C leaves the run `incomplete`.

## Out of scope
- Book commands (WI-010 onward).
- Speeding up stages beyond Q-01. If a run is over 2700 s, report the slowest stage and do not tune it in this item.

## Verification
1. `uv run pytest -q` — all tests pass.
2. AC-2 on one real episode.
3. AC-3 on three real episodes; read the seconds from each `run.json`.
4. `git diff --no-index` on two `run.json` files (AC-4).
5. The three failure runs (AC-5).

## Rollback
<!-- optional -->
