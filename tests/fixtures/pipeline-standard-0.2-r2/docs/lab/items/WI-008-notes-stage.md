---
id: WI-008
type: item
status: approved
version: 1.0
depends_on: [plan, WI-007]
last_updated: 2026-11-14
type_profile: automation
traces: [R-004]
kind: new
execution: todo
risk_flags: []
files: [podpipe/stages/notes.py, podpipe/factcheck.py, prompts/notes.md, podpipe/runner.py, config/pipeline.yaml, tests/test_notes.py]
size: M
hours: 2.5
---

# WI-008: Add the show-notes stage and its fact check

## Goal
Each episode gets a show-notes draft written only from its transcript, with every year, number and name not found in the transcript or the names list flagged for the owner.

## Context
- [plan § Pipeline flow](../plan.md#pipeline-flow) — notes row (`shownotes.md`, `fact-flags.md`) and the **Notes** bullet: transcript only; the fact-check rule; sources come from `quotes.md`.
- [brief § First version](../brief.md#first-version) — R-004 sections: summary, chapter list, people, places and dates mentioned, sources the owner names.
- [brief § Risks](../brief.md#risks) — K-06 (invented facts), K-01 (a copyright line in each episode's notes).
- [Shared rules](../plan.md#shared-rules) — Fact check, Text model calls, GPU discipline, Chapters list, Flag files, Pipeline config (`author`).
- Copyright line wording: A-056 ([assumptions](../assumptions.md#assumptions)); the owner fills `author` before the sample run.
- [brief § Stop if](../brief.md#stop-if) — S-04: after 3 tuning attempts, more than 15 min of editing per episode drops the show notes.

## Acceptance criteria
### AC-1: Sections and copied parts
- Given current transcript, chapters and quotes for an episode
- When the stage runs with a stubbed model
- Then `shownotes.md` has the R-004 sections in order; its chapter list is `chapters.md` copied verbatim; its sources are taken from `quotes.md`; it ends with the copyright line (A-056)
- Verify: `uv run pytest tests/test_notes.py -k sections`

### AC-2: Planted wrong facts are flagged
- Given a stubbed reply containing a year, a number and a name that appear nowhere in the transcript or `names.csv`, and others that do
- When the fact check runs
- Then exactly the three planted items are listed in `fact-flags.md`, each with its sentence
- Verify: `uv run pytest tests/test_notes.py -k planted`

### AC-3: Missing input fails visibly
- Given chapters failed or stale for the episode
- When notes runs
- Then it fails with "chapters not current", `STATUS.md` shows failed, nothing is current
- Verify: `uv run pytest tests/test_notes.py -k missing_input`

### AC-4: Real sample and owner editing time
- Given a real tuning episode and `author` set
- When `podpipe run E042 --only notes` runs and the owner edits the draft to publishable
- Then the report is ok with duration and peak GPU memory, `ollama ps` is empty afterwards, and the evidence records the owner's editing minutes and the tuning attempt number (1–3, S-04)
- Verify: the run's `report.json`, `ollama ps`, owner's minutes in the evidence

## Files
- `podpipe/stages/notes.py` — the stage.
- `podpipe/factcheck.py` — the Fact check rule, reusable by the listing (WI-016).
- `prompts/notes.md` — instruction and reply schema.
- `podpipe/runner.py` — register `notes` after `chapters`, `reads`: clean, chapters.
- `config/pipeline.yaml` — add `author`.
- `tests/test_notes.py` — the tests above, model stubbed.

## Behaviour
<!-- optional -->

## Run behaviour
Input: current `transcript.md`, `chapters.md`, `quotes.md`, `names.csv`. Same prompt and settings give the same draft; prompt sha256 in `done.json`. Re-run with `--only notes` keeps earlier drafts in their run folders.

## Out of scope
- Publishing notes anywhere (R-006); fixing flagged facts (the owner does, in `review/`, WI-009).
- Listing texts for the book (WI-016, reuses `factcheck.py`).

## Verification
1. `uv run pytest tests/test_notes.py` — all pass.
2. AC-4 sample run — report ok; `ollama ps` empty; editing minutes and attempt number in the evidence.
3. If after the 3rd tuning attempt editing still takes over 15 min, the evidence says the S-04 stop sign is reached and the build stops for the owner.

## Rollback
<!-- optional -->
