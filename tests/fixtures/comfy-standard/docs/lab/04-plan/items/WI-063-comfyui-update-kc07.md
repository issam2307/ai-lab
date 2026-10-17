---
id: WI-063
type: work-item
status: draft
version: 0.1
depends_on: [WI-042, WI-033, design, ADR-0002]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-04
traces: [R-007, NFR-006, NFR-007]
kind: new
execution: todo
risk_flags: [wide-footprint]
files: [env.lock.json, pipeline/registry/components.csv, pipeline/RUNBOOK.md]
size: S
---

# WI-063: Update ComfyUI through the update procedure and judge KC-07

## Goal
ComfyUI has been updated to a newer stable release by a fresh extract through the recorded update procedure, the reference re-generates pixel-identically on it (or the folders were swapped back), and the KC-07 verdict is written.

## Context
- [design § operability](../../03-design/design.md#operability) — update procedure: backup → `ComfyUI_portable_prev` → update → new lock → `regen` → diff 0 keep / ≠ 0 swap back, log, KC-07 note.
- [design § verification strategy](../../03-design/design.md#verification-strategy) — if no newer release appears before 2026-11-07, install the previous stable release first, then update to the current one.
- [ADR-0002 § Consequences](../../decisions/ADR-0002-comfyui-runtime.md#consequences) — rollback = swap in `ComfyUI_portable_prev`; the `.7z` is the rebuild source.
- [brief § constraints](../../02-definition/brief.md#constraints) — C-12 fallback if KC-07 fires.
- [WI-031](WI-031-install-comfyui-runtime.md) — extraction, shipped node list in `<DATA>/env/<tag>-custom_nodes.txt`. [WI-033](WI-033-wclab-doctor-env-lock.md) — `doctor --write-lock --tag --commit`.
- [WI-042](WI-042-wclab-regen-kc07.md) — `regen --reason reference|update`; the restart result.
- Planner decisions:
  - **Update method:** fresh extract of the newer stable tag's `.7z` (downloaded, hashed, archived in `<DATA>/env`). `C:\wclab\ComfyUI_portable` is renamed `ComfyUI_portable_prev`; the new `.7z` is extracted to `C:\wclab\ComfyUI_portable`; the shipped node list is saved; `doctor --write-lock`; the ComfyUI core register row gets the new tag, commit and `.7z` name; `doctor` exits 0; then `regen --reason update`.
  - **Backup step:** until `wclab backup` exists (WI-047), a manual copy of `<DATA>\designs`, `<DATA>\models`, `<DATA>\logs` and a commit of `env.lock.json` to the USB drive.
  - **No newer stable tag at run time:** (1) rename the current install to `ComfyUI_portable_cur`, extract the previous stable tag to `ComfyUI_portable`, lock + register row; (2) make a fresh reference on it through the normal chain: one row of `first-batch.csv` with a fixed seed, 1 candidate → `record` → `curate` (keep) → `finalize` → `record` → `export` → `regen --reason reference`; (3) update from it to the current tag: rename it to `_prev`, `_cur` back to `ComfyUI_portable`, lock, register row, `regen --reason update` on the fresh reference.
  - **`<DATA>/logs/update.csv`:** `date,from_tag,to_tag,from_envlock_sha256,to_envlock_sha256,reference,result,action(kept|swapped-back)`.
  - **Diff ≠ 0:** swap back (Rollback), log `swapped-back`, and trigger WI-065 (the `--deterministic` retry) before any C-12 verdict.

## Acceptance criteria
### AC-1: Updated by the procedure
- Given a newer stable tag (or the downgrade path above)
- When the procedure runs
- Then `ComfyUI_portable_prev` holds the previous install, the new lock and register row name the new tag, and `doctor` exits 0
- Verify: `type env.lock.json`; `pipeline\tools\wclab.bat register`; `pipeline\tools\wclab.bat doctor`, then `echo %ERRORLEVEL%` (NFR-007, D8)

### AC-2: Reference after the update
- Given the reference (WI-042's, or the fresh one from the downgrade path)
- When `regen --reason update` runs
- Then every diff is 0 and `update.csv` has a `kept` row; or diff ≠ 0, the folders are swapped back and the row says `swapped-back`
- Verify: `regen.csv` + `update.csv` rows (NFR-006, D11)

### AC-3: KC-07 verdict
- Given WI-042 AC-3 and AC-2 here
- When the KC-07 check is written up
- Then it states pass (both diffs 0), or "retry pending" with WI-065 triggered; the date is stated against 2026-11-07
- Verify: the KC-07 line in the evidence with links to the `regen.csv` rows

## Files / components
- `env.lock.json` — rewritten for the new tag
- `pipeline/registry/components.csv` — ComfyUI core row
- `pipeline/RUNBOOK.md` — "Update procedure": fresh-extract steps and the downgrade path

## Behavior
<!-- optional -->

## Run specification
Update procedure as above; `wclab regen … --reason update`. Pinned: the lock before and after, both `.7z` files in `<DATA>/env`. Metric: pixel diff = 0 on the reference.

## Out of scope
- The `--deterministic` retry (WI-065). Driver updates (same procedure, not needed for KC-07).

## Verification
1. Owner approval of this item is recorded at readiness (`wide-footprint`). DoR R6: `doctor` exits 0.
2. AC-1 → AC-3 on the PC. D17 grep and `git diff --stat` are clean.

## Rollback
About 10 minutes. Stop ComfyUI. Rename `C:\wclab\ComfyUI_portable` → `…_failed`, `ComfyUI_portable_prev` → `ComfyUI_portable`. In the downgrade path `_prev` is the previous-tag install: rename `_cur` (the original install) to `ComfyUI_portable` instead. `git checkout` the previous `env.lock.json` and `components.csv`. `doctor` must exit 0.
