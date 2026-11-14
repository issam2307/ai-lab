---
id: WI-055
type: work-item
status: draft
version: 0.1
depends_on: [WI-036, design, ADR-0006, ADR-0003]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-02
traces: [NFR-021, NFR-022, NFR-010, R-001]
kind: new
execution: todo
risk_flags: [money, external-party]
files: [pipeline/registry/components.csv, pipeline/registry/licenses/]
size: S
---

# WI-055: Run TA-01 on RunPod after the local failure (contingent)

## Goal
**Contingent — delivered only if WI-036 records a local NFR-010 failure.** TA-01 has been trained on RunPod Secure Cloud under the prepaid cap. The pod and the uploaded data are deleted, and `style-v1` is registered with its manifest.

## Context
- [quality § DoR](../quality.md#definition-of-ready) — R4: the local failure is recorded in `training/TA-01/` and the billing settings are checked (auto-pay off, balance ≤ €50 − the month's other spend).
- [ADR-0006 § Decision](../../decisions/ADR-0006-cloud-training-host.md#decision) — the 7-step run procedure: manual top-up by an ordinary card (never a prepaid card), billing screenshot, a pod with **no network volume**, upload via the web interface (no API key), the same sd-scripts commit and config, checkpoint downloads, terminate + empty pod list screenshot, euro cost + pod-up time logged.
- [ADR-0006 § Consequences](../../decisions/ADR-0006-cloud-training-host.md#consequences) — top-up covers estimate × 1.5 within the cap; `cost.csv` in euros as charged; RunPod terms snapshot in the register.
- [design § compute budget](../../03-design/design.md#compute-budget) — $0.89/h Secure Cloud RTX 4090; a run is costed by pod-up time.
- [design § security](../../03-design/design.md#security) — only the manifest subset + captions are uploaded; deletion screenshot in `training/TA-01/`.
- [WI-036](WI-036-train-style-ta01-local.md) — the attempt config and manifest to reuse.
- Planner decisions:
  - On the pod, only path keys of `style-v1.toml` / `dataset-v1.toml` change. That diff is saved in `training/TA-01/`.
  - Costs go to `<DATA>/logs/cost.csv` (`date,month,item,eur,note`; created here if WI-044 has not run yet).

## Acceptance criteria
### AC-1: Preconditions and cap
- Given the recorded local failure and the month's `cost.csv` entries
- When the owner tops up by hand with an ordinary card
- Then the top-up is ≤ €50 − the month's other spend and ≥ the estimate × 1.5, and a billing-settings screenshot shows auto-pay off
- Verify: screenshot + `cost.csv` month sum in `training/TA-01/` (NFR-022)

### AC-2: Pod set up as decided
- Given a Secure Cloud RTX 4090 pod with no network volume
- When the subset, captions and configs are uploaded through the web interface
- Then `git -C sd-scripts rev-parse HEAD` on the pod equals the env-lock commit, the config diff touches only paths, and no API key exists in the account
- Verify: pod terminal output + config diff in `training/TA-01/` (NFR-023)

### AC-3: Trained with checkpoints, pod deleted
- Given the run
- When each 25 % checkpoint appears, and the run ends
- Then each checkpoint is downloaded; the LoRA and logs are downloaded; the pod is terminated and the empty pod list is captured
- Verify: the checkpoint files + screenshot in `training/TA-01/` (NFR-018, NFR-021)

### AC-4: Cost and registration
- Given the downloaded `style-v1.safetensors`
- When it is placed in `<DATA>/models/loras/` and `wclab manifest TA-01 --lora` runs
- Then the euro charge (≤ €30) and the pod-up time are logged, the LoRA SHA-256 is in the manifest and the register, the RunPod terms snapshot has a `service` row, and `doctor` exits 0
- Verify: `cost.csv` row; `pipeline\tools\wclab.bat register`; `pipeline\tools\wclab.bat doctor` (NFR-010, D8, D16)

## Files / components
- `pipeline/registry/components.csv` — `style-v1` row (cloud-trained) + RunPod `service` row
- `pipeline/registry/licenses/` — RunPod terms snapshot
- Data (not in git): `<DATA>/training/TA-01/` cloud records; `<DATA>/logs/cost.csv`

## Behavior
<!-- optional -->

## Run specification
Same sd-scripts commit and `style-v1` configs as WI-036 (paths only differ), on RunPod Secure Cloud RTX 4090. Seed as in `style-v1.toml`. Inputs: the TA-01 manifest subset + captions. Metric: cost ≤ €30, month ≤ €50, pod and data deleted.

## Out of scope
- Any other cloud attempt (it needs its own trigger and item). Community Cloud (rejected, ADR-0006).

## Verification
1. Check DoR R4. Then AC-1 → AC-4 in order; do not deploy before AC-1.
2. `git status` shows no LoRA in the repo. D17 grep is clean.

## Rollback
<!-- optional -->
Terminate the pod at once from the console (seconds). Without a network volume its disk is deleted (ADR-0006). Money spent is not recoverable; the prepaid cap bounds it. If the LoRA is unusable, delete it and its register row.
