---
id: WI-056
type: work-item
status: draft
version: 0.1
depends_on: [WI-043, WI-036, design, ADR-0003]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-02
traces: [R-001, R-010, NFR-010]
kind: new
execution: todo
risk_flags: []
files: [pipeline/train/style-v2.toml, pipeline/train/dataset-v2.toml, pipeline/registry/components.csv, pipeline/config/local.toml]
size: S
---

# WI-056: Train and judge style attempt TA-02 (contingent)

## Goal
**Contingent — delivered only if TA-01 scored < 6/10 at WI-043.** Attempt TA-02 has been trained with one recorded config change and judged blind on held-out prompts 11–20. If it passes, `style-v2` is the shop LoRA with its own regen reference.

## Context
- [design § evaluation](../../03-design/design.md#evaluation) — attempt n uses prompts 10n−9…10n (here 11–20); ≥ 6/10; three attempts maximum.
- [ADR-0003 § Context](../../decisions/ADR-0003-lora-training-tool.md#context) — attempts differ only by a recorded config (config, manifest and captions).
- [design § training run](../../03-design/design.md#training-run) — the manifest fields; checkpoints every 25 %.
- [challenge § kill criteria](../../01-discovery/challenge.md#kill-criteria) — KC-02 by 2026-11-14.
- [WI-036](WI-036-train-style-ta01-local.md), [WI-043](WI-043-blind-review-kc02.md) — the TA-01 config, the `subset.txt` and `train.bat` flow, and the blind/verdict steps.
- [quality § DoD](../quality.md#definition-of-done) — D5, D6, D11, D15, D16.
- Planner decisions:
  - The change from TA-01 is chosen by the executor from the TA-01 verdict notes. It is written as the reason line of `subset.txt` and as a comment at the top of `style-v2.toml`.
  - If TA-02 passes, `local.toml` gets `style_lora = "style-v2"`.
  - If local training fails NFR-010, a cloud run follows WI-055's procedure under DoR R4, after an owner decision.

## Acceptance criteria
### AC-1: One recorded change
- Given `style-v1.toml` / `dataset-v1.toml`
- When `style-v2.toml` / `dataset-v2.toml` are written
- Then `git diff --no-index` between v1 and v2 shows only the stated change, and the reason is in `subset.txt`
- Verify: the diff output in the evidence

### AC-2: Manifest and training
- Given `pipeline\train\train.bat TA-02`
- When it runs overnight
- Then the manifest has 0 images outside `scans.sha256`, checkpoints were written at each 25 %, and training time is ≤ 8 h with no OOM, recorded in `training/TA-02/`
- Verify: the manifest + training log + time record (D15, D16, NFR-010)

### AC-3: Registered
- Given the trained `style-v2.safetensors`
- When it is placed in `<DATA>/models/loras/`
- Then its SHA-256 is in the manifest and in a register row, and `doctor` exits 0
- Verify: `pipeline\tools\wclab.bat register`; `pipeline\tools\wclab.bat doctor` (D8)

### AC-4: Blind verdict
- Given held-out rows 11–20 queued with `--candidates 1 --lora style-v2`
- When `wclab blind TA-02` runs, the owner fills `verdict.csv`, and `wclab verdict TA-02` runs
- Then the result is recorded in `eval/TA-02/`; FAIL triggers WI-057
- Verify: `verdict` output + links to the 10 generations (D6, D7, M-01)

### AC-5: Switch on pass
- Given PASS at AC-4
- When `local.toml` is set to `style-v2` and one kept `style-v2` design is exported as a master
- Then that master is the new reference, `wclab regen` gives diff 0, and `regen.csv` has the `reference` row
- Verify: the `regen.csv` row; `type pipeline\config\local.toml` (D11)

## Files / components
- `pipeline/train/style-v2.toml`, `pipeline/train/dataset-v2.toml` — attempt 2 config
- `pipeline/registry/components.csv` — `style-v2` row
- `pipeline/config/local.toml` — `style_lora` (only on PASS)

## Behavior
<!-- optional -->

## Run specification
Entry point `pipeline\train\train.bat TA-02`, then `wclab blind TA-02` / `verdict TA-02`. Pinned: sd-scripts commit, SDXL SHA-256, training seed in `style-v2.toml`; held-out seeds from the CSV. Metric: M-01 ≥ 6/10.

## Out of scope
- Attempt 3 (WI-057). Changing held-out prompts or tuning on them.

## Verification
1. Check DoR R6 (`doctor` exits 0).
2. AC-1 → AC-5 in order (AC-5 only on PASS).
3. `git status` shows no LoRA in the repo. D17 grep is clean.

## Rollback
<!-- optional -->
