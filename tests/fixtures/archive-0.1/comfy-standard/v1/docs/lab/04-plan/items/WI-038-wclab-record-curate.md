---
id: WI-038
type: work-item
status: draft
version: 0.2
depends_on: [WI-037, WI-033, design, ADR-0005, ADR-0004]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-03
traces: [R-006, R-013, NFR-005, NFR-013, NFR-018]
kind: new
execution: todo
risk_flags: []
files: [pipeline/tools/wclab/record.py, pipeline/tools/tests/test_record.py, pipeline/schema/run-record.md, pipeline/RUNBOOK.md]
size: M
---

# WI-038: Build wclab record

## Goal
Every finished W1/W3 output and every finished W2 set that passes the checks gets a complete, schema-valid run record and is moved into its design folder under a clean name; anything else gets no record. Curation is WI-062.

## Context
- [design § run record](../../03-design/design.md#run-record) — every field, `custom_nodes: []` in Stage 1, temp + rename; the PNG metadata is not the record.
- [design § master export](../../03-design/design.md#master-export) — last paragraph: full decode; embedded prompt = the queued one.
- [design § determinism rules](../../03-design/design.md#determinism-rules) — rules 1–3.
- [design § storage layout](../../03-design/design.md#storage-layout) — `comfy-out/` → `designs/D-nnnn/{candidates,keep,final}/`.
- [WI-037](WI-037-wclab-queue-finalize.md) — `queue.json` and `finalize.json` fields, save prefixes, `log_file` / `log_offset`.
- [WI-033](WI-033-wclab-doctor-env-lock.md) — `check_registered()` and the hash cache.
- [brief § constraints](../../02-definition/brief.md#constraints) — C-11 label text.
- [backlog § planner conventions](../backlog.md#planner-conventions) — pixel-hash rule, W2 durations, log segments (Q-060), A-017.
- Planner decisions:
  - **Inputs:** only the saved `queue.json` / `finalize.json` (never a live `/history` call). The output file is the name in the saved history entry's `outputs` (so a later `_00002_` wins over an old `_00001_`; other files with the prefix are leftovers for `retention`).
  - **Segment** for a run: in its `log_file`, from the first "got prompt" at or after `log_offset` to the next "got prompt" or the end of file; refused on `out of memory` or `retrying with tiled` (case-insensitive).
  - **`duration_s`** = `execution_success` − `execution_start` timestamps in the saved entry (A-017). The record's top-level `duration_s` is the W1/W3 run; each `workflow.w2a|w2b|w2b_repeat` entry carries its own `duration_s`; `upscale.a3_wall_s` comes from `finalize.json`.
  - **`pixel_sha256(path)`** (shared): full Pillow decode; refuse any mode but 8-bit `RGB`; SHA-256 of `b"RGB <w>x<h>\n"` + `tobytes()`. Imported by `export`, `regen`.
  - **W1/W3:** `record D-nnnn` writes `candidates/D-nnnn-cnn.run.json` and moves the PNG to `candidates/D-nnnn-cnn.png`; `workflow.w1` (or `w3`) = {file, sha256 of the workflow file, wf_version, graph (posted), prompt_id, duration_s}; `purpose`, `character`, `heldout` from `queue.json`; `env` = the lock content + its SHA-256; `disclosure.label_text` = the C-11 text when `purpose: shop`.
  - **W2:** for each `keep/*.finalize.json` with three finished runs and no W2 in the record: check all three; if W2b and W2b-repeat pixel hashes are equal, add the three workflow entries, `upscale`, `fallback_check {log_scan, w2b_repeat, pixel_sha256}`, move `…_w2a.png` / `…_w2b.png` to `final/` and delete the repeat file; otherwise leave the record and files and print `Recovery:` (re-run `finalize`).
  - Unfinished items (no history entry) are skipped and counted as "n pending".
  - **`record --check <path|D-nnnn>`** checks against `pipeline/schema/run-record.md`.

## Acceptance criteria
### AC-1: Complete W1 record
- Given a fixture PNG whose embedded prompt equals the posted graph, a clean segment and a saved history entry
- When `record D-0001` runs
- Then `candidates/D-0001-c01.run.json` has every design field (models with SHA-256 + register ID, `custom_nodes: []`, `env`, `duration_s`, C-11 `disclosure.label_text`) and passes `record --check`; the PNG is `candidates/D-0001-c01.png`
- Verify: `pipeline\tools\wclab.bat test test_record` (D10, NFR-005, D19)

### AC-2: Refusals leave no record
- Given in turn: a truncated PNG, an embedded prompt ≠ posted, a `VAEDecode` node, an OOM line in its own segment, an unregistered model file
- When `record` runs
- Then no record is written, the file stays in `comfy-out/`, a `Recovery:` line is printed; an OOM line in the neighbouring segment does not refuse this run
- Verify: `pipeline\tools\wclab.bat test test_record` (NFR-018, R-009)

### AC-3: W2 update and repeat check
- Given identical W2a/W2b/W2b-repeat fixtures with a `finalize.json`, and a set differing by one pixel
- When `record` runs
- Then the first updates the kept record (three workflow entries with `duration_s`, `upscale.a3_wall_s`, `fallback_check` passed) and moves the files; the second changes nothing and prints a re-run instruction
- Verify: `pipeline\tools\wclab.bat test test_record`

### AC-4: Interrupted write
- Given a failure injected between temp write and rename
- When `record` runs
- Then no `.run.json` exists under its final name (or the previous one is intact), and a re-run succeeds
- Verify: `pipeline\tools\wclab.bat test test_record` (D13)

### AC-5: Names and pending items
- Given a history entry naming `D-0001-c02_00002_.png` beside an older `_00001_`, and one item without history
- When `record D-0001` runs
- Then `_00002_` becomes `D-0001-c02.png`, `_00001_` stays in `comfy-out/`, and "1 pending" is printed
- Verify: `pipeline\tools\wclab.bat test test_record`

## Files / components
- `pipeline/tools/wclab/record.py` — `record`, `record --check`, `pixel_sha256()`
- `pipeline/tools/tests/test_record.py` — AC-1…AC-5 (fixture PNGs built at run time with Pillow)
- `pipeline/schema/run-record.md` — field list with types (design § run record + the fields above)
- `pipeline/RUNBOOK.md` — "Record" (recovery anchors)

## Behavior
<!-- optional -->

## Run specification
Entry point `wclab record`. Embedded Python, stdlib + Pillow, no GPU. Pass = all tests pass. First real records in WI-039.

## Out of scope
- Keep/reject marks (WI-062). `master` (WI-041). `regen_checks[]` (WI-042). `label_confirmed` (WI-045).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9). 2. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
