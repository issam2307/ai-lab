---
id: WI-006
type: item
status: approved
version: 1.0
depends_on: [plan, WI-005]
last_updated: 2026-11-14
type_profile: automation
traces: [R-004, Q-04]
kind: new
execution: todo
risk_flags: []
files: [src/pod/stages/notes.py, src/pod/crosscheck.py, prompts/notes.txt, tests/test_notes.py]
size: M
hours: 2.5
---

# WI-006: Produce show notes with checked names, places and dates

## Goal
Each run writes `shownotes.md` and `entities.json`: a French summary, the chapter list copied from `chapters.json`, and the people, places and dates named in the episode. Any entity or summary name that is not in the transcript is dropped or flagged.

## Context
- [plan § Show notes stage](../plan.md#show-notes-stage) — the 150–250-word French summary, entities with paragraph id and verbatim quote, the chapter list copied rather than rewritten, both cross-check rules, and the note that the check is a filter only and the owner's review is the factual check (O-015).
- [plan § Shared rules](../plan.md#shared-rules) — rows Text-model call, Stage contract, Run record, Run report, Settings (`[notes]`), Output names.
- Glossary forms for matching: `config/glossary.toml` (WI-003).
- Tune `prompts/notes.txt` on `eval/dev/` episodes only.

## Acceptance criteria
### AC-1: The notes have every section
- Given a stubbed model reply with a summary and entities
- When the stage runs
- Then `shownotes.md` has a 150–250-word summary, the chapter list copied word for word from `chapters.json`, and people, places and dates sections. `entities.json` holds each entity with type, name, paragraph id and quote
- Verify: `uv run pytest -q tests/test_notes.py -k sections`

### AC-2: Invented entities are dropped
- Given a reply with a planted invented person and a planted date that are not in their quoted paragraphs
- When the cross-check runs (normalising case, accents and glossary forms)
- Then both are dropped from `shownotes.md` and `entities.json` and listed under "dropped" in `review.md`. Real entities stay
- Verify: `uv run pytest -q tests/test_notes.py -k crosscheck`

### AC-3: An unsupported summary is retried, then flagged
- Given a summary containing a capitalised name or a number that is not in the transcript
- When the stage runs
- Then `llm.generate` retries at most twice. If it still fails, the summary is kept, flagged in `review.md` with the unsupported words, and the stage is `done`
- Verify: `uv run pytest -q tests/test_notes.py -k summary`

### AC-4: Empty sections and Ollama down fail the stage
- Given a reply with an empty summary, or Ollama stopped
- When the stage runs
- Then `pod` exits 1, `review.md` opens with `FAILED: <episode> · notes · <cause>`, and nothing is marked `done`
- Verify: `uv run pytest -q tests/test_notes.py -k failure`

### AC-5: Sample run on a real episode
- Given a dev episode with transcript and chapters done
- When `pod run` completes the notes stage
- Then the owner confirms each section is present and reads the summary. `stages.notes.seconds` is recorded
- Verify: `uv run pod run eval/dev/<file> --name dev3`; `shownotes.md` and the owner's verdict in the evidence (sample-run)

## Files
- `src/pod/stages/notes.py` — the stage, validator, `shownotes.md`, `entities.json`, `review.md` section
- `src/pod/crosscheck.py` — entity and summary checks against `paragraphs.json`
- `prompts/notes.txt` — the French instruction prompt and the entity JSON schema
- `tests/test_notes.py` — the tests above, with a stubbed Ollama

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: after chapters, inside `pod run`. Input: `paragraphs.json` and `chapters.json`. Output: `shownotes.md` and `entities.json`. Retries: at most 2 for the summary. A re-run writes a new run only. Quality: Q-04, with 0 unchecked entities in notes the owner approves.

## Out of scope
- Fact-checking dates or attributions; that is the owner's review (O-015).
- The cover scene line (WI-008).

## Verification
1. `uv run pytest -q` — all tests pass.
2. `uv run pod run eval/dev/<file> --name dev3` — exits 0; sections present.
3. `uv run python scripts/check_licences.py` — exits 0.

## Rollback
<!-- optional -->
