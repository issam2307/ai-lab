---
id: WI-010
type: item
status: approved
version: 1.0
depends_on: [plan, WI-009]
last_updated: 2026-11-14
type_profile: automation
traces: [R-005, Q-04, Q-07, Q-09, Q-10, R-007]
kind: new
execution: todo
risk_flags: []
files: [podpipe/stages/cover.py, config/cover-style.yaml, prompts/subject.md, podpipe/runner.py, tests/test_cover.py]
size: M
hours: 3.5
---

# WI-010: Add the cover stage and prove the whole episode flow offline

## Goal
Each episode gets 4 repeatable engraving-style cover candidates at podcast size, and one real 60-minute episode runs from inbox to approval with no network within 2 hours.

## Context
- [plan § Pipeline flow](../plan.md#pipeline-flow) — cover row and the **Cover** bullet: fixed recipe + subject, 4 candidates, native size resampled to 3000 px, RGB, no transparency.
- [plan § Decisions](../plan.md#decisions) — D-05 Z-Image-Turbo, 8 steps, guidance 0; D-06 text recipe only, no style images, no lettering.
- [plan § Models, tools and licences](../plan.md#models-tools-and-licences) — the cover stage refuses any style image whose register row is not "yes"; text model unloaded before diffusers loads.
- [Shared rules](../plan.md#shared-rules) — Cover seeds, GPU discipline, Text model calls (subject line from `meta.json`), Review set, Stage contract.
- [plan § Formats, sizes and variants per channel](../plan.md#formats-sizes-and-variants-per-channel) — episode `cover-N.png` row.
- A-022 is unverified ([assumptions](../assumptions.md#unverified-outside-facts)): check Apple's episode-art page cited in D-06 first; if it differs from the row above, stop and report. A-033 does not apply: no style images are used. Recipe wording: A-057; resampling: A-043.

## Acceptance criteria
### AC-1: Candidates meet the spec and are recorded
- Given an episode with `meta.json`
- When `podpipe run E042 --only cover` runs
- Then `cover-1..4.png` are 3000×3000, RGB, without alpha, and `cover.json` records subject, full prompt, the 4 seeds, steps, guidance, native size, model revision and package versions
- Verify: `uv run pytest tests/test_cover.py -k spec` (checks the real outputs' size, mode and fields)

### AC-2: Same seed, same image
- Given a candidate's recorded seed and settings
- When it is generated again on the same PC
- Then the image sha256 is identical (Q-04)
- Verify: `uv run pytest tests/test_cover.py -k repeat`

### AC-3: Unlicensed style input refused
- Given a test style config naming one Gallica file
- When the stage runs
- Then it fails with "licence register: no — K-11" and writes no image
- Verify: `uv run pytest tests/test_cover.py -k refuse_style`

### AC-4: Cover and text re-runs leave each other alone
- Given a complete episode, registered with `reads`: intake (Stage contract)
- When `podpipe run E042 --only cover` runs again, and then `podpipe run E042 --only notes`
- Then attempt 2 uses new seeds (Cover seeds rule) and every other stage's output sha256 is unchanged; the notes re-run leaves the cover's `current.json` entry, `cover.json` seeds and checksums unchanged, nothing stale, and the episode approvable (O-020)
- Verify: `uv run pytest tests/test_cover.py -k "only_cover or notes_keeps_cover"` plus `sha256sum` of the outputs and `current.json` before and after the real runs

### AC-5: Whole flow offline, within time, nothing sent
- Given a real 60-min episode in the inbox and a namespace with no network
- When `podpipe run` and then `podpipe approve` run in it
- Then every stage is ok, total time ≤ 2 h, each stage's peak GPU memory < 32 GB, the inbox audio sha256 is unchanged, and a scan of `config/` and `podpipe/` finds no key, account, upload or send call
- Verify: `unshare -rn` run (bring up `lo` and start `ollama serve` inside it); `report.json`; `sha256sum`; `grep -rniE "api[_-]?key|token|upload|smtp|requests\.post" config podpipe`

## Files
- `podpipe/stages/cover.py` — subject line, generation, resampling, refusal, `cover.json`.
- `config/cover-style.yaml` — the style recipe text and settings.
- `prompts/subject.md` — one-line subject from the episode title.
- `podpipe/runner.py` — register `cover` after `notes`, `reads`: intake.
- `tests/test_cover.py` — the tests above.

## Behaviour
<!-- optional -->

## Run behaviour
Input: `meta.json`. One cover run = one attempt (A-044). No retry; out of memory fails the stage with that reason.

## Out of scope
- The quarter's book cover (WI-013); choosing the cover (owner, through `approve`); a trained style model (brief "Not now").
- The nightly scheduled start (Not in this version).

## Verification
1. `uv run pytest tests/test_cover.py` — all pass.
2. AC-5 offline run and approval — report, timings, checksums and scan output in the evidence.
3. Owner looks at the 4 candidates and logs attempts in `review-log.csv` (Q-07 is judged over 5 episodes).

## Rollback
<!-- optional -->
