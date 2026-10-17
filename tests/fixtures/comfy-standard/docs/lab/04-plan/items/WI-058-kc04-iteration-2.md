---
id: WI-058
type: work-item
status: draft
version: 0.1
depends_on: [WI-049, WI-053, WI-052, design, ADR-0007]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-06
traces: [R-012, NFR-010, NFR-006]
kind: new
execution: todo
risk_flags: [external-party]
files: [pipeline/train/char-v2.toml, pipeline/train/dataset-char-v2.toml, pipeline/registry/components.csv, pipeline/config/local.toml]
size: M
---

# WI-058: Run KC-04 iteration 2 for CH-01 (contingent)

## Goal
**Contingent — delivered only if KC-04 iteration 1 scored < 10/12 at WI-053.** The owner has re-curated the bootstrap picks, `char-CH-01-v2` has been trained, and the set has been regenerated and scored. That gives the final KC-04 result.

## Context
- [quality § DoR](../quality.md#definition-of-ready) — R2 (Stage 2 open), R3 (NFR-002 CR approved).
- [design § evaluation](../../03-design/design.md#evaluation) — M-05: one iteration = re-curate the bootstrap picks, retrain the character LoRA, regenerate the set; ≥ 10/12 within 2 iterations; if KC-04 fires, the character LoRA is not used.
- [challenge § kill criteria](../../01-discovery/challenge.md#kill-criteria) — KC-04 → drop character consistency and the publisher path (date moved to 2026-11-28, brief Supersedes; RISK-013 accepted).
- [WI-050](WI-050-character-bootstrap.md), [WI-051](WI-051-character-manifest.md), [WI-052](WI-052-character-training.md), [WI-053](WI-053-character-set-kc04.md) — the steps reused: `picks.csv`, `manifest --character`, `train.bat CH-01-TA-nn`, W3 queue and the `kc04.csv` scoring.
- [design § evaluation](../../03-design/design.md#evaluation) — M-08: a new LoRA combination needs its own regen reference.
- Planner decisions:
  - Iteration 2 is `CH-01-TA-02` → `char-CH-01-v2`. W3 is unchanged: `local.toml` `char_lora` selects the LoRA.
  - Changes from iteration 1 (picks, captions, config) are the owner's and executor's choice, recorded in `picks.csv` history and as a comment at the top of `char-v2.toml`.

## Acceptance criteria
### AC-1: Re-curated picks and manifest
- Given the iteration 1 scores
- When the owner revises `picks.csv` (10–20 kept bootstrap candidates) and `wclab manifest CH-01-TA-02 --character CH-01` runs
- Then the manifest is written and the owner reviews and accepts it
- Verify: the manifest + review line (D15 as amended)

### AC-2: Trained and registered
- Given `char-v2.toml` / `dataset-char-v2.toml`
- When `pipeline\train\train.bat CH-01-TA-02` runs overnight
- Then training time is ≤ 8 h with checkpoints at each 25 % and no OOM; `char-CH-01-v2` is in `<DATA>/models/loras/` with its SHA-256 in the manifest and the register; `doctor` exits 0
- Verify: training log + time record; `wclab register`; `wclab doctor` (D8, D16, NFR-010)

### AC-3: Set regenerated with a new reference
- Given `local.toml` `char_lora = "char-CH-01-v2"`
- When `CH-01-set.csv` is queued with `--workflow w3 --purpose publisher-set --character CH-01`, recorded and curated to 12 kept images
- Then every record names `char-CH-01-v2`; one kept image is the new reference, and `wclab regen` gives diff 0
- Verify: `wclab record --check`; the `regen.csv` row (D10, D11, NFR-006)

### AC-4: Final KC-04 result
- Given the 12 kept images
- When the owner scores them against the unchanged checklist
- Then `kc04.csv` has 12 rows for iteration 2: ≥ 10 means KC-04 passes; fewer means KC-04 fires, `char_lora` is set back to `""`, and the owner is told
- Verify: `kc04.csv` + links to the 12 images (D6, D7, M-05)

## Files / components
- `pipeline/train/char-v2.toml`, `pipeline/train/dataset-char-v2.toml` — iteration 2 config
- `pipeline/registry/components.csv` — `char-CH-01-v2` row
- `pipeline/config/local.toml` — `char_lora`

## Behavior
<!-- optional -->

## Run specification
Entry points `wclab manifest CH-01-TA-02 --character CH-01`, `pipeline\train\train.bat CH-01-TA-02`, `wclab queue pipeline\prompts\CH-01-set.csv --workflow w3 --purpose publisher-set --character CH-01`. Pinned: sd-scripts commit, SDXL, style LoRA, `char-CH-01-v2` SHA-256, env lock. Metric: M-05 ≥ 10/12.

## Out of scope
- A third iteration (KC-04 allows 2). Publisher export and delivery (WI-054 waits for this item when it runs).

## Verification
1. Check DoR R2, R3 and R6.
2. AC-1 → AC-4 in order.
3. `git status` shows no LoRA or image in the repo. D17 grep is clean.

## Rollback
<!-- optional -->
Set `char_lora` back to `char-CH-01-v1` (or `""` if KC-04 fires) and delete `char-CH-01-v2` with its register row (minutes). Nothing is delivered in this item.
