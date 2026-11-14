---
id: WI-003
type: item
status: approved
version: 1.0
depends_on: [plan, WI-002]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, Q-09, Q-04]
kind: new
execution: todo
risk_flags: []
files: [config/models.yaml, podpipe/models.py, podpipe/stages/transcribe.py, podpipe/runner.py, podpipe/cli.py, tests/test_transcribe.py]
size: M
hours: 3
---

# WI-003: Add model pinning and the transcribe stage

## Goal
The three models are pinned and downloaded once, and a real 60-minute episode becomes a time-stamped raw transcript offline, with its duration and GPU memory measured against the stop-if.

## Context
- [plan § Pipeline flow](../plan.md#pipeline-flow) — transcribe row: input audio → `raw.json`.
- [plan § Models, tools and licences](../plan.md#models-tools-and-licences) — pins in `config/models.yaml`, `podpipe models fetch`, offline mode (`HF_HUB_OFFLINE=1`), the order for freeing GPU memory.
- [plan § Decisions](../plan.md#decisions) — D-02 openai-whisper `large-v3` (`turbo` only if Q-09 fails), D-04 Qwen3-30B-A3B-Instruct-2507 `q4_K_M` on Ollama, D-05 Z-Image-Turbo.
- [Shared rules](../plan.md#shared-rules) — Stage contract, Segments, GPU discipline, Run report.
- [brief § Stop if](../brief.md#stop-if) — S-01: more than 4 h for a 60-min episode stops the local approach for that stage.
- Language is English (A-004); peak memory as in A-051 ([assumptions](../assumptions.md#assumptions)).

## Acceptance criteria
### AC-1: Models pinned and fetched once
- Given `config/models.yaml` with a revision hash or digest for each model (for openai-whisper, the checkpoint's SHA-256)
- When `podpipe models fetch` runs twice
- Then the first run downloads the pinned versions, the second downloads nothing, and `podpipe licences check` passes
- Verify: `uv run podpipe models fetch` twice, then `uv run podpipe licences check`

### AC-2: Raw transcript shape
- Given an ingested episode
- When `podpipe run E042 --only transcribe` runs
- Then `raw.json` follows the Segments rule (index, start, end, text, word times) and `done.json` records model, checksum, language and settings
- Verify: `uv run pytest tests/test_transcribe.py -k shape` (schema check, model stubbed) and the sample run's `raw.json`

### AC-3: Timed real episode, offline
- Given a real 60-min episode and no network
- When `unshare -rn uv run podpipe run E042 --only transcribe` runs
- Then the stage is ok, and `report.json` gives its duration and peak GPU memory (under 32 GB); the evidence states the duration against S-01 (4 h) and Q-09 (2 h for the whole flow)
- Verify: the command above and its `report.json`

### AC-4: Failure frees the GPU and is visible
- Given a truncated audio copy
- When transcribe runs
- Then it fails with the decoder's reason, `STATUS.md` shows failed, no `done.json` exists, and GPU memory returns to its idle level
- Verify: `uv run pytest tests/test_transcribe.py -k failure` and `nvidia-smi` after the run

### AC-5: Audio untouched
- Given the sha256 of the inbox file and `input/` copy before AC-3
- When the run ends
- Then both are unchanged
- Verify: `sha256sum` before and after

## Files
- `config/models.yaml` — model ids, revisions or digests, Ollama `seed`.
- `podpipe/models.py` — fetch, offline loading, freeing, peak-memory sampling.
- `podpipe/stages/transcribe.py` — the stage.
- `podpipe/runner.py` — register `transcribe` after `intake`, `reads`: intake.
- `podpipe/cli.py` — `models fetch` command.
- `tests/test_transcribe.py` — shape and failure tests.

## Behaviour
<!-- optional -->

## Run behaviour
Input: `input/` audio, decoded by ffmpeg. Output: `raw.json`. Safe re-run: a new run folder, earlier output stays. No retry. Sample run: AC-3.

## Out of scope
- Name fixes (WI-004), clean-up (WI-006), word-error scoring (WI-005).
- Switching to `turbo`: only if the timed run fails Q-09; report it, do not switch.

## Verification
1. `uv run pytest tests/test_transcribe.py` — all pass.
2. `uv run podpipe models fetch` (twice) and `uv run podpipe licences check` — exit 0.
3. AC-3 offline run; durations and peak memory pasted into the evidence.
4. `sha256sum` of inbox file and `input/` copy match before and after.

## Rollback
<!-- optional -->
