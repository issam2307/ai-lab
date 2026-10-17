---
id: WI-040
type: work-item
status: draft
version: 0.2
depends_on: [WI-039, design, ADR-0004]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-03
traces: [R-004, R-006, NFR-008, NFR-009, NFR-018]
kind: new
execution: todo
risk_flags: []
files: [pipeline/workflows/w2a.api.json, pipeline/workflows/w2a.ui.json, pipeline/workflows/w2b.api.json, pipeline/workflows/w2b.ui.json]
size: S
---

# WI-040: Build the W2a/W2b A3 workflows

## Goal
A kept candidate becomes a 3508 × 4961 W2b image through W2a (hires) and two identical W2b runs, within ≤ 10 min and within memory, with its run record updated.

## Context
- [design § W2 final-a3](../../03-design/design.md#w2-final-a3) — W2a and W2b node chains, 1272 × 1800, `RealESRGAN_x4plus`, `ImageScale(3508×4961, lanczos, crop center)`.
- [design § determinism rules](../../03-design/design.md#determinism-rules) — fixed-tile `VAEEncodeTiled`/`VAEDecodeTiled`; non-ancestral, non-SDE samplers; W2b from a saved PNG after `/free`, run twice.
- [ADR-0004 § Decision](../../decisions/ADR-0004-a3-upscale-export.md#decision) — `d`, the 1.5 factor and tiles are frozen later by the experiment (WI-044).
- [WI-037](WI-037-wclab-queue-finalize.md) — what `finalize` copies into W2a and patches (`hires-sampler` seed, `save`, `load`); `finalize.json` with `a3_wall_s`.
- [WI-038](WI-038-wclab-record-curate.md) — W2 record update, per-run `duration_s`, `fallback_check`; output names from history.
- [design § verification strategy](../../03-design/design.md#verification-strategy) — NFR-008/NFR-009 (3 timed A3 runs) and NFR-018 (kill ComfyUI during W2a and W2b).
- [backlog § planner conventions](../backlog.md#planner-conventions) — NFR-009 memory evidence (A-019); W2 durations.
- [quality § DoD](../quality.md#definition-of-done) — D5, D7, D11, D12, D13.
- Planner decisions:
  - **W2a titles:** W1's `ckpt`, `style-lora`, `positive`, `negative`, `latent`, `sampler`, `vae-decode` (no W1 `SaveImage`: `vae-decode` feeds `upscale-by`), then `upscale-by`, `vae-encode`, `hires-sampler`, `hires-decode`, `save`. **W2b titles:** `load`, `upscale-model`, `upscale`, `resize`, `save`.
  - Starting `d`, tiles, and the hires sampler's sampler (allowed kinds only), scheduler, steps and cfg are the executor's choice, recorded as `wf_version` 1. `hires-sampler` seed = the candidate's (set by `finalize`).
  - **A3 time** = `a3_wall_s` in `finalize.json` (W2a post → W2b-repeat done, `/free` and copy included).
  - After a kill, ComfyUI is restarted and `finalize` re-run; it overwrites the incomplete `finalize.json`. Files left in `comfy-out/` are never recorded (names come from history) and are purged by `retention`.

## Acceptance criteria
### AC-1: Graphs match the design
- Given `w2a.api.json` and `w2b.api.json`
- When they are inspected
- Then W2a and W2b have the chains and titles above, W2a outputs 1272 × 1800 with one `SaveImage`, both have `"wf_version": 1` and no `VAEDecode`/`VAEEncode`
- Verify: the `findstr` grep from WI-039 finds nothing; node lists of both graphs in the evidence (D11)

### AC-2: First A3 end to end
- Given a kept candidate from WI-039
- When `wclab finalize D-nnnn-cnn` runs, then `wclab record D-nnnn`
- Then `final/` holds `…_w2a.png` (1272 × 1800) and `…_w2b.png` (3508 × 4961), and the record has three W2 workflow entries, `upscale` and `fallback_check` passed
- Verify: `wclab record --check D-nnnn`; image sizes in the evidence (D5, D7)

### AC-3: Three timed A3 runs with memory evidence
- Given 3 kept candidates from different designs, the idle counter baseline and `typeperf` sampling
- When each is finalized and recorded
- Then each `a3_wall_s` ≤ 600, no segment has an `out of memory` / `retrying with tiled` line, committed memory ≤ 64 GB, and shared GPU usage rises ≤ 0.5 GB over the baseline (else: NFR-009 not proven, stop and report)
- Verify: the three `a3_wall_s` values and per-run `duration_s`; typeperf maxima vs baseline (NFR-008, NFR-009, D12)

### AC-4: Kill tests
- Given a finalize in progress
- When ComfyUI is killed once during W2a and once during W2b, then restarted, and `record` runs before and after a normal `finalize` re-run
- Then the interrupted set gets no record update; after the re-run the record has W2 and `fallback_check` passed
- Verify: directory listing of `final/` + `record` output for each case (NFR-018, D13)

## Files / components
- `pipeline/workflows/w2a.api.json`, `pipeline/workflows/w2a.ui.json` — hires pass, `wf_version` 1
- `pipeline/workflows/w2b.api.json`, `pipeline/workflows/w2b.ui.json` — model upscale + Lanczos, `wf_version` 1

## Behavior
<!-- optional -->

## Run specification
`wclab finalize D-nnnn-cnn` with `w2a.api.json`, `w2b.api.json` (`wf_version` 1). Pinned: SDXL, `style-v1`, `RealESRGAN_x4plus.pth` SHA-256, env lock. Seed = the candidate's. Metric: ≤ 10 min per A3, 0 OOM, no spill, `fallback_check` passed.

## Out of scope
- Writing the master (WI-041). Tuning `d`, factor and tiles against KC-06 (WI-044).

## Verification
1. DoR R6: `wclab doctor` exits 0. 2. AC-1 grep, then AC-2, AC-3, AC-4 on the PC.
3. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
