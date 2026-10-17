---
id: WI-034
type: work-item
status: draft
version: 0.2
depends_on: [WI-032, design, ADR-0003]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-02
traces: [R-001, NFR-002]
kind: new
execution: todo
risk_flags: []
files: [pipeline/tools/wclab/manifest.py, pipeline/tools/tests/test_manifest.py, pipeline/RUNBOOK.md]
size: M
---

# WI-034: Build the hash-checked training manifest

## Goal
The 42 scans sit read-only in `<DATA>/scans` with `scans.sha256`, each has an owner-written caption, and `wclab manifest` writes a training manifest that refuses any image outside the 42 scans, checks a copied image folder against it, and records the trained LoRA.

## Context
- [design § training run](../../03-design/design.md#training-run) — manifest fields; original scan files only; crops need a derivation entry.
- [nfr § requirements](../../02-definition/nfr.md#requirements) — NFR-002: only the 42 scans, the rights note "owner's own work — no publisher-set characters or commissioned art, Q-028", the subset used.
- [brief § constraints](../../02-definition/brief.md#constraints) — C-05: the 42 scans plus owner-written captions.
- [quality § DoD](../quality.md#definition-of-done) — D15, D13.
- [design § storage layout](../../03-design/design.md#storage-layout) — `scans/` (read-only, forever), `training/TA-nn/`.
- Planner decisions:
  - **Precondition (owner, before the session):** the 42 scan files, 42 captions in `<DATA>/training/captions/<scan stem>.txt`, and one trigger word as the first word of every caption.
  - **Commands:**
    - `manifest --init-scans` writes `scans.sha256` (`<sha256> *<file name>`, one line per scan), sets each scan read-only, and refuses if the file exists.
    - `manifest TA-nn --check` validates images and captions only.
    - `manifest TA-nn --subset <DATA>/training/TA-nn/subset.txt --config <toml> --dataset <toml>`: `subset.txt` line 1 is the selection reason, then `all` or one scan name per line. Writes `<DATA>/training/TA-nn/TA-nn.manifest.json` via temp + rename; refuses if it exists. The sd-scripts commit comes from the env lock `training` section; refuses until WI-061 fills it.
    - `manifest TA-nn --verify-dir <dir>`: every file in `<dir>` is an image or caption listed in the manifest with the same SHA-256, and none is missing (used by `train.bat`, WI-035).
    - `manifest TA-nn --lora <file>` adds `lora_file` (name) and `lora_sha256`, rewrites via temp + rename, and copies the manifest next to the LoRA as `TA-nn.manifest.json`.
  - **Trigger:** every caption's first word must be the same; it is stored as `trigger` (read by `queue`, WI-037).
  - **Rights note:** a constant in `manifest.py`. The manifest object is validated before the rename; an image entry without that exact text is refused.
  - Test fixtures (images, captions) are built at run time, never committed (pre-push hook, WI-046).

## Acceptance criteria
### AC-1: The 42-scan list
- Given the owner's 42 scans copied into `<DATA>/scans`
- When `manifest --init-scans` runs, then runs again
- Then `scans.sha256` lists 42 entries, the scans are read-only, and the second run refuses
- Verify: `pipeline\tools\wclab.bat manifest --init-scans` prints 42; `attrib <DATA>\scans\*` shows `R`; the second run exits non-zero

### AC-2: NFR-002 refusals
- Given fixture images
- When a manifest is requested for: a hash not in `scans.sha256`, an image without a caption, a `subset.txt` without a reason line, captions with different first words, and a manifest object with an entry lacking the rights note
- Then each refuses with a `Recovery:` line and writes nothing under the final name
- Verify: `pipeline\tools\wclab.bat test test_manifest`

### AC-3: Complete manifest, written safely
- Given valid fixtures
- When a manifest is written, `--lora` is applied, and a failure is injected between temp write and rename in each
- Then the manifest has every design field plus `trigger`, `lora_file`, `lora_sha256`; the injected cases leave the previous state (no file, or the pre-`--lora` file) under the final name
- Verify: `pipeline\tools\wclab.bat test test_manifest` (D13)

### AC-4: Copied folder check
- Given a copy of the subset, then one with an extra file, then one with a changed byte
- When `--verify-dir` runs
- Then the first passes, the other two are refused naming the file
- Verify: `pipeline\tools\wclab.bat test test_manifest`

### AC-5: Real captions check
- Given the owner's captions for all 42 scans
- When `manifest TA-01 --check` runs on the PC
- Then it passes with 0 images outside `scans.sha256`, 42 caption hashes and one trigger word
- Verify: command output in the evidence (D15)

## Files / components
- `pipeline/tools/wclab/manifest.py` — the commands above
- `pipeline/tools/tests/test_manifest.py` — AC-2…AC-4
- `pipeline/RUNBOOK.md` — "Scans and captions", "Training manifest" (refusal anchors)

## Behavior
<!-- optional -->

## Run specification
Entry point `pipeline\tools\wclab.bat manifest`. Embedded Python, stdlib + Pillow, no GPU. Inputs: the 42 scans and 42 captions. Pass = all tests pass and `--check` passes on real data.

## Out of scope
- `train.bat` (WI-035), the environment (WI-061), the configs (WI-036). Character mode (WI-051, after the NFR-002 change request).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9).
2. AC-1 and AC-5 on the PC.
3. `git status` shows no scan or caption in the repo. D17 grep is clean.

## Rollback
<!-- optional -->
