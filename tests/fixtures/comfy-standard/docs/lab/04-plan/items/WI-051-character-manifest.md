---
id: WI-051
type: work-item
status: draft
version: 0.2
depends_on: [WI-034, WI-049, WI-050, design, ADR-0007]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-06
traces: [R-012, NFR-002]
kind: modify
execution: todo
risk_flags: [intent-gap]
files: [pipeline/tools/wclab/manifest.py, pipeline/tools/tests/test_manifest.py, pipeline/RUNBOOK.md]
size: S
---

# WI-051: Add the character mode to wclab manifest

## Goal
`wclab manifest CH-nn-TA-nn --character CH-nn` writes a character manifest that lists only the owner's kept bootstrap picks and refuses anything else, and `--lora` records the trained character LoRA in it. The style mode is unchanged.

## Context
- [quality § DoR](../quality.md#definition-of-ready) — R2 (Stage 2 open) and R3: **blocked by DoR R3** — the NFR-002 change request is raised as soon as KC-01 passes ([backlog § planning decisions](../backlog.md#planning-decisions), Q-057); this item is re-revised after that CR, for the rules that depend on its wording (rights note and `trigger` for character images, D15 as amended).
- [design § training run](../../03-design/design.md#training-run) — "Character training": each pick with its run-record ID, image SHA-256 equal to that record's output hash, a `keep` mark, `purpose: character-bootstrap`, the owner caption; refuse images without a kept bootstrap record and files from outside the pipeline.
- [ADR-0007 § Consequences](../../decisions/ADR-0007-stage2-character-input.md#consequences) — proposed CR wording; until approval, NFR-002 applies unchanged.
- [design § verification strategy](../../03-design/design.md#verification-strategy) — R-012 character-manifest row; the owner reviews the first real manifest.
- [WI-034](WI-034-training-manifest.md) — style-mode commands (`--subset`, `--config`, `--dataset`, `--verify-dir`, `--lora`) and fields.
- [WI-050](WI-050-character-bootstrap.md) — `characters/CH-01/picks.csv`.
- [deferred](../../deferred.md) — D15 is amended with the same CR.
- Planner decisions:
  - **Usage:** `manifest CH-01-TA-nn --character CH-01 --config <toml> --dataset <toml>`; reads `<DATA>/characters/CH-01/picks.csv`, captions from `<DATA>/characters/CH-01/captions/<candidate_id>.txt`. Writes `<DATA>/training/CH-01-TA-nn/CH-01-TA-nn.manifest.json` via temp + rename and copies it to `characters/CH-01/`.
  - **`--verify-dir`** works as in style mode against the character manifest.
  - **`manifest CH-01-TA-nn --character CH-01 --lora <file>`** adds `lora_file`, `lora_sha256`, rewrites via temp + rename, and copies the manifest next to the LoRA (called by `train.bat`'s `CH-nn-TA-nn` branch, WI-052).

## Acceptance criteria
### AC-1: Refusals
- Given fixture picks: without a run record; marked reject; `purpose: shop`; a record `character` ≠ `--character`; a file hash ≠ the record's output hash; a file outside `<DATA>/designs`; without a caption; and pick lists of 9 and 21
- When `manifest --character CH-01` runs on each
- Then each is refused with a `Recovery:` line and no manifest is written
- Verify: `pipeline\tools\wclab.bat test test_manifest`

### AC-2: Style mode unchanged
- Given the WI-034 tests
- When the full suite runs
- Then they pass unchanged; a `TA-nn` manifest still refuses any hash outside `scans.sha256`
- Verify: `pipeline\tools\wclab.bat test test_manifest` (regression, NFR-002)

### AC-3: Character manifest and LoRA written safely
- Given valid fixture picks
- When the manifest is written, `--lora` is applied, and a failure is injected before each rename
- Then it has every field above plus config hashes, sd-scripts commit, base-model SHA-256, `lora_file`, `lora_sha256`; the injected cases leave the previous state under the final name
- Verify: `pipeline\tools\wclab.bat test test_manifest` (D13)

### AC-4: First real manifest
- Given the WI-050 picks and the owner's captions
- When `manifest CH-01-TA-01 --character CH-01 --config … --dataset …` runs on the PC
- Then it is written and the owner reviews and accepts it
- Verify: the manifest + the owner's review line in the evidence (D15 as amended by the CR)

## Files / components
- `pipeline/tools/wclab/manifest.py` — `--character` mode, character `--lora`
- `pipeline/tools/tests/test_manifest.py` — AC-1…AC-3
- `pipeline/RUNBOOK.md` — "Stage 2 — character manifest"

## Behavior
- Current: `manifest` accepts only images listed in `scans.sha256` (NFR-002 unchanged).
- Expected: with `--character`, it accepts only kept bootstrap picks as above, and records the character LoRA.
- Unchanged: every style-mode rule and output (AC-2).

## Run specification
`wclab manifest CH-01-TA-01 --character CH-01 …`. Embedded Python, stdlib + Pillow, no GPU. Inputs: `picks.csv`, the bootstrap records, captions. Metric: 0 accepted images outside the kept picks.

## Out of scope
- Raising or approving the NFR-002 CR (owner, `/ai-lab:change-request`). Training (WI-052).

## Verification
1. Check DoR R2 and R3 (CR approved, this item re-revised).
2. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9). Then AC-4.
3. D17 grep and `git diff --stat` are clean.

## Rollback
`git revert` the change (minutes). Delete the character manifests. Style mode and its manifests are untouched (AC-2).
