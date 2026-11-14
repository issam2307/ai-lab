---
id: WI-004
type: item
status: approved
version: 1.0
depends_on: [plan, WI-003]
last_updated: 2026-11-14
type_profile: automation
traces: [R-002]
kind: new
execution: todo
risk_flags: []
files: [podpipe/stages/names.py, podpipe/runner.py, config/names.csv, tests/test_names.py]
size: S
hours: 1.5
---

# WI-004: Add the names stage

## Goal
Every recurring historical name the owner lists is spelled the same way in the transcript, and near misses not in the list are flagged for the owner.

## Context
- [plan § Pipeline flow](../plan.md#pipeline-flow) — names row: `raw.json` + `config/names.csv` → `named.json`, `name-flags.md`.
- [Shared rules](../plan.md#shared-rules) — Stage contract, Segments, Names list, Flag files, Timestamps.
- Close-miss rule: A-052 ([assumptions](../assumptions.md#assumptions)) — a capitalised word or phrase with similarity at least 0.85 to a listed name or variant, without matching it; the threshold is recorded in `done.json`.
- `config/names.csv` is the owner's list: create it with the header and any entries the owner gives; no invented names.

## Acceptance criteria
### AC-1: Known variants replaced, times kept
- Given `names.csv` with `Robespierre,Robbespierre|Robes Pierre` and segments containing both variants
- When the names stage runs
- Then `named.json` has "Robespierre" in their place, the same segment indices, and word times kept (a two-word variant takes the first word's start and the last word's end)
- Verify: `uv run pytest tests/test_names.py -k variants`

### AC-2: Whole words only
- Given a list entry "Paris" and a segment containing "Parisian"
- When the stage runs
- Then "Parisian" is unchanged; matching ignores case but not word boundaries
- Verify: `uv run pytest tests/test_names.py -k boundaries`

### AC-3: Close misses flagged, not changed
- Given "Robespiere" in a segment and no such variant listed
- When the stage runs
- Then the word is unchanged in `named.json` and `name-flags.md` lists it with its time and the listed name it resembles
- Verify: `uv run pytest tests/test_names.py -k close_miss`

### AC-4: Missing list fails visibly; real sample
- Given `names.csv` missing, then present
- When `podpipe run E042 --only names` runs
- Then the first run fails with "names list not found" and `STATUS.md` shows failed; the second is ok and its `name-flags.md` is in the evidence
- Verify: `uv run pytest tests/test_names.py -k missing` and the real sample run

## Files
- `podpipe/stages/names.py` — the stage.
- `podpipe/runner.py` — register `names` after `transcribe`, `reads`: transcribe.
- `config/names.csv` — header `canonical,variants` and the owner's entries.
- `tests/test_names.py` — the tests above.

## Behaviour
<!-- optional -->

## Run behaviour
Input: current `raw.json` and `names.csv`. No model, no GPU. Re-running after the owner edits `names.csv` (`--from names`) makes a new run folder and marks clean, chapters and notes stale; the cover stays current (current.json rule).

## Out of scope
- Spelling names in show notes or listings (they use the transcript and `names.csv` through the fact check, WI-008).
- Name accuracy scoring (WI-005).

## Verification
1. `uv run pytest tests/test_names.py` — all pass.
2. `uv run podpipe run E042 --only names` on a real episode — report ok, `named.json` and `name-flags.md` present.
3. Re-run the same command — a new run folder; the earlier one unchanged.

## Rollback
<!-- optional -->
