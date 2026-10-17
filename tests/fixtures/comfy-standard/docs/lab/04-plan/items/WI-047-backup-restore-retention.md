---
id: WI-047
type: work-item
status: draft
version: 0.2
depends_on: [WI-041, WI-046, design]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-04
traces: [NFR-015, NFR-014, NFR-023, R-008]
kind: new
execution: todo
risk_flags: [irreversible]
files: [pipeline/tools/wclab/backup.py, pipeline/tools/tests/test_backup.py, pipeline/RUNBOOK.md]
size: M
---

# WI-047: Build backup and retention, and pass the restore test

## Goal
`wclab backup E:\` copies `<DATA>` (minus what the design does not back up) and a verified git bundle to the USB drive after a clean secrets scan, `wclab retention` purges only what NFR-014 allows, and one restore from the drive alone has succeeded before the first listing.

## Context
- [design § operability](../../03-design/design.md#operability) — "Backup": `scan-secrets` → `robocopy` without purge to `E:\wclab-backup\data` → `git bundle create … --all` + `git bundle verify` (last 8 kept) → log line.
- [design § storage layout](../../03-design/design.md#storage-layout) — "Backed up" and "Retention" columns per folder.
- [design § master export](../../03-design/design.md#master-export) — `.tmp` files are deleted by `retention`.
- [design § verification strategy](../../03-design/design.md#verification-strategy) — restore test from the drive alone: 1 master + record, and a clone of the latest bundle whose register and env-lock hashes match the backup log.
- [nfr § requirements](../../02-definition/nfr.md#requirements) — NFR-014, NFR-015 ≤ 7 days.
- [WI-046](WI-046-scan-secrets-pre-push.md) — `scan-secrets --data --repo`. [WI-062](WI-062-wclab-curate.md) — `review_date` on rejects.
- [backlog § assumptions](../backlog.md#assumptions-added-in-planning) — A-025 (robocopy exit codes).
- Planner decisions:
  - **Copy rule:** `robocopy <DATA> E:\wclab-backup\data /E /XD comfy-out comfy-in cache candidates out resume-test` (no `/PURGE`, no `/MIR`); then `backup.py` copies every `designs/*/candidates/*.run.json` itself (records yes, candidate PNGs no). `training/*/out/` and `resume-test/` hold checkpoints; the final LoRA is backed up from `models/loras/`. Robocopy exit ≥ 8 = failure: stop before the bundle, log the row with the code (A-025).
  - **Log:** `<DATA>/logs/backup.csv`: `date,target,robocopy_exit,bundle,bundle_sha256,head,components_sha256,envlock_sha256,restore_test`. As the last step, `backup.csv` itself is copied to `E:\wclab-backup\data\logs\`, so the drive holds the row just written.
  - **Restore test:** `wclab backup E:\ --restore-test D-nnnn-cnn` restores from the drive only: copies that design's master + record to `%TEMP%\wclab-restore-<date>`, clones the latest bundle there, compares the restored master's SHA-256 with the restored record's `master.sha256`, the record's SHA-256 with the PC original's, and the clone's `components.csv` / `env.lock.json` SHA-256 with the drive's last `backup.csv` row, and appends a row with `restore_test` = `pass` or `fail <field>`.
  - **Retention clocks:** reject PNG in `candidates/` — 90 days after its record's `review_date` with `keep: reject`; `keep: null` never deleted; `comfy-out/`, `comfy-in/` leftovers and `*.tmp` — 90 days after file mtime; console logs — 90 days after the date in the name. Records, `keep/`, `final/`, `master/` never. `retention --dry-run` lists and deletes nothing.
  - RUNBOOK "Monthly routine": retention, the electricity row in `cost.csv`, the 3-record spot check, the storage review.

## Acceptance criteria
### AC-1: Backup sequence (unittest)
- Given a fixture data root (with `env/`, `models/`, records, candidate PNGs, checkpoints, `comfy-out/`) and repo; then a planted token; then a fake robocopy exit 8
- When `backup <target>` runs each time
- Then the first scans, copies `env/`, `models/`, records and masters but no candidate PNG, checkpoint or `comfy-*` file, bundles + verifies, keeps ≤ 8 bundles, writes a full row and copies `backup.csv` to the target; the second stops before copying; the third stops before the bundle with the code logged
- Verify: `pipeline\tools\wclab.bat test test_backup` (NFR-015, NFR-023)

### AC-2: Retention keeps what NFR-014 keeps (unittest)
- Given rejects, `keep: null` candidates, kept, `final/`, `master/`, `.tmp`, `comfy-out/` and `comfy-in/` leftovers and console logs, each at 89 and 91 days on its clock
- When `retention --dry-run`, then `retention` runs
- Then only the 91-day reject PNGs, leftovers, `.tmp` files and console logs are deleted; every record, `keep: null` PNG and kept/final/master file stays; `--dry-run` deletes nothing
- Verify: `pipeline\tools\wclab.bat test test_backup` (NFR-014)

### AC-3: First real backup
- Given the USB drive at `E:\`
- When `wclab backup E:\` runs
- Then `backup.csv` has today's row (also on the drive), `git bundle verify` passed, and the scan found 0 hits
- Verify: the row on both sides + command output (NFR-015)

### AC-4: Restore test from the drive alone
- Given AC-3
- When `wclab backup E:\ --restore-test <WI-041 candidate>` runs
- Then the row says `restore_test=pass`
- Verify: the row and the compared hashes in the evidence. This unblocks the first live listing (wave note)

## Files / components
- `pipeline/tools/wclab/backup.py` — `backup`, `--restore-test`, `retention`
- `pipeline/tools/tests/test_backup.py` — AC-1, AC-2
- `pipeline/RUNBOOK.md` — "Weekly backup", "Restore", "Monthly routine"

## Behavior
<!-- optional -->

## Run specification
`wclab backup E:\ [--restore-test D-nnnn-cnn]`, `wclab retention [--dry-run]`. Embedded Python, stdlib; calls `robocopy`, `git`, `scan-secrets`. Metric: backup ≤ 7 days old, restore hashes equal.

## Out of scope
- The rebuild drill (WI-049). Pruning `<DATA>/env` versions (manual, design § storage layout).

## Verification
1. Owner approval of this item is recorded at readiness (`irreversible`).
2. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9).
3. AC-3, AC-4 on the PC; `retention --dry-run` reviewed by the owner before the first real run. D17 grep and `git diff --stat` are clean.

## Rollback
`backup` never deletes from the source and never purges the target; remove the last bundle or row if needed. Files deleted by `retention` are gone (reject PNGs are not backed up, by design): the first run is a `--dry-run` reviewed by the owner, and AC-2 proves no record, unreviewed or kept file is touched.
