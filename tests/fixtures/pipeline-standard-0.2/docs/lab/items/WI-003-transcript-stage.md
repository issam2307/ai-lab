---
id: WI-003
type: item
status: approved
version: 1.0
depends_on: [plan, WI-002]
last_updated: 2026-11-14
type_profile: automation
traces: [R-002, Q-02, Q-07]
kind: new
execution: todo
risk_flags: []
files: [src/pod/asr.py, src/pod/cleaning.py, src/pod/stages/transcript.py, config/glossary.toml, config/fillers.txt, tests/test_transcript.py]
size: M
hours: 3.5
---

# WI-003: Produce the clean transcript with glossary names

## Goal
Each run turns `work/audio-16k.wav` into a raw transcript, paragraphs and a clean `transcript.md`. Glossary names are corrected, fillers and repeats are removed by rule only, and a guard fails the stage if any other word changed.

## Context
- [plan § Transcript stage](../plan.md#transcript-stage) — every setting (large-v3, `fr`, float16, beam 5, VAD, word timestamps, glossary-seeded prompt), the `transcribe(wav, language, prompt)` interface, the glossary format, the three cleaning rules, the guard and the `paragraphs.json` fields.
- [plan § Decisions](../plan.md#decisions) — D-02 (if faster-whisper failed on the card in WI-001, `transcribe()` uses openai-whisper with the same weights, and the signature stays the same) and D-03 (no text model touches the transcript).
- [plan § Safe re-runs, failures and off switch](../plan.md#safe-re-runs-failures-and-off-switch) — validator: ≥ 60 words per minute of audio (A-041).
- [plan § Shared rules](../plan.md#shared-rules) — rows Stage contract, GPU child process (`python -m pod.asr`, `POD_TEST_FILL_VRAM`), Run record, Run report, Settings (`[transcript]`), Output names, Evaluation sets (tune the paragraph values and glossary on `eval/dev/` only).
- Reference text and WER rules are in WI-004. Cleaning counts are reported separately from WER (A-045).

## Acceptance criteria
### AC-1: Recognition runs in a child process
- Given a run whose ingest stage is `done`
- When the transcript stage runs
- Then `python -m pod.asr` transcribes with the plan's settings and writes `transcript.raw.json` (segments with start, end, text and words). `run.json` records the model revision, the weights sha256, the settings and `seconds`
- Verify: a sample run on an `eval/dev/` episode; `run.json` `stages.transcript` in the evidence (sample-run)

### AC-2: Glossary names are corrected and logged
- Given `config/glossary.toml` holds `"Du Guesclin" = ["du guesclin", "du gay clin"]`
- When cleaning runs on "le connétable du gay clin"
- Then the text reads "le connétable Du Guesclin", matching is whole-word and ignores case and accents, and the hit is counted in `review.md`
- Verify: `uv run pytest -q tests/test_transcript.py -k glossary`

### AC-3: Cleaning follows the three rules
- Given raw segments with standalone fillers from `config/fillers.txt`, an immediate repeat ("le le") and a 1.6 s pause
- When cleaning runs
- Then the fillers are gone, the repeat is collapsed, and a new paragraph starts at the pause or after 6 sentences. `paragraphs.json` holds `{id, start, end, text}` and `transcript.md` holds the paragraphs
- Verify: `uv run pytest -q tests/test_transcript.py -k cleaning`

### AC-4: The guard catches any other change
- Given cleaning output in which one ordinary word has been changed by a planted test hook
- When the guard compares raw and clean words
- Then the stage fails, naming the changed word, and nothing is marked `done`. A normal run passes and `review.md` lists the counts of filler deletions, repeat collapses and glossary substitutions
- Verify: `uv run pytest -q tests/test_transcript.py -k guard`

### AC-5: Failures are named
- Given a transcript under 60 words per minute, or the child started with `POD_TEST_FILL_VRAM=1`
- When the stage runs
- Then `pod` exits 1, `review.md` opens with `FAILED: <episode> · transcript · <validator message>` or `· CUDA out of memory`, and the stage is not `done`
- Verify: `uv run pytest -q tests/test_transcript.py -k validator`; `POD_TEST_FILL_VRAM=1 uv run pod run eval/dev/<file> --name oom` exits 1 with that line

## Files
- `src/pod/asr.py` — `transcribe()` and the child entry point
- `src/pod/cleaning.py` — glossary, filler, repeat and paragraph rules, and the word-diff guard
- `src/pod/stages/transcript.py` — the stage (Stage contract), validator, outputs, `review.md` section
- `config/glossary.toml`, `config/fillers.txt` — starting lists, extended from `eval/dev/` listening
- `tests/test_transcript.py` — the tests above

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: after ingest, inside `pod run`. Input: `work/audio-16k.wav`, the glossary and the fillers. Output: the three transcript files. A re-run writes a new run folder only. No retries: a failed recognition fails the stage. Quality measure: WER and names in WI-004. Run time is recorded for a 60-minute episode (Q-01).

## Out of scope
- Measuring WER (WI-004).
- Any rewriting by a text model (D-03).
- Approving or editing `transcript.md` (WI-007).

## Verification
1. `uv run pytest -q` — all tests pass.
2. `uv run pod run eval/dev/<60-min file> --name dev1` — exits 0; `stages.transcript.seconds` recorded.
3. `POD_TEST_FILL_VRAM=1 uv run pod run eval/dev/<file> --name oom` — exits 1 with the named cause.
4. `uv run python scripts/check_licences.py` — exits 0.

## Rollback
<!-- optional -->
