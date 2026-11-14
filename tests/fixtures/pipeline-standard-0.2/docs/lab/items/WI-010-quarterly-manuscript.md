---
id: WI-010
type: item
status: approved
version: 1.0
depends_on: [plan, WI-009]
last_updated: 2026-11-14
type_profile: automation
traces: [R-007, R-010, Q-14]
kind: new
execution: todo
risk_flags: []
files: [src/pod/book/collect.py, src/pod/book/manuscript.py, src/pod/cli.py, templates/checklist.md, tests/test_book.py]
size: M
hours: 3
---

# WI-010: Build the quarterly manuscript for Reedsy Studio

## Goal
`pod book <quarter>` gathers the quarter's approved episodes into one DOCX manuscript that Reedsy Studio can import: one chapter per episode, with its intro, cover, transcript and sources. It also writes the quarter's channel checklist.

## Context
- [plan § Quarterly manuscript and extra content](../plan.md#quarterly-manuscript-and-extra-content) — which episodes are taken (dated in the quarter, transcript and cover approved; any missing are listed and the command stops), the DOCX structure (Heading 1, intro, grayscale cover at 1800 px, transcript, sources), and the < 50 MB Reedsy import limit.
- [plan § Decisions](../plan.md#decisions) — D-11: Reedsy Studio fed a Pandoc DOCX (Pandoc GPL-2.0+, used as a tool). Reedsy wants all images the same size (A-037).
- [plan § Shared rules](../plan.md#shared-rules) — rows Book quarter folder, Channel checklist, Output names (`approved/cover.jpg`, `approved/transcript.md`), Atomic writes, Run report (book error line), Licence register (Pandoc row).
- [assumptions](../assumptions.md#assumptions) — A-057 (test quarter `2026Q4`), A-058 (book items start only after the 31 January 2027 pre-order check passes), A-062 (a missing intro or `sources.md` is warned about and its section left out).
- The owner writes `sources.md` in each episode folder; it is never generated (R-010).

## Acceptance criteria
### AC-1: Only complete episodes are taken
- Given a quarter where one episode has no approved cover
- When `pod book 2026Q4` runs
- Then it exits 1, lists that episode and what is missing, and writes nothing
- Verify: `uv run pytest -q tests/test_book.py -k missing`

### AC-2: One chapter per episode, in date order
- Given 3 approved episodes in `2026Q4`
- When `pod book 2026Q4` runs
- Then `book/2026Q4/manuscript.docx` has one Heading 1 per episode in date order. Each is followed by the intro (if present), the cover in grayscale at 1800 px, the approved transcript, and the sources (if present). Missing intros or sources are listed as warnings
- Verify: `pandoc <data_root>/book/2026Q4/manuscript.docx -t markdown` shows 3 level-1 headings in order; `uv run pytest -q tests/test_book.py -k structure`

### AC-3: Fits Reedsy's import rules
- Given the built manuscript
- When its size and images are checked
- Then the file is under 50 MB and every image is 1800 px wide, all the same size. The size is printed
- Verify: `uv run pytest -q tests/test_book.py -k size`; the printed size in the evidence

### AC-4: The checklist is written once
- Given no `book/2026Q4/checklist.md`
- When `pod book 2026Q4` runs twice, the owner ticking one line in between
- Then the first run renders it from `templates/checklist.md` with the 8 lines, and the second run leaves the ticked file unchanged
- Verify: `uv run pytest -q tests/test_book.py -k checklist`

### AC-5: Book text quality after proofreading
- Given the owner has proofread the 3 reference excerpts as for the book (`<id>.proofread.txt`)
- When `uv run pod eval reference --proofread` runs
- Then the word error rate left is ≤ 2%
- Verify: its output in the evidence (quality-metric, DONE-6)

## Files
- `src/pod/book/collect.py` — the quarter from episode dates, approved files, missing list
- `src/pod/book/manuscript.py` — grayscale 1800 px covers, Pandoc DOCX, size check
- `src/pod/cli.py` — the `book` subcommand
- `templates/checklist.md` — the 8 checklist lines (Shared rules: Channel checklist)
- `tests/test_book.py` — the tests above

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: the owner runs `pod book <quarter>`. Input: the approved files and `sources.md` of the quarter's episodes. Output: `manuscript.docx` (rewritten atomically on each run) and `checklist.md` (written once). On failure it prints `FAILED: <quarter> · manuscript · <cause>`, exits 1 and leaves no partial file.

## Out of scope
- Drafting intros and listing text (WI-011).
- Importing into Reedsy and exporting (WI-012).
- Writing `sources.md` (the owner's work).

## Verification
1. `uv run pytest -q` — all tests pass.
2. `uv run pod book 2026Q4` — exits 0; `pandoc … -t markdown` structure as in AC-2.
3. `uv run pod eval reference --proofread` — ≤ 2%.
4. `uv run python scripts/check_licences.py` — exits 0.

## Rollback
<!-- optional -->
