---
id: WI-057
type: work-item
status: draft
version: 0.1
depends_on: [WI-056, design, ADR-0003]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-02
traces: [R-001, R-010, NFR-010]
kind: new
execution: todo
risk_flags: []
files: [pipeline/train/style-v3.toml, pipeline/train/dataset-v3.toml, pipeline/registry/components.csv, pipeline/config/local.toml]
size: S
---

# WI-057: Train and judge style attempt TA-03 (contingent)

## Goal
**Contingent — delivered only if TA-02 scored < 6/10 at WI-056.** The third and last attempt TA-03 has been trained with one recorded config change and judged blind on held-out prompts 21–30. The KC-02 outcome is final: `style-v3` becomes the shop LoRA, or KC-02 fires.

## Context
- [design § evaluation](../../03-design/design.md#evaluation) — prompts 21–30 for attempt 3; ≥ 6/10; three attempts maximum.
- [challenge § kill criteria](../../01-discovery/challenge.md#kill-criteria) — KC-02: after 3 attempts < 6/10 → stop and keep painting by hand; check by 2026-11-14.
- [ADR-0003 § Context](../../decisions/ADR-0003-lora-training-tool.md#context) — attempts differ only by a recorded config.
- [ADR-0001 § Decision](../../decisions/ADR-0001-base-model.md#decision) — if KC-02 fires after three SDXL attempts, the project stops rather than switching models.
- [WI-056](WI-056-style-ta02.md) — the same steps for TA-02 (config diff, `train.bat`, register, blind, verdict, switch on pass).
- [quality § DoD](../quality.md#definition-of-done) — D5, D6, D11, D15, D16.
- Planner decisions:
  - The change from TA-02 is the executor's choice, from the TA-01/TA-02 verdict notes. It is recorded as in WI-056.
  - On FAIL nothing is switched, and the owner gets the KC-02 result for the stop decision.

## Acceptance criteria
### AC-1: One recorded change
- Given the v2 configs
- When `style-v3.toml` / `dataset-v3.toml` are written
- Then `git diff --no-index` between v2 and v3 shows only the stated change, and the reason is in `subset.txt`
- Verify: the diff output in the evidence

### AC-2: Manifest and training
- Given `pipeline\train\train.bat TA-03`
- When it runs overnight
- Then the manifest has 0 images outside `scans.sha256`, checkpoints were written at each 25 %, and training time is ≤ 8 h with no OOM, recorded in `training/TA-03/`
- Verify: the manifest + training log + time record (D15, D16, NFR-010)

### AC-3: Registered
- Given the trained `style-v3.safetensors`
- When it is placed in `<DATA>/models/loras/`
- Then its SHA-256 is in the manifest and in a register row, and `doctor` exits 0
- Verify: `pipeline\tools\wclab.bat register`; `pipeline\tools\wclab.bat doctor` (D8)

### AC-4: Blind verdict and KC-02
- Given held-out rows 21–30 queued with `--candidates 1 --lora style-v3`
- When `wclab blind TA-03` and `wclab verdict TA-03` run with the owner's `verdict.csv`
- Then the result is recorded in `eval/TA-03/`; FAIL means KC-02 fires and is reported to the owner
- Verify: `verdict` output + links to the 10 generations (D6, D7, M-01)

### AC-5: Switch on pass
- Given PASS at AC-4
- When `local.toml` is set to `style-v3` and one kept `style-v3` design is exported as a master
- Then it is the new reference, `wclab regen` gives diff 0, and `regen.csv` has the `reference` row
- Verify: the `regen.csv` row; `type pipeline\config\local.toml` (D11)

## Files / components
- `pipeline/train/style-v3.toml`, `pipeline/train/dataset-v3.toml` — attempt 3 config
- `pipeline/registry/components.csv` — `style-v3` row
- `pipeline/config/local.toml` — `style_lora` (only on PASS)

## Behavior
<!-- optional -->

## Run specification
Entry point `pipeline\train\train.bat TA-03`, then `wclab blind TA-03` / `verdict TA-03`. Pinned: sd-scripts commit, SDXL SHA-256, training seed in `style-v3.toml`; held-out seeds from the CSV. Metric: M-01 ≥ 6/10.

## Out of scope
- A fourth attempt or another base model (excluded by KC-02 and ADR-0001).

## Verification
1. Check DoR R6 (`doctor` exits 0).
2. AC-1 → AC-5 in order (AC-5 only on PASS).
3. `git status` shows no LoRA in the repo. D17 grep is clean.

## Rollback
<!-- optional -->
