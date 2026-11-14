---
id: WI-006
type: item
status: approved
version: 1.0
depends_on: [plan, WI-004, WI-005]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, Q-05]
kind: new
execution: todo
risk_flags: []
files: [podpipe/llm.py, podpipe/stages/clean.py, prompts/clean.md, podpipe/runner.py, tests/test_clean.py]
size: M
hours: 4
---

# WI-006: Add the clean stage with its word-change guard

## Goal
The named transcript becomes a readable, paragraphed `transcript.md` in which the text model could only delete fillers and repeats and add punctuation, every deletion and every rejected change is listed, and quoted passages are flagged.

## Context
- [plan § Pipeline flow](../plan.md#pipeline-flow) — clean row (outputs `transcript.md`, `changes.md`, `quotes.md`), the **Clean rule** bullet (1,200-word chunks cut at segment ends, word-level diff, rejections) and the **Quotes** bullet (model labels plus cue phrases).
- [plan § Decisions](../plan.md#decisions) — D-04: temperature 0, fixed seed, JSON-schema output.
- [Shared rules](../plan.md#shared-rules) — Text model calls, GPU discipline, Segments, Transcript format, Flag files, Stage contract.
- [brief § Risks](../brief.md#risks) — K-02 quotes must be flagged; A-013, A-031, A-040 ([assumptions](../assumptions.md#assumptions)).
- Tune `prompts/clean.md` only on episodes in `reference/tuning.txt`; score on the reference set (DONE-6, [plan § Done rules](../plan.md#done-rules)).

## Acceptance criteria
### AC-1: Substitutions are rejected
- Given a stubbed model reply that changes "1789" to "1788" and "Danton" to "Marat" in a chunk
- When the guard checks the chunk
- Then the original words are kept at both spots and `changes.md` lists each with its time, the rejected and the kept wording
- Verify: `uv run pytest tests/test_clean.py -k substitution`

### AC-2: Only deletions and punctuation pass
- Given any chunk and its stubbed cleaned version
- When compared lowercased with punctuation removed
- Then the output words are an in-order subsequence of the input words, inserted words are rejected like AC-1, and every deleted span is listed in `changes.md` with its time
- Verify: `uv run pytest tests/test_clean.py -k subsequence`

### AC-3: Chunks and paragraph tags
- Given a 9,000-word named transcript
- When the stage runs with a stubbed model
- Then chunks are about 1,200 words and end at segment ends, and each `transcript.md` paragraph starts `[hh:mm:ss] ` with its first segment's start
- Verify: `uv run pytest tests/test_clean.py -k format`

### AC-4: Quotes flagged
- Given a passage after "in the words of" and a passage the model labels as a quotation
- When the stage runs
- Then both are listed in `quotes.md` with their times, and the named source when the transcript gives one
- Verify: `uv run pytest tests/test_clean.py -k quotes`

### AC-5: Real runs meet the transcript target
- Given the 3 reference episodes and one real 60-min episode, with Ollama running
- When `podpipe run <E> --from clean` runs on each, then `podpipe score`
- Then word errors are at most 3% and names at least 98% on the reference set; the report gives duration and peak GPU memory; `ollama ps` shows no loaded model afterwards; with Ollama stopped the stage fails with that reason
- Verify: the runs, `uv run podpipe score`, `ollama ps`, and `uv run pytest tests/test_clean.py -k ollama_down`

## Files
- `podpipe/llm.py` — local Ollama client per the Text model calls rule, including unload at stage end.
- `podpipe/stages/clean.py` — chunking, model calls, word-level guard, outputs.
- `prompts/clean.md` — the clean-up instruction and reply schema.
- `podpipe/runner.py` — register `clean` after `names`, `reads`: names.
- `tests/test_clean.py` — the tests above, model stubbed.

## Behaviour
<!-- optional -->

## Run behaviour
Input: current `named.json`. Same settings and prompt give the same output (temperature 0, fixed seed); prompt sha256 and model digest in `done.json`. No retry; a failed chunk fails the stage and nothing is current.

## Out of scope
- Chapters and show notes (WI-007, WI-008); deciding whether a quote is allowed in the book (owner review).

## Verification
1. `uv run pytest tests/test_clean.py` — all pass.
2. AC-5 runs and `uv run podpipe score` — report in the evidence; if the 3% target is missed after tuning, say so with the numbers.
3. `sha256sum` of the 4 episodes' audio before and after — unchanged.

## Rollback
<!-- optional -->
