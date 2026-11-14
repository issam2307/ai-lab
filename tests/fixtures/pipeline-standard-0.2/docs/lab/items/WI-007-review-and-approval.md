---
id: WI-007
type: item
status: approved
version: 1.0
depends_on: [plan, WI-006]
last_updated: 2026-11-14
type_profile: automation
traces: [R-006, Q-05, Q-12]
kind: new
execution: todo
risk_flags: [irreversible]
files: [src/pod/approve.py, src/pod/audit.py, src/pod/review.py, src/pod/cli.py, tests/test_approve.py]
size: M
hours: 3
---

# WI-007: Review and approve outputs, and audit the episode folders

## Goal
The owner reads one `review.md` per run and approves any output alone with `pod approve`. No run ever writes `approved/`. Once everything is approved, the intermediate files are removed, and `pod audit` shows that every approved file traces back to its source and run.

## Context
- [plan § Review and approval](../plan.md#review-and-approval) — what `review.md` lists (output paths, every check result, stage times, the exact approve and regen commands, the owner-minutes field), how `approve` moves the earlier version to `history/`, and that approving the transcript records the checksums of `paragraphs.json` and the (possibly hand-edited) `transcript.md`.
- [plan § Episode folder and retention](../plan.md#episode-folder-and-retention) — the `approved/` layout, `approved.json` (run id, checksums, date), and what is deleted once every output is approved (A-017).
- [plan § Safe re-runs, failures and off switch](../plan.md#safe-re-runs-failures-and-off-switch) — `incomplete` runs can never be approved. `approve` refuses chapters, notes or cover from a run whose `paragraphs.json` checksum (in `run.json` inputs) differs from the approved `paragraphs.json`; it never compares `transcript.md` (O-017).
- [plan § Shared rules](../plan.md#shared-rules) — rows Output names (the four outputs, `approved/cover.jpg`), Run report, Run record, Atomic writes, Episode id and folders.
- [plan § How it is checked](../plan.md#how-it-is-checked) — rows Q-05, "Q-05, R-006 approval after a transcript edit (O-017)" and Q-12 (`pod audit`).
- The cover stage comes in WI-008. Test `--cover N` here with fixture candidate files.

## Acceptance criteria
### AC-1: The report is complete
- Given a finished run with transcript, chapters and notes
- When `review.md` is written
- Then it lists every output path, the cleaning counts, glossary hits, chapters, dropped entities, flagged summary words and stage seconds. It ends with the exact `pod approve` and `pod regen` lines and an empty "Owner minutes" field
- Verify: `uv run pytest -q tests/test_approve.py -k review`; the sample run's `review.md` in the evidence

### AC-2: Approve one output or all of them
- Given a `done` run
- When `pod approve EPISODE --only transcript` and then `pod approve EPISODE --cover 2` run
- Then the files are copied into `approved/`, `approved.json` records the run id, checksums and date, and any earlier approved version moves to `history/<date>/`
- Verify: `uv run pytest -q tests/test_approve.py -k approve`

### AC-3: Approval compares `paragraphs.json`, never `transcript.md` (O-017)
- Given a `done` run whose `transcript.md` a test edited, a second run whose `paragraphs.json` differs, and an `incomplete` and a `failed` run
- When `pod approve EPISODE --only transcript`, then `--only chapters` and `--only notes` run on the edited run, and `pod approve` runs on each of the others
- Then the same-run approvals succeed and `approved/transcript.md` is the edited file, its new checksum in `approved.json`. Chapters from the second run (reason names `paragraphs.json`) and anything from the incomplete or failed run exit 1 with a plain reason, leaving `approved/` unchanged
- Verify: `uv run pytest -q tests/test_approve.py -k "same_run or refuse"`

### AC-4: Re-runs never touch approved files, and cleanup keeps what matters
- Given an episode with approved outputs
- When `pod run` runs again, and later the last output is approved
- Then every `approved/` checksum is unchanged after the re-run. After full approval, `work/` and the unchosen `cover-*.jpg` are deleted from all runs and the deleted paths are printed. `source/`, every `run.json` and `review.md`, the transcripts and `approved/` stay
- Verify: `uv run pytest -q tests/test_approve.py -k retention`

### AC-5: The audit finds mismatches
- Given an episode folder where one approved file was changed by hand
- When `pod audit` runs
- Then it exits 1, naming the file whose checksum does not match `approved.json`. It also reports any `approved.json` whose source sha256 or run id has no match, and any `work/` left after full approval. A clean folder exits 0
- Verify: `uv run pytest -q tests/test_approve.py -k audit`; `uv run pod audit` on the data root exits 0

## Files
- `src/pod/approve.py` — `approve` with `--only`, `--cover`, history and cleanup
- `src/pod/audit.py` — `audit`
- `src/pod/review.py` — the complete report and the commands section
- `src/pod/cli.py` — the two subcommands
- `tests/test_approve.py` — the tests above

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: the owner runs `pod approve` after reading `review.md`, and `pod audit` at any time. Approval is the only writer of `approved/`. Running approve twice on the same run changes nothing. Nothing leaves the folder: uploads stay manual.

## Out of scope
- `pod regen` (WI-009). Name fixes are a glossary change plus `regen --only transcript`, never a check on `transcript.md`.
- Any upload or publishing (brief Not now).
- Backups of the data root (logged objection O-007).

## Verification
1. `uv run pytest -q` — all tests pass.
2. On a dev episode: `uv run pod approve <EPISODE> --only transcript`, then `uv run pod run` again — `approved/` unchanged.
3. `uv run pod audit` — exits 0.

## Rollback
<!-- optional -->
Only intermediate files are deleted, and only after full approval: `work/` (made again by re-running the episode) and the cover candidates the owner did not choose (new ones come from `pod regen --only cover`). The tests in AC-4 prove the source, run records, transcripts and approved files are never deleted. To undo the code, revert this item's commit; this takes minutes. The owner can copy an episode folder before the first real approval.
