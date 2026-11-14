---
id: WI-009
type: item
status: approved
version: 1.0
depends_on: [plan, WI-008]
last_updated: 2026-11-14
type_profile: automation
traces: [R-006, Q-03, Q-11, Q-07]
kind: new
execution: todo
risk_flags: []
files: [podpipe/review.py, podpipe/runner.py, podpipe/cli.py, tests/test_review.py]
size: M
hours: 3
---

# WI-009: Add the review folder and owner approval

## Goal
A finished run leaves the episode's drafts in `review/` for the owner to edit, owner edits are never overwritten, and only `podpipe approve` turns them into a checksummed `approved/` snapshot.

## Context
- [plan § Safe re-runs and retries](../plan.md#safe-re-runs-and-retries) — `review/` is replaced only if its hash still matches the generated version; otherwise the new draft stays in `runs/` and the report says so.
- [plan § Points approved by a person](../plan.md#points-approved-by-a-person) — `podpipe approve E042 --cover N`, earlier snapshot kept as `approved-<date>/`, the book reads only `approved/`.
- [plan § Quality measure and reference set](../plan.md#quality-measure-and-reference-set) — `data/review-log.csv` and what it feeds.
- [Shared rules](../plan.md#shared-rules) — Review set, Review log, current.json (only the readers of a re-run stage turn stale), Stage contract (`reads` lists), Run report.
- [plan § How it is checked](../plan.md#how-it-is-checked) — "targeted staleness (O-020)" row.
- Who fills the review log: A-055 ([assumptions](../assumptions.md#assumptions)).
- The cover stage comes next (WI-010): tests here use stub `cover-1..4.png` files in the cover stage folder.

## Acceptance criteria
### AC-1: Review set published only from current stages
- Given a run where every registered stage is current
- When the run ends
- Then `review/` holds the Review set files present for those stages plus `.generated.json`, and `STATUS.md` says "ready for review"; if any stage failed or is stale, nothing is copied and the status says why
- Verify: `uv run pytest tests/test_review.py -k publish`

### AC-2: Re-running notes keeps the cover and owner edits
- Given a ready episode with a current stub cover stage (`reads`: intake) and the owner's edit to `review/shownotes.md`
- When `podpipe run E042 --only notes` runs again, then `podpipe approve E042 --cover 1`
- Then only notes has a new run id; the cover keeps its run id, `cover.json` seeds and `done.json` checksums, and no stage is stale; `review/` is published again but `review/shownotes.md` is unchanged, the new draft stays in its run folder and `report.md` names the kept file; the approval succeeds (O-020)
- Verify: `uv run pytest tests/test_review.py -k "owner_edit or targeted_stale"` (diffs `current.json` and the cover's `done.json` before and after)

### AC-3: Approval snapshot
- Given a ready episode with covers
- When `podpipe approve E042 --cover 2` runs, and later again
- Then `approved/` holds the review files, `cover.png` (= candidate 2) and `manifest.json` (sha256 and source run id per file); the second approval first keeps the earlier one as `approved-<date>/`; `STATUS.md` says "approved"
- Verify: `uv run pytest tests/test_review.py -k approve`

### AC-4: Approval refusals
- Given a failed or stale stage, or `--cover 5`, or no cover outputs
- When `podpipe approve` runs
- Then it exits non-zero with the reason and writes nothing
- Verify: `uv run pytest tests/test_review.py -k refuse`

### AC-5: Review log row
- Given an approval
- When it completes
- Then `<data>/review-log.csv` gains one row with episode, date, cover attempts, cover kept and chapter titles changed (generated vs approved `chapters.md`), minutes columns empty for the owner
- Verify: `uv run pytest tests/test_review.py -k review_log`

## Files
- `podpipe/review.py` — publish to `review/`, edit check, approve, snapshot, log row.
- `podpipe/runner.py` — publish step at the end of a run.
- `podpipe/cli.py` — `approve` command.
- `tests/test_review.py` — the tests above on a temporary data root.

## Behaviour
<!-- optional -->

## Run behaviour
`approve` is the only command that writes `approved/`; it copies, never moves or deletes. Re-running approve keeps every earlier snapshot. Sample run: a real episode run through notes, then `review/` inspected.

## Out of scope
- Generating covers (WI-010); building books from `approved/` (WI-011); any upload or sending (R-006).

## Verification
1. `uv run pytest tests/test_review.py` — all pass.
2. Real sample: `uv run podpipe run E042 --from clean` — `review/` filled, `STATUS.md` "ready for review".
3. Edit `review/shownotes.md`, re-run `--only notes` — the edit survives, the report says so, `STATUS.md` is "ready for review" again and no entry in `current.json` is stale.

## Rollback
<!-- optional -->
