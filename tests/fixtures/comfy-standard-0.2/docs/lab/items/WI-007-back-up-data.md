---
id: WI-007
type: item
status: approved
version: 1.0
depends_on: [plan, WI-004, WI-006]
last_updated: 2026-11-14
type_profile: automation
traces: [Q-07, Q-03]
kind: new
execution: todo
risk_flags: []
files: [wcp/backup.py, wcp/cli.py, tests/test_backup.py]
size: M
hours: 4
---

# WI-007: Back up the data to the external drive

## Goal
`wcp backup <mount>` copies everything kept to the owner's external drive and re-checks every copy by its hash. A changed hand-edited file gets a new dated copy, a changed must-never-change file stops the backup, nothing on the drive is ever overwritten or deleted, and a trial target never counts as a clean backup.

## Context
- [plan § Data stored, backup and retention](../plan.md#data-stored-backup-and-retention): what is kept; `wcp backup <mount>`; the table of the three kinds of changed file (which files, what happens); the dated git bundle and the repository's hand-edited files; the trial rule; no drive mounted; when to run it.
- [plan § Decisions](../plan.md#decisions): D-08 (an external drive, unplugged between backups). Nothing is uploaded (C-01). Buying a drive needs the owner's explicit yes (C-04).
- [plan § Shared rules](../plan.md#shared-rules): rows Backup log (columns, clean backup, drive paths, `is_trial`), Data root and IDs, Create-only writes (`sha256`), Final version folder (`work/` is not backed up), Run log (an `approved` line marks a sealed version), Stop switch (Ctrl-C only), No image viewing.
- [assumptions](../assumptions.md#assumptions): A-035 (the owner's drive; owner answered "I don't know"), A-048 (what is copied; the prefix rule for append-only logs), A-062 (the kinds), A-063 (trial targets), A-066 (compare first, newest copy, repository layout on the drive, sealed-after-copy files).

## Acceptance criteria
### AC-1: Everything kept is copied, checked and logged
- Given a temporary data root, a temporary repository and a drive folder (tests replace `is_trial` with a stand-in)
- When `wcp backup <mount>` runs, once to the end and once stopped with Ctrl-C
- Then `<mount>/watercolor-backup/` mirrors the data root (except `.partial` files, `STOP` and `work/`) and holds a new dated git bundle and copies of the repository's hand-edited files (A-066). Every copy is re-hashed and matches. One Backup log line is appended in the data root and on the drive; apart from it, every data-root hash is unchanged. The stopped run leaves no `.partial` file on the drive and logs `stopped`.
- Verify: `~/.venvs/wcp/bin/python -m pytest tests/test_backup.py -k copy`

### AC-2: A changed hand-edited file gets a dated copy
- Given one backup done; then `picks.yaml` and `captions.csv` edited, a `touched-master.png` re-saved and its folder sealed by `wcp finish` after the backup, new outputs added, `runlog.jsonl` grown, and one settings file altered
- When the second backup runs, and then a third with nothing changed
- Then each edited file is saved as `<stem>.<YYYYMMDD-HHMM><ext>` beside the old copy, which stays unchanged, and new files are copied. `runlog.jsonl` is replaced only because its drive copy is an exact prefix. The settings file gets a dated copy listed as an unexpected change. The line counts the dated copies, `failures` is 0, the exit code is 0. The third run copies nothing.
- Verify: `pytest tests/test_backup.py -k dated`

### AC-3: A changed must-never-change file stops it
- Given one backup done; then, one at a time: `picks.yaml` edited and one scan altered; a raw master altered; an export altered in a version folder sealed before the backup
- When the next backup runs
- Then the edited picks are saved as a dated copy. The changed file is not copied, its drive copy stays untouched, the report names it, `failures` counts it, the line's status is `failed` and the exit code is non-zero. Every earlier drive copy is unchanged (Q-07 row of How it is checked).
- Verify: `pytest tests/test_backup.py -k stop`

### AC-4: Trial targets are marked, bad targets refused
- Given, one at a time: `--trial`, or a target under `/tmp`, inside the data root, inside the repository, under `/mnt/c`, or on the data root's filesystem; then a target that does not exist, cannot be written to, or has too little free space
- When `wcp backup <target>` runs
- Then the first group runs, logs `trial: true` and prints that this backup does not count as clean. The second group refuses before copying, names the reason, says that a backup needs the external drive plugged in and mounted, and exits non-zero.
- Verify: `pytest tests/test_backup.py -k trial`; `pytest tests/test_backup.py -k refuse`; on the PC, `wcp backup /tmp/wcp-trial` logs `trial: true`

### AC-5: A real backup on the owner's drive
- Given `wc-style-v1/` exists (WI-006) and a drive is mounted under `/mnt/` other than `/mnt/c`
- When `wcp backup <mount>` runs on it
- Then the scans, the manifest, the reference list, the training sets and `wc-style-v1/` are on the drive with matching hashes, and the line says `trial: false`, 0 failures, `complete`. If no drive is mounted, the build stops here and the owner is asked whether they have one (A-035); buying one needs their explicit yes (C-04). A trial run never meets this criterion.
- Verify: the run's output; the new line of `<mount>/watercolor-backup/backup-log.csv`

## Files
- `wcp/backup.py`: the comparison, copy, re-hash, the three kinds, dated copies, the prefix rule, `is_trial`, the git bundle, the log line
- `wcp/cli.py`: adds the `backup` subcommand (`<mount>`, `--trial`)
- `tests/test_backup.py`: tests with temporary folders standing in for the data root, the repository and the drive

## Behaviour
<!-- optional -->

## Run behaviour
The owner runs it after each training attempt and each finished set, with the drive plugged in. It compares every kept file with its newest copy on the drive before copying anything (A-066), copies bytes only and never opens an image. Re-runs are safe: unchanged files are skipped. Ctrl-C stops it between files. It never overwrites or deletes anything, on the drive or in the data root.

## Out of scope
- Restoring from the drive. Cloud backup (C-01). Pruning (WI-013). Buying a drive (C-04: the owner's explicit yes).

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_backup.py`: all pass.
2. `wcp backup /tmp/wcp-trial` logs `trial: true` and says it does not count.
3. `wcp backup <mount>` on the owner's drive (AC-5); show the last line of the drive's `backup-log.csv`.
4. `wcp doctor` exits 0.
