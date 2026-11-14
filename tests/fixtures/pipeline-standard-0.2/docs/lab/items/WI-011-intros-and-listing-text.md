---
id: WI-011
type: item
status: approved
version: 1.0
depends_on: [plan, WI-010]
last_updated: 2026-11-14
type_profile: automation
traces: [R-009, R-010, Q-13]
kind: new
execution: todo
risk_flags: []
files: [src/pod/book/intros.py, src/pod/book/listing.py, prompts/intro.txt, prompts/listing.txt, src/pod/cli.py, tests/test_intros.py]
size: M
hours: 3
---

# WI-011: Draft episode intros, the listing text and the AI-content list

## Goal
`pod book <quarter>` drafts a short French intro per episode, the quarter's listing text (title, subtitle, description, keywords) and `ai-content.md`. That file states which parts are AI-generated, so the owner can answer KDP's disclosure questions truthfully.

## Context
- [plan § Quarterly manuscript and extra content](../plan.md#quarterly-manuscript-and-extra-content) — intros go into `book/<quarter>/intros/<ep>.md` and are marked AI-drafted until the owner's edit changes their checksum; `listing.md` holds title, subtitle, description and keywords; `ai-content.md` lists the AI-generated parts (Q-13, A-020).
- [plan § Shared rules](../plan.md#shared-rules) — rows Text-model call, Book quarter folder (owner-edited intros are never overwritten), Settings (`[book]`: listing field limits), Atomic writes, Run report (book error line).
- [assumptions](../assumptions.md#unverified-outside-facts) — before starting, verify at the official source: A-052 (KDP and Shopify listing field limits), A-020 (what KDP asks to disclose), A-023 and A-033 (royalty band and fixed book price; the assumptions log ties both to this item, though the price itself is the owner's). Intro length is 150–300 French words (A-063).
- Tune `prompts/intro.txt` and `prompts/listing.txt` on `eval/dev/` episodes only.

## Acceptance criteria
### AC-1: An intro per episode, never overwriting the owner
- Given the `2026Q4` episodes with approved transcripts
- When `pod book 2026Q4` runs, the owner edits one intro, and it runs again
- Then each episode has `intros/<EPISODE>.md` of 150–300 words, with its draft sha256 recorded in `ai-content.md`. The edited intro is left as it is and shows as owner-edited, because its checksum changed
- Verify: `uv run pytest -q tests/test_intros.py -k intros` with a stubbed Ollama

### AC-2: The AI-content list matches what was generated
- Given a built quarter
- When `ai-content.md` is written
- Then it lists, per episode, the intro (AI-drafted or owner-edited), the cover (AI-generated, SDXL) and the transcript (machine transcription of the owner's own speech, corrected by rule and by the owner), plus the listing text (AI-drafted). These are grouped by the categories KDP asks about, as verified for A-020
- Verify: `uv run pytest -q tests/test_intros.py -k aicontent`; the owner compares it with KDP's questions (manual-check)

### AC-3: Listing text within the channel limits
- Given the verified field limits in `config/pipeline.toml` `[book]`
- When `listing.md` is drafted
- Then title, subtitle, description and keywords are in French, within every limit, and claim nothing the book does not contain (one chapter per episode, intros, sources, covers)
- Verify: `uv run pytest -q tests/test_intros.py -k listing`

### AC-4: Failure leaves no partial file
- Given Ollama is stopped
- When `pod book 2026Q4` runs
- Then it prints `FAILED: 2026Q4 · intros · Ollama not running`, exits 1, and no `.part` file is promoted
- Verify: `uv run pytest -q tests/test_intros.py -k failure`

### AC-5: Sample run on the test quarter
- Given the test quarter `2026Q4`
- When `uv run pod book 2026Q4` runs
- Then the intros, `listing.md` and `ai-content.md` exist, and the owner reads one intro and the listing and approves or edits them
- Verify: the files and the owner's verdict in the evidence (sample-run)

## Files
- `src/pod/book/intros.py` — intro drafting and the `ai-content.md` table
- `src/pod/book/listing.py` — `listing.md` and the limit check
- `prompts/intro.txt`, `prompts/listing.txt` — the French instruction prompts
- `src/pod/cli.py` — calls both from `pod book`
- `tests/test_intros.py` — the tests above

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: `pod book <quarter>`, after the manuscript step. Input: the approved transcripts and show notes. Output: the intros, `listing.md` and `ai-content.md`. Retries: at most 2 per call. Safe re-run key: an intro whose checksum differs from its recorded draft is never rewritten. Run `pod book` again after editing so the manuscript includes the final intros.

## Out of scope
- Uploading or pasting the listing (the owner's action).
- Setting the price (the owner's, after A-023 and A-033).
- Writing sources (the owner's).

## Verification
1. `uv run pytest -q` — all tests pass.
2. `uv run pod book 2026Q4` — the files exist; the owner's verdict.
3. The rows for A-020, A-023, A-033 and A-052 in `assumptions.md` show `verified` (DONE-11).

## Rollback
<!-- optional -->
