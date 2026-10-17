---
id: WI-041
type: work-item
status: draft
version: 0.2
depends_on: [WI-040, WI-038, design, ADR-0004, ADR-0002]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-03
traces: [R-005, R-008, NFR-012, NFR-013, NFR-018]
kind: new
execution: todo
risk_flags: [irreversible]
files: [pipeline/tools/wclab/export.py, pipeline/tools/tests/test_export.py, pipeline/RUNBOOK.md]
size: S
---

# WI-041: Build wclab export and write the first A3 master

## Goal
`wclab export` writes a verified 300 DPI sRGB A3 master without changing pixels and records it last. The first real master exists, KC-03 is recorded, and the retired ComfyUI folder is deleted after its owner files were copied out and checked.

## Context
- [design § master export](../../03-design/design.md#master-export) — the five steps; the orphan rule.
- [ADR-0004 § Consequences](../../decisions/ADR-0004-a3-upscale-export.md#consequences) — sRGB ICC, 300 × 300 DPI, PNG or LZW TIFF; decoded pixels, never bytes.
- [design § identifiers](../../03-design/design.md#identifiers) — `master/D-nnnn-cnn_A3.png|tif`.
- [design § operability](../../03-design/design.md#operability) — `export` repeats the unregistered-file check; "Old ComfyUI install".
- [challenge § kill criteria](../../01-discovery/challenge.md#kill-criteria) — KC-03: one LoRA, one A3 file within 18 logged build hours, by 2026-11-07.
- [WI-038](WI-038-wclab-record-curate.md) — `pixel_sha256()` and the `fallback_check.pixel_sha256` of the W2b output.
- [backlog § planner conventions](../backlog.md#planner-conventions) — pixel-hash rule; `time.csv` and the KC-03 sum (Q-062); A-023, A-024.
- [quality § DoD](../quality.md#definition-of-done) — D13 follows the master-export wording ([deferred](../../deferred.md)); D14, D19.
- Planner decisions:
  - **Format:** PNG by default; `--format tif` writes LZW TIFF. `--size` and `--retouched` are not built here.
  - **ICC:** the bytes of `ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()` from the pinned Pillow (A-024); no profile file, so no register row. Step 3 checks the reopened file carries exactly those bytes.
  - **DPI check:** TIFF exactly 300; PNG within 300 ± 0.01 (PNG stores pixels per metre, A-023).
  - **`master` block** in the kept record (`keep/`): `file, sha256 (file bytes), pixel_sha256, format, width, height, dpi`. The master sits in `master/` of the same design folder.
  - **Kill test aid:** env var `WCLAB_TEST_PAUSE_AFTER_TMP=<s>` makes `export` wait after writing `.tmp`, so the owner can close the window in that gap.
  - **KC-03 sum (Q-062):** `minutes` of `time.csv` rows with kind `build` for WI-031…WI-041 and their split parts WI-061, WI-062; `ops` / `stage2` rows and the C-02 export excluded. If WI-055 ran, its `build` hours are shown on a separate line.
  - **Old install (owner reading, not corrected):** before deleting, copy `…_retired\ComfyUI\output\`, `input\` and `user\` to a folder outside `<DATA>` that the owner names; the owner confirms or extends this folder list when the item runs.

## Acceptance criteria
### AC-1: Valid master, pixels unchanged
- Given a fixture W2b PNG with a passing record (and, on the PC, the WI-040 output)
- When `wclab export D-nnnn-cnn` runs
- Then the master is 3508 × 4961, 300 DPI, carries the sRGB profile bytes, is PNG or TIFF, its `pixel_sha256` equals the W2b output's, and the `master` block is written last
- Verify: `pipeline\tools\wclab.bat test test_export`; export's verify output on the PC (NFR-012, D14)

### AC-2: Preconditions refuse
- Given in turn: no record, `keep` ≠ keep, `fallback_check` failed, a W2b `pixel_sha256` ≠ the recorded one, an unregistered model file
- When `export` runs
- Then it writes nothing and prints a `Recovery:` line
- Verify: `pipeline\tools\wclab.bat test test_export`

### AC-3: Interruption
- Given failures injected between temp write and rename, and between rename and record update; and on the PC `export` killed during the `WCLAB_TEST_PAUSE_AFTER_TMP` pause
- When the record is read afterwards
- Then no `master` block exists, and a normal re-run succeeds and overwrites the orphan
- Verify: unittest + directory listing (NFR-018, D13)

### AC-4: First master traced, KC-03 recorded
- Given the first real master
- When the evidence is written
- Then from the master the record, `style-v1` and `TA-01.manifest.json` are each found in ≤ 1 lookup, and the KC-03 sum above is stated: ≤ 18 h passes, more fires and the owner is told
- Verify: lookup path + the sum with the `time.csv` rows used (D19, C-13)

### AC-5: Retired install deleted after a checked copy
- Given the first A3 master exists and the owner-confirmed folder list
- When the folders are copied out and compared
- Then file count and total bytes of each copy equal its source, only then is `…_retired` deleted, and `doctor` still exits 0
- Verify: `powershell "Get-ChildItem -Recurse -File <dir> | Measure-Object -Sum Length"` on source and copy; `dir` of the parent; `pipeline\tools\wclab.bat doctor`

## Files / components
- `pipeline/tools/wclab/export.py` — the five steps
- `pipeline/tools/tests/test_export.py` — AC-1…AC-3
- `pipeline/RUNBOOK.md` — "Export" (recovery anchors), "Retire the old install"

## Behavior
<!-- optional -->

## Run specification
`wclab export D-nnnn-cnn`. Pillow pinned in the env lock. Input: the WI-040 W2b output. Metric: size, DPI, ICC, format, pixel equality.

## Out of scope
- Publisher sizes, retouched files (WI-054 and the Q-054 change request). Listing checks (WI-045).

## Verification
1. Owner approval of this item is recorded at readiness (`irreversible`).
2. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9).
3. AC-1…AC-5 on the PC, in order; AC-5 last. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
Export: delete the master and remove the `master` block (seconds); the record keeps the W2b hash, so export can be re-run. AC-5 cannot be undone: the copy is checked by count and size first, and nothing else of the old install is reused (Q-037).
