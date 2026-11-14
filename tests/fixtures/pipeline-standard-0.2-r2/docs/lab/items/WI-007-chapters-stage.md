---
id: WI-007
type: item
status: approved
version: 1.0
depends_on: [plan, WI-005, WI-006]
last_updated: 2026-11-14
type_profile: automation
traces: [R-003, Q-06]
kind: new
execution: todo
risk_flags: []
files: [podpipe/stages/chapters.py, prompts/chapters.md, podpipe/runner.py, tests/test_chapters.py]
size: S
hours: 2
---

# WI-007: Add the chapters stage

## Goal
Each episode gets chapter markers whose start times come from real segment times, as a JSON chapter file and as a text list for the show notes.

## Context
- [plan § Pipeline flow](../plan.md#pipeline-flow) — chapters row (`chapters.json`, `chapters.md`) and the **Chapters** bullet: the model returns `{segment_index, title}` through a JSON schema; start times are copied from the segment; the first chapter starts at 0.
- [plan § Decisions](../plan.md#decisions) — D-12: JSON chapters format (spec linked there), no change to the original audio.
- [Shared rules](../plan.md#shared-rules) — Text model calls, GPU discipline, Segments (input is the current `named.json`), Chapters list, Stage contract.
- [plan § How it is checked](../plan.md#how-it-is-checked) — R-003/Q-06 row.
- A-023 (host's chapter support) is unverified but does not block this item: the JSON file and text list serve any host; only an MP3 copy would depend on it.

## Acceptance criteria
### AC-1: Start times come only from segments
- Given 40 segments and a stubbed reply choosing segments 0, 12 and 27 with titles
- When the stage runs
- Then `chapters.json` start times equal those segments' starts, ascending, the first is 0; a reply with an index out of range or not ascending fails the stage with that reason
- Verify: `uv run pytest tests/test_chapters.py -k times`

### AC-2: File formats
- Given a successful stage
- When `chapters.json` and `chapters.md` are read
- Then `chapters.json` has `version` and `chapters[{startTime, title}]` per the D-12 spec, and `chapters.md` has one `hh:mm:ss Title` line per chapter, same order and titles
- Verify: `uv run pytest tests/test_chapters.py -k formats`

### AC-3: Starts match the owner's marks
- Given the 3 reference episodes with the owner's chapter marks
- When `podpipe run <E> --from chapters` runs on each, then `podpipe score`
- Then every generated chapter start is within 15 s of the owner's nearest mark (Q-06), or each miss is listed with its gap
- Verify: `uv run podpipe score`; report in the evidence

### AC-4: Real sample and model unloaded
- Given a real tuning episode
- When `podpipe run E042 --only chapters` runs
- Then the report is ok with duration and peak GPU memory, and `ollama ps` shows no loaded model afterwards
- Verify: the run's `report.json` and `ollama ps`

## Files
- `podpipe/stages/chapters.py` — the stage.
- `prompts/chapters.md` — instruction and reply schema.
- `podpipe/runner.py` — register `chapters` after `clean`, `reads`: names.
- `tests/test_chapters.py` — the tests above, model stubbed.

## Behaviour
<!-- optional -->

## Run behaviour
Input: current `named.json` (`reads`: names). Settings and prompt sha256 in `done.json`. A re-run marks only notes stale; `--from chapters` runs chapters then notes, and the cover stays current (current.json rule).

## Out of scope
- An MP3 copy with embedded chapters (D-12, only if the host needs it, A-023).
- Owner's chapter-title review (the review log, WI-009).

## Verification
1. `uv run pytest tests/test_chapters.py` — all pass.
2. AC-3 runs and `uv run podpipe score` — chapter results against 15 s.
3. AC-4 sample run — report ok, `ollama ps` empty.

## Rollback
<!-- optional -->
