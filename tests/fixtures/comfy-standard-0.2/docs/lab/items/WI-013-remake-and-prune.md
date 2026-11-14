---
id: WI-013
type: item
status: draft
version: 0.2
depends_on: [plan, WI-007, WI-010, WI-011]
last_updated: 2026-11-14
type_profile: automation
traces: [Q-04, R-006, Q-07, Q-14, Q-03]
kind: new
execution: todo
risk_flags: [irreversible]
files: [wcp/remake.py, wcp/prune.py, wcp/cli.py, tests/test_remake.py, tests/test_prune.py]
size: M
hours: 6
---

# WI-013: Remake outputs and prune a finished set

## Goal
`wcp remake` re-makes saved candidates from their settings files and measures the difference, `wcp trace` follows a final back to its training list, and `wcp prune <set> --drive <mount>` deletes a finished set's unpicked candidates and in-between images only when the drive is mounted, a clean backup on it is newer than the set's last approval, each candidate's drive copy still matches, and the owner says `--yes`.

## Context
- [plan § Data stored, backup and retention](../plan.md#data-stored-backup-and-retention): the `wcp prune` paragraph: what it deletes, `--drive`, the drive's own log, the re-hash just before each deletion, `work/`; settings files stay.
- [plan § How it is checked](../plan.md#how-it-is-checked): rows Q-04 (≤ 1 level in 255 plus the owner's look; `--deterministic` if too large), Q-07 (trace 3 finals; prune safety), Q-14. [Done rules](../plan.md#done-rules): DONE-11, DONE-14.
- [plan § Run folders, versions and safe re-runs](../plan.md#run-folders-versions-and-safe-re-runs): IDs, create-only writes, sealed versions.
- [plan § Shared rules](../plan.md#shared-rules): rows Backup log (clean backup, drive paths, `is_trial`), Settings file, Run log, Run report, Picks file, Final version folder, Style version folder, ComfyUI calls, Candidate size, Stop switch, Forced faults (tests only), Create-only writes, No image viewing.
- [assumptions](../assumptions.md#assumptions): A-034 (difference threshold), A-048 (`work/` is not backed up), A-057 (prune conditions and record), A-058 (remake scope and refusals), A-063 (trial targets), A-064 (drive re-check; `work/`).
- Remake reuses the job code in `wcp/generate.py`; prune reuses `is_trial` from `wcp/backup.py` (WI-007).
- Owner's answer (Plan, 2026-11-14): "ok" to building this deleting item with its rollback plan. Deleting real files stays the owner's own `--yes`, default no.

## Acceptance criteria
### AC-1: Three remakes match
- Given 3 candidates from a real run, ComfyUI running at the pinned commits
- When `wcp remake <output-id> <output-id> <output-id>` runs
- Then `runs/remake-<YYYYMMDD-HHMM>-<n>/` holds the 3 images with settings files, a report and `compare.csv` (`output_id, mean_abs_diff, pass`), each difference ≤ 1 level in 255. The owner looks at the pairs side by side (DONE-11).
- Verify: the sample run; `compare.csv`; the owner's look noted in the evidence

### AC-2: Remake refuses what it cannot repeat and never overwrites
- Given, one at a time: a settings file failing `validate_settings`; a model hash, ComfyUI commit or add-on commit different from today's; a workflow at the recorded git commit whose hash differs from `workflow_sha256`
- When `wcp remake` runs
- Then it refuses before queueing and names the difference. A valid remake writes a new run folder only; the source run's hashes are unchanged (Q-03).
- Verify: `~/.venvs/wcp/bin/python -m pytest tests/test_remake.py`

### AC-3: Three finals trace back
- Given 3 approved finals
- When `wcp trace <final-id>` runs on each
- Then it prints the `approved` line (minutes, layered hash checked against the file), the raw master, `source_output_id` and its settings file, the run ID, the style version and its `training-list.csv`, and the character LoRA if any. A missing link exits non-zero and names it (Q-07, Q-14).
- Verify: `pytest tests/test_remake.py -k trace`; the 3 outputs on the PC, kept in the evidence

### AC-4: Prune refuses unless the drive and a clean backup prove it
- Given, one at a time: no `--drive`; a `<mount>` that does not exist, is a trial target or has no `watercolor-backup/backup-log.csv`; a drive log with only a trial line, a clean line for another mount, or a clean line older than the set's last `approved` line; a run without `picks.yaml`; a pick whose newest version is not sealed
- When `wcp prune <set> --drive <mount>` runs, with and without `--yes`
- Then it refuses before deleting anything and names why. On a ready set without `--yes`, it lists each file it would delete with its bytes and its drive-copy result, and deletes nothing.
- Verify: `pytest tests/test_prune.py -k refuse` (tests replace `is_trial` with a stand-in); on the PC, `wcp prune <set> --drive <mount>` without `--yes` only

### AC-5: Prune deletes only checked files and records them
- Given a ready set in a temporary data root and drive, the hashes of every other file, and two candidates whose drive copy was removed or altered after the backup
- When `wcp prune <set> --drive <mount> --yes` runs, then again, then once stopped with Ctrl-C
- Then each candidate's drive copy is re-hashed just before its deletion; the two without a matching copy are kept, named in the report, and the exit code is non-zero. Only unpicked candidates with a matching drive copy and `work/` images are gone (A-064). Every settings file, pick, master, layered file, export and drive file is unchanged; each sealed version stays read-only. `runs/<run-id>/prune-<k>.sha256` lists every deleted file in `sha256sum` format, the stopped run's included. The second run deletes nothing new. A pruned candidate still remakes (AC-1).
- Verify: `pytest tests/test_prune.py -k delete`

## Files
- `wcp/remake.py`: remake from settings files, the pin checks, `compare.csv`, and `trace`
- `wcp/prune.py`: the conditions, the drive-log read, the dry list, the per-file drive re-hash, the deletion (inside a sealed version it makes only `work/` writable, then read-only again, A-057), the record
- `wcp/cli.py`: adds `remake`, `trace` and `prune` (`<set>`, `--drive`, `--yes`)
- `tests/test_remake.py`, `tests/test_prune.py`: tests with a fake ComfyUI client and temporary data roots and drives

## Behaviour
<!-- optional -->

## Run behaviour
`remake` and `trace` are safe at any time: remake always writes a new run, trace only reads. `prune` is run by the owner after a set is approved and backed up to the real drive, with the drive still plugged in. Without `--yes` it only lists. It only reads the drive. Builders run `--yes` only on temporary data roots; on the real data, deletion is the owner's own action, default no. Ctrl-C stops prune between files.

## Out of scope
- Remaking masters or `work/` images: re-run `wcp enlarge` on the pick, which makes a new version (A-058). Adding `--deterministic` to `wcp comfy`: if AC-1 fails, log it in `deferred.md` for a change (it alters WI-003's fixed flags). A restore command.

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_remake.py tests/test_prune.py`: all pass.
2. On the PC: AC-1 on 3 candidates, `wcp trace` on 3 finals, `wcp prune <set> --drive <mount>` without `--yes`.
3. `wcp doctor` exits 0.

## Rollback
- Deleted candidates: each had a matching drive copy checked just before deletion. Plug in the drive, copy each path in `prune-<k>.sha256` from `<mount>/watercolor-backup/` back into the data root, then run `sha256sum -c` on the record from the data root. About 10 minutes per set. Or remake them from their settings files (AC-1).
- `work/` images are not on the drive (A-048). They come back only by re-enlarging the pick into a new version, at about the WI-010 pass time per pick.
- Code: revert this item's commit.
