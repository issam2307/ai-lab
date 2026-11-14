---
id: WI-008
type: item
status: approved
version: 1.0
depends_on: [plan, WI-006, WI-007]
last_updated: 2026-11-14
type_profile: automation
traces: [R-005, Q-09, Q-08]
kind: new
execution: todo
risk_flags: []
files: [src/pod/stages/cover.py, src/pod/imagegen.py, prompts/cover_scene.txt, prompts/cover.txt, style/SOURCES.md, tests/test_cover.py]
size: M
hours: 3.5
---

# WI-008: Generate four engraving-style cover candidates per episode

## Goal
Each run writes four 3000×3000 RGB JPEG cover candidates in one fixed engraving style, made from the episode summary with recorded seeds. A style sheet of public-domain engravings is what the owner judges them against.

## Context
- [plan § Cover stage](../plan.md#cover-stage) — the English scene line (subject, period, setting; no text, no living person), the fixed template in `prompts/cover.txt` with style words and negative prompt, SDXL at 1024×1024, 4 candidates, seeds from slug + run number, then Real-ESRGAN ×4, Lanczos to 3000×3000 and one fixed ink-tone curve, and the `style/` sheet (6–10 engravings from before 1900, with sources). There is no image-prompt adapter.
- [plan § Decisions](../plan.md#decisions) — D-05 (SDXL base 1.0, licence URL), D-06 (Real-ESRGAN x4plus via spandrel; Lanczos alone is the alternative) and D-10 (3000×3000 RGB JPEG, no alpha, no text; Apple spec URL).
- [plan § Shared rules](../plan.md#shared-rules) — rows GPU child process (`python -m pod.imagegen`), Text-model call, Stage contract, Run record, Run report, Settings (`[cover]`: scheduler, steps, guidance, curve, JPEG quality), Output names, Licence register.
- [assumptions](../assumptions.md#unverified-outside-facts) — before starting: A-048 (Real-ESRGAN weights licence) must be verified, or else use the D-06 alternative; A-049 (the host's image size limit) must be checked once the host is named. A-043: regenerating draws the next seeds.
- [brief § Risks](../brief.md#risks) — K-05: style sources only from collections whose terms allow commercial reuse, each source recorded.

## Acceptance criteria
### AC-1: The scene line fills the fixed template
- Given a stubbed summary and model reply
- When the stage builds the prompt
- Then one English scene line is placed into `prompts/cover.txt`. The final prompt and both prompt sha256 values are in `run.json`, and the line appears in `review.md`
- Verify: `uv run pytest -q tests/test_cover.py -k prompt`

### AC-2: Seeds are recorded and change on a new run
- Given slug `jeanne-d-arc`
- When seeds are derived for runs 1 and 2
- Then each run gets 4 seeds that are always the same for that slug and run number, run 2's differ from run 1's, and all are recorded in `run.json`
- Verify: `uv run pytest -q tests/test_cover.py -k seeds`

### AC-3: Every candidate meets the file spec
- Given a finished cover stage
- When the validator checks `cover-1.jpg` to `cover-4.jpg`
- Then each is 3000×3000, RGB, JPEG, with no alpha channel, and `review.md` prints its file size. Any other file fails the stage
- Verify: `uv run pytest -q tests/test_cover.py -k filespec` on a sample run's outputs (format-validation)

### AC-4: Style sheet and licences are recorded
- Given 6–10 engravings in `style/`
- When the licence check runs
- Then each image has a source URL, date and licence in `style/SOURCES.md` and a row in `LICENCES.md`, as do SDXL, Real-ESRGAN and spandrel
- Verify: `uv run python scripts/check_licences.py` exits 0

### AC-5: Failure path, and owner review on a real episode
- Given a dev episode
- When the stage runs with `POD_TEST_FILL_VRAM=1`, then normally
- Then the first run exits 1 with `FAILED: <episode> · cover · CUDA out of memory` and nothing `done`. The second makes 4 candidates, which the owner judges against `style/`. `stages.cover.seconds` is recorded
- Verify: both runs on `eval/dev/<file>`; the owner's verdict and the candidates in the evidence (sample-run, manual-check)

## Files
- `src/pod/stages/cover.py` — the stage: scene line, seeds, validator, `review.md` section
- `src/pod/imagegen.py` — the child: SDXL, Real-ESRGAN, Lanczos, curve, JPEG
- `prompts/cover_scene.txt` — the scene-line instruction; `prompts/cover.txt` — the fixed style template
- `style/SOURCES.md` — one line per engraving; the images sit beside it in `style/`
- `tests/test_cover.py` — the tests above

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: after notes, inside `pod run`. Input: the summary from `shownotes.md`. Output: 4 candidates. The text model unloads before SDXL loads. Retries: the scene line at most 2 times; no retry for the image child. Quality measure: G-03, the owner's style review, with acceptance and regeneration counts per episode.

## Out of scope
- An image-prompt adapter or any style training (needs a new decision).
- Text on covers (A-043).
- `pod regen --only cover` (WI-009).

## Verification
1. `uv run pytest -q` — all tests pass.
2. `POD_TEST_FILL_VRAM=1 uv run pod run eval/dev/<file> --name oom2` — exits 1 with the named cause.
3. `uv run pod run eval/dev/<file> --name dev4` — 4 candidates; the owner's review.
4. `uv run python scripts/check_licences.py` — exits 0.

## Rollback
<!-- optional -->
