---
id: WI-005
type: item
status: approved
version: 1.0
depends_on: [plan, WI-003, WI-004]
last_updated: 2026-11-14
type_profile: automation
traces: [R-003, Q-03, Q-07]
kind: new
execution: todo
risk_flags: []
files: [src/pod/llm.py, src/pod/stages/chapters.py, prompts/chapters.txt, src/pod/eval.py, src/pod/cli.py, tests/test_chapters.py]
size: M
hours: 3
---

# WI-005: Produce chapter markers with the local text model

## Goal
Each run writes `chapters.txt` and Podcasting 2.0 `chapters.json`. Titles come from the local text model and times from `paragraphs.json`. `pod eval chapters` measures the starts against the owner's marks. This is the first test of the text model on a full French episode.

## Context
- [plan § Chapters stage](../plan.md#chapters-stage) — the model's input, the JSON schema `{"chapters":[{"paragraph":int,"title":str}]}`, the validator, and the two output formats.
- [plan § Decisions](../plan.md#decisions) — D-04 (model and Ollama settings) and D-09 (chapter formats; spec URL in that row).
- [plan § Shared rules](../plan.md#shared-rules) — rows Text-model call (`llm.generate` is created here), Stage contract, Run record, Run report, Settings (`[chapters]`), Output names, Evaluation sets (marks files).
- [plan § Not in this version](../plan.md#not-in-this-version) — the ID3 tags on an MP3 copy are cut.
- [assumptions](../assumptions.md#assumptions) — A-040 (Mistral's French is good enough; if not, switch to the D-04 alternative) and A-046 (a 60-minute transcript fits in 32,768 tokens). This item checks both.
- Tune `prompts/chapters.txt` on `eval/dev/` episodes only, never on the 3 marked reference episodes.

## Acceptance criteria
### AC-1: Times come from the paragraphs, never the model
- Given a stubbed model reply `{"chapters":[{"paragraph":0,"title":"…"},{"paragraph":7,"title":"…"}, …]}`
- When the stage runs
- Then each chapter's start time is paragraph N's `start` from `paragraphs.json`
- Verify: `uv run pytest -q tests/test_chapters.py -k times`

### AC-2: The validator and the retries
- Given replies that break a rule (4 chapters, first not at paragraph 0, not increasing, a title over 70 characters)
- When the stage runs
- Then each rule is reported by name, `llm.generate` retries at most twice with the message and seed + 1, and then the stage fails with `FAILED: <episode> · chapters · <rule>`. `retries` and `prompt_tokens` are in `run.json`
- Verify: `uv run pytest -q tests/test_chapters.py -k validator`

### AC-3: Both formats are correct
- Given a valid reply
- When the stage writes its outputs
- Then `chapters.txt` has lines like `HH:MM:SS Titre`, and `chapters.json` has `"version":"1.2.0"` and chapters with `startTime` in seconds and `title`. The source sha256 is unchanged
- Verify: `uv run pytest -q tests/test_chapters.py -k formats`

### AC-4: Ollama down is named
- Given the Ollama service is stopped
- When the stage runs
- Then `pod` exits 1, `review.md` opens with `FAILED: <episode> · chapters · Ollama not running`, and nothing is marked `done`
- Verify: stop Ollama, then `uv run pod run eval/dev/<file> --name nollm`; exit 1 with that line

### AC-5: Quality on real episodes
- Given the 3 reference episodes run through `pod run`, with marks in `eval/reference/marks/`
- When `uv run pod eval chapters` runs
- Then each episode has 5–15 chapters, each start is within 15 s of an owner mark, and `prompt_tokens` < 32768. The owner reads the titles of one episode and judges whether the French is usable (A-040)
- Verify: `uv run pod eval chapters` output and the owner's verdict in the evidence (quality-metric, DONE-6)

## Files
- `src/pod/llm.py` — `generate()` (Shared rules: Text-model call)
- `src/pod/stages/chapters.py` — the stage, validator, outputs, `review.md` section
- `prompts/chapters.txt` — the French instruction prompt
- `src/pod/eval.py`, `src/pod/cli.py` — `eval chapters`
- `tests/test_chapters.py` — the tests above, with a stubbed Ollama

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: after the transcript, inside `pod run`. Input: `paragraphs.json`. Output: `chapters.txt` and `chapters.json`. Retries: at most 2, with seed + 1. Ollama unloads after each call (`keep_alive` 0). A re-run writes a new run only. Quality measure: Q-03 by `pod eval chapters`.

## Out of scope
- ID3 chapter tags (Not in this version).
- Show notes (WI-006).
- Changing the model: if A-040 fails, report it and the owner decides on the D-04 alternative.

## Verification
1. `uv run pytest -q` — all tests pass.
2. `uv run pod run eval/dev/<60-min file> --name dev2` — exits 0; check `prompt_tokens` and `seconds`.
3. The AC-4 check with Ollama stopped.
4. `uv run pod eval chapters` — within 15 s; the owner's verdict on the titles.

## Rollback
<!-- optional -->
