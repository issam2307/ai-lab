---
id: WI-012
type: work-item
status: approved
version: 1.0
depends_on: [WI-011, WI-014, brief, design, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-009]
kind: modify
execution: todo
risk_flags: []
files: [drafter/cli.py, tests/test_show.py]
size: S
---

# WI-012: Re-open the newest saved draft with `drafter show`

## Goal
`drafter show <folder>` prints the newest live draft's three blocks and flags without a new run (R-009, could).

## Context
- [design § CLI](../../03-design/design.md#cli): `drafter show <folder>` (R-009, could).
- [design § Components](../../03-design/design.md#components): the C-08 cut. If the build reaches 24 h, `show` drops first. The draft file stays, because `copy` reads it.
- [WI-011](WI-011-copy-block-to-clipboard.md#rules-planner-decisions): `newest_draft(folder)` with its ordering (timestamp, then clash number) and its exclusion of `-dryrun` drafts. The exclusion follows the Supersedes line in [backlog § Planning decisions](../backlog.md#planning-decisions). It also raises "no draft found in <folder>".
- [WI-014 § Draft file format](WI-014-write-draft-file.md#draft-file-format): `parse_draft(path)` and `render(draft, flags)`. Each BLOCKING flag goes directly above its field, and then all flags are listed.

Planner decisions:
- **Reuse only**: `show` runs `header, draft, flags = parse_draft(newest_draft(folder))` and prints `render(draft, flags)` to stdout. **No change to `drafter/writer.py` or `drafter/clipboard.py` is allowed** in this item. If reuse needs one, stop and report it for re-planning.
- **Config**: `show` loads **no config** and needs no key. It prints no month-total line.

## Acceptance criteria
### AC-1: the newest live draft is printed without a run
- Given:
  - a folder with `draft-20261017-140000.txt`, then `draft-20261017-140000-2.txt` holding a BLOCKING flag on `title`;
  - a newer `-dryrun` draft;
  - no API key and no config file.
- When `drafter show <folder>` runs
- Then:
  - stdout equals `render(...)` of the `-2` file, with the flag line directly above `===== TITLE =====`;
  - no API call is made, no file is written, and no `runs.csv` is read or written.
- Verify: `python3 -m pytest tests/test_show.py -q -k newest` passes

### AC-2: no live draft stops cleanly
- Given a folder with no `draft-*.txt`, and a folder holding only `-dryrun` drafts
- When `drafter show <folder>` runs
- Then each exits 1 with "no draft found in <folder>"
- Verify: `python3 -m pytest tests/test_show.py -q -k nodraft` passes

## Files / components
- `drafter/cli.py`: adds the `show` command.
- `tests/test_show.py`: the tests of AC-1 and AC-2.

## Behavior
- Current: the CLI has `draft` and `copy`.
- Expected: it also has `show <folder>`.
- Unchanged: the behavior of `draft` and `copy` (their tests still pass), and `drafter/writer.py` and `drafter/clipboard.py`, which are not edited.

## Run behavior
- Trigger: the owner types `drafter show <folder>`.
- Idempotency: read only.
- Failure: no live draft → exit 1.
- Rate limits: none.
- Dry run: not applicable, because the command has no side effect.

## Out of scope
- Listing or choosing older drafts or dry-run drafts.
- Showing the month cost total.

## Verification
1. `python3 -m pytest -q`: the whole suite passes.
2. `git diff --stat -- drafter/writer.py drafter/clipboard.py`: empty.
