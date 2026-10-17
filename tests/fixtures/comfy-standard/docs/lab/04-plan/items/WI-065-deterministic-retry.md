---
id: WI-065
type: work-item
status: draft
version: 0.1
depends_on: [WI-063, WI-042, WI-031, design, ADR-0002]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-04
traces: [R-007, NFR-006, NFR-007]
kind: modify
execution: todo
risk_flags: [wide-footprint]
files: [pipeline/config/launch-comfyui.bat, env.lock.json, pipeline/registry/components.csv, pipeline/RUNBOOK.md]
size: S
---

# WI-065: Retry KC-07 with --deterministic (contingent)

## Goal
**Contingent — delivered only if WI-063 records a diff ≠ 0 after the update.** ComfyUI runs with `--deterministic`, a new reference made under it re-generates pixel-identically after a restart and after the update, or KC-07 fires and the C-12 fallback is in force.

## Context
- [design § determinism rules](../../03-design/design.md#determinism-rules) — last bullet: retry once with `--deterministic` before the C-12 fallback; the flag changes the env lock, so a new reference image is needed; re-confirm the flag at the pinned release.
- [design § operability](../../03-design/design.md#operability) — update procedure.
- [WI-063](WI-063-comfyui-update-kc07.md) — the update method, the fresh-reference chain, `update.csv`, and its Rollback.
- [WI-042](WI-042-wclab-regen-kc07.md) — `regen --reason reference|restart|update`.
- [brief § constraints](../../02-definition/brief.md#constraints) — C-12: archived masters + run records if KC-07 fires.
- Planner decisions:
  - **Order:** (1) on the pre-update install (after WI-063's swap-back), confirm `--deterministic` in `ComfyUI\comfy\cli_args.py` at the pinned tag; (2) add it to the launch file's args; (3) `doctor --write-lock` and `doctor` exit 0; (4) fresh reference through WI-063's chain, `regen --reason reference`; (5) restart, `regen --reason restart`; (6) update again by fresh extract (the launch file carries the flag), lock, register row, `regen --reason update`.
  - Masters made before the flag stay archived (C-12); only the new reference is "in use" for the style LoRA.

## Acceptance criteria
### AC-1: Flag in place
- Given the pre-update install
- When the flag is confirmed and added
- Then the launch file and the new lock carry `--deterministic`, and `doctor` exits 0
- Verify: `findstr /n "deterministic" ComfyUI\comfy\cli_args.py`; `type pipeline\config\launch-comfyui.bat`; `doctor`, then `echo %ERRORLEVEL%` (D11, D18)

### AC-2: New reference, restart
- Given the flag
- When a fresh reference is made and the PC is restarted
- Then `regen --reason reference` and `--reason restart` both give diff 0
- Verify: the two `regen.csv` rows (NFR-006)

### AC-3: Update again
- Given AC-2
- When the update runs by fresh extract
- Then `regen --reason update` gives diff 0 and `update.csv` has a `kept` row; or diff ≠ 0 and the folders are swapped back
- Verify: `regen.csv` + `update.csv` rows (NFR-007)

### AC-4: Final KC-07 verdict
- Given AC-2 and AC-3
- When KC-07 is written up
- Then it states "pass after `--deterministic` retry", or "fired": the C-12 fallback is in force and the owner is told
- Verify: the KC-07 line in the evidence with links to the rows

## Files / components
- `pipeline/config/launch-comfyui.bat` — `--deterministic` added
- `env.lock.json` — new launch args
- `pipeline/registry/components.csv` — ComfyUI core row after the update
- `pipeline/RUNBOOK.md` — "Update procedure": the flag noted

## Behavior
- Current: ComfyUI launches without `--deterministic`; the reference failed after the update (WI-063).
- Expected: launches with it; a new reference; KC-07 re-judged.
- Unchanged: every other launch arg (127.0.0.1 only, no `--listen`, no `--enable-manager`); graphs and `wf_version`s.

## Run specification
The WI-063 procedure with the flag. Pinned: both locks, both `.7z` files. Metric: diff = 0 after restart and update.

## Out of scope
- Any other numerics change (driver pinning, other flags). Re-timing NFR-008 (reported only if the reference run is visibly slower).

## Verification
1. Owner approval of this item is recorded at readiness (`wide-footprint`). DoR R6.
2. AC-1 → AC-4 on the PC. D17 grep and `git diff --stat` are clean.

## Rollback
About 10 minutes. Swap folders as in WI-063's Rollback; remove `--deterministic` from the launch file; `git checkout` the previous `env.lock.json` and `components.csv`; `doctor` must exit 0. The earlier reference becomes current again.
