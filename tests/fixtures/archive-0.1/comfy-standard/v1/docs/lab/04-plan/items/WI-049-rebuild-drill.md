---
id: WI-049
type: work-item
status: draft
version: 0.2
depends_on: [WI-035, WI-061, WI-042, WI-047, design, ADR-0002, ADR-0003]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-04
traces: [NFR-020, NFR-015, NFR-006]
kind: new
execution: todo
risk_flags: [irreversible, wide-footprint]
files: [pipeline/RUNBOOK.md]
size: M
---

# WI-049: Run the rebuild drill from the USB drive

## Goal
The pipeline has been rebuilt on a fresh Windows 11 install on a second partition of the existing disk, offline, from the USB drive alone, in ≤ 4 h, and it reproduces every reference image pixel-identically. This opens Stage 2 under NFR-020 (Q-053). The working install is never touched.

## Context
- [design § operability](../../03-design/design.md#operability) — "Restore and rebuild need only the drive": Git for Windows from `env/` → clone the latest bundle → extract the archived `.7z` → Python 3.10 + offline wheels → restore `<DATA>` → `regen`.
- [design § verification strategy](../../03-design/design.md#verification-strategy) — NFR-014/015/020 row: ≤ 4 h before Stage 2, no GitHub or internet downloads.
- [design § storage layout](../../03-design/design.md#storage-layout) — what the drive must hold.
- [ADR-0003 § Consequences](../../decisions/ADR-0003-lora-training-tool.md#consequences) — offline venv from `<DATA>/env` wheels.
- [backlog § planning decisions](../backlog.md#planning-decisions) — Q-053 (Stage 2 waits), Q-056 (one PC, no spare SSD), Q-059 (second partition, ~2 TB free, NFR-020 as approved).
- [backlog § assumptions](../backlog.md#assumptions-added-in-planning) — A-021 (install media need a separate ≥ 8 GB USB stick).
- [quality § DoD](../quality.md#definition-of-done) — D11.
- Planner decisions:
  - **Drill machine (Q-059):** shrink `C:` in Disk Management by at least the size of `E:\wclab-backup` + 100 GB; create a new partition there; install Windows 11 on it from a separate ≥ 8 GB USB install stick (never the backup drive). Setup may be online (OOBE); disconnect right after OOBE. Activation is not needed.
  - **Precondition:** if `manage-bde -status C:` shows BitLocker on, the owner has the recovery key at hand before the shrink.
  - **Isolation in the drill OS:** remove the drive letter of the working partition (Disk Management → Change Drive Letter → Remove) so only the USB drive is a source; give the USB drive the letter `E:`. The design's `C:\wclab\…` paths then lie on the drill partition.
  - **Driver:** the archived NVIDIA installer with "clean installation" replaces any driver Windows installed during OOBE.
  - **Timing:** start = first RUNBOOK "Rebuild" step with all adapters disabled; end = last `regen`. Rows in `<DATA>/logs/time.csv` with kind `ops`, item `WI-049`.

## Acceptance criteria
### AC-1: Fresh backup, complete drive
- Given `wclab backup E:\` run ≤ 1 day before the partition shrink
- When the drive is inspected
- Then it holds the portable `.7z`, the NVIDIA driver, Python 3.10 and Git for Windows installers, the sd-scripts wheels (torch included), `models/`, `scans/`, records, masters and a verified bundle
- Verify: `dir /s` summary of `E:\wclab-backup` + the last `backup.csv` row and its date

### AC-2: Drill partition ready, working install unchanged
- Given AC-1
- When `C:` is shrunk, the partition created and Windows 11 installed on it
- Then the boot menu offers both installs, and on the working install `wclab doctor` still exits 0
- Verify: Disk Management screenshot; `bcdedit /enum` output; `doctor`, then `echo %ERRORLEVEL%` on the working install

### AC-3: Offline rebuild in ≤ 4 h
- Given the drill OS with every network adapter disabled
- When the owner follows only the RUNBOOK "Restore" / "Rebuild" steps
- Then ComfyUI, the sd-scripts venv and `<DATA>` are back with no download, and start → end is ≤ 4 h
- Verify: `ipconfig /all` and `powershell Get-NetAdapter` saved at start and at end, both showing every adapter disabled; the two `time.csv` rows (NFR-020)

### AC-4: Environment matches, references reproduced
- Given the rebuilt install
- When `wclab doctor` and `wclab regen D-nnnn-cnn --reason restart` on every reference in use run
- Then `doctor` exits 0 against the cloned lock (both sections) and every diff is 0
- Verify: `doctor`, then `echo %ERRORLEVEL%`; the `regen.csv` rows (NFR-006, D11)

### AC-5: RUNBOOK corrected, result reported
- Given every deviation, missing file or unclear step met during the drill
- When the RUNBOOK is updated on the working install
- Then each is fixed (or listed in `deferred.md` if it needs code), and the drill is reported to the owner as passed or failed
- Verify: `git diff pipeline/RUNBOOK.md`; the anchor test passes

## Files / components
- `pipeline/RUNBOOK.md` — "Restore" / "Rebuild" fixes, "Drill partition" (shrink, install, isolation, removal)

## Behavior
<!-- optional -->

## Run specification
RUNBOOK "Rebuild", then `wclab doctor` and `wclab regen`. Input: the USB drive only. Pinned: everything in the cloned lock. Metric: ≤ 4 h and diff = 0. AC-1, AC-2 can run on an earlier evening; AC-3, AC-4 in one sitting.

## Out of scope
- Code changes found in the drill (to `deferred.md`). Stage 2 work (WI-050 onwards).

## Verification
1. Owner approval of this item is recorded at readiness (`irreversible`, `wide-footprint`).
2. AC-1, AC-2; then AC-3 → AC-4 timed; AC-5 after. `pipeline\tools\wclab.bat test` passes on the rebuilt install.

## Rollback
Before anything: a fresh backup ≤ 1 day old exists before the partition shrink (AC-1); the working install's files are never touched. To undo: boot the working install; delete the drill partition in Disk Management; `bcdedit /enum`, then `bcdedit /delete {<drill entry id>}`; extend `C:` into the freed space. If the shrink or the install damages anything on `C:`, restore from that backup and the latest bundle.
