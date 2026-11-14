---
id: WI-039
type: work-item
status: draft
version: 0.2
depends_on: [WI-036, WI-038, WI-062, design, ADR-0001]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-03
traces: [R-002, R-003, R-014, NFR-008, NFR-009]
kind: new
execution: todo
risk_flags: []
files: [pipeline/workflows/w1.api.json, pipeline/workflows/w1.ui.json, pipeline/prompts/]
size: S
---

# WI-039: Build the W1 candidate workflow and run the first timed batch

## Goal
W1 generates candidates in the owner's style from a text prompt with `style-v1`. A timed 20-item queue meets NFR-008/NFR-009 with memory evidence, and the first real designs have run records and keep/reject marks.

## Context
- [design § W1 gen-candidate](../../03-design/design.md#w1-gen-candidate) — node chain, 848 × 1200, `batch_size 1`, `VAEDecodeTiled` with fixed tiles, the "20-item queue" reading (Q-044).
- [design § pipeline graph](../../03-design/design.md#pipeline-graph) — `*.api.json` + `*.ui.json`; `wf_version`; no `VAEDecode`/`VAEEncode`.
- [design § determinism rules](../../03-design/design.md#determinism-rules) — non-ancestral, non-SDE sampler; default CPU noise; no custom nodes.
- [WI-037](WI-037-wclab-queue-finalize.md) — titles `queue` patches, `wf_version` stripping, trigger prepended from the TA-01 manifest's `trigger`, held-out rows refused, sequential posting.
- [WI-038](WI-038-wclab-record-curate.md) and [WI-062](WI-062-wclab-curate.md) — `record`, `record --check`, `curate`.
- [design § verification strategy](../../03-design/design.md#verification-strategy) — NFR-008/NFR-009 row: timed 20-item queue, 0 failed runs, no OOM line.
- [backlog § planner conventions](../backlog.md#planner-conventions) — NFR-009 memory evidence (A-019).
- [quality § DoD](../quality.md#definition-of-done) — D5, D7, D10, D11, D12, D19.
- Planner decisions:
  - **Titles** in `w1.api.json`: `ckpt`, `style-lora`, `positive`, `negative`, `latent`, `sampler`, `vae-decode`, `save` (WI-040 copies all but `save` into W2a).
  - **Precondition (owner, before the session):** `pipeline/prompts/timing-20.csv` (1 row) and `first-batch.csv` (≥ 3 rows, one design each), written by the owner, without the trigger word and not equal to any held-out prompt (`queue` refuses those).
  - Sampler (allowed kinds only), scheduler, steps, cfg, LoRA strength and tile values are the executor's starting choice inside ≤ 60 s, tried on `timing-20.csv` only, recorded as `wf_version` 1. Held-out prompts are never used for this.
  - **Cold start:** one warm-up item (1 candidate of `timing-20.csv`) runs first and is reported but not counted; then the 20 counted items.
  - If WI-055 runs, this item waits for it.

## Acceptance criteria
### AC-1: Graph matches the design
- Given `w1.api.json`
- When it is inspected
- Then it has the design's node chain with the titles above, 848 × 1200, `batch_size` 1, a non-ancestral non-SDE sampler, `"wf_version": 1`, and no `VAEDecode`/`VAEEncode`
- Verify: `findstr /c:"\"VAEDecode\"" /c:"\"VAEEncode\"" pipeline\workflows\*.api.json` finds nothing; node list in the evidence (D11)

### AC-2: Timed 20-item queue with memory evidence
- Given ComfyUI running, `doctor` exit 0, the idle counter baseline and `typeperf` sampling as in the conventions
- When the warm-up runs, then `wclab queue pipeline\prompts\timing-20.csv --candidates 20` and `wclab record`
- Then all 20 have records, every `duration_s` ≤ 60, 0 records refused, no `out of memory` / `retrying with tiled` line from the first item's `log_offset` on, committed memory ≤ 64 GB, and shared GPU usage rises ≤ 0.5 GB over the baseline (else: NFR-009 not proven, stop and report)
- Verify: the 20 `duration_s`; `findstr /i /n /c:"out of memory" /c:"retrying with tiled" <log>` (no hit after the queue's first line); typeperf maxima vs baseline (NFR-008, NFR-009, D12)

### AC-3: Records and curation end to end
- Given `first-batch.csv` queued with the default 8 candidates and recorded
- When the owner moves the kept candidates to `keep/` and runs `wclab curate` per design
- Then every record passes `record --check`, names `style-v1` with its SHA-256 and register ID, and has a keep or reject mark; ≥ 3 candidates from different designs are kept (WI-040's inputs)
- Verify: `wclab record --check D-nnnn` per design; links to sample PNGs in the evidence (D5, D7, D10, D19)

## Files / components
- `pipeline/workflows/w1.api.json` — posted graph, `wf_version` 1
- `pipeline/workflows/w1.ui.json` — the same graph in UI format
- `pipeline/prompts/` — `timing-20.csv`, `first-batch.csv` (owner's text)

## Behavior
<!-- optional -->

## Run specification
`wclab queue pipeline\prompts\<file>.csv`, workflow `w1.api.json` (`wf_version` 1). Pinned: SDXL + `style-v1` SHA-256, env lock. Seeds allocated by `queue` and recorded. Metric: ≤ 60 s per candidate (warm), 0 OOM, no spill, 0 refused records.

## Out of scope
- W2a/W2b and A3 (WI-040). Held-out evaluation (WI-043).

## Verification
1. DoR R6: `wclab doctor` exits 0. 2. AC-1 grep; AC-2 timed run; AC-3 curation.
3. `git status` shows only text files under `pipeline/`. D17 grep is clean.

## Rollback
<!-- optional -->
