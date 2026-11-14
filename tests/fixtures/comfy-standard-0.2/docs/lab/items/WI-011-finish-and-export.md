---
id: WI-011
type: item
status: approved
version: 1.0
depends_on: [plan, WI-004, WI-010]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-004, Q-08, Q-09, Q-12, Q-14, Q-03, Q-06]
kind: new
execution: todo
risk_flags: []
files: [wcp/finish.py, wcp/cli.py, config/wcp.yaml, tests/test_finish.py]
size: M
hours: 6
---

# WI-011: Finish a final and export its print files

## Goal
`wcp finish <final-id> --minutes <m> --layered <path>` turns the owner's touched master into one checked Shopify file per print size, records the owner's approval with the minutes and the layered-file hash, and seals the version.

## Context
- [plan § Enlarging and print sizes](../plan.md#enlarging-and-print-sizes): every size is a crop of the master to its ratio, then a downscale, never an enlargement; centred unless `final.yaml` gives an offset; JPEG, sRGB, 300 ppi, written fresh from pixels; ≤ 500 MB per file, ≤ 5 GB per final.
- [plan § Pipeline flow](../plan.md#pipeline-flow): stages 7 and 8.
- [plan § Owner approvals, delivery and listing](../plan.md#owner-approvals-delivery-and-listing): the exact "Not for sale yet" line every `wcp finish` ends with; no upload.
- [plan § How it is checked](../plan.md#how-it-is-checked): rows Q-08, Q-09, Q-14. [Done rules](../plan.md#done-rules): DONE-8, DONE-10, DONE-14.
- [plan § Shared rules](../plan.md#shared-rules): rows Final version folder, Run log (`approved`, `exported`), Run report, Forced faults (tests only), Create-only writes (`seal`), Local paths and config (`hand_painting_minutes`), No image viewing.
- [brief § Stop if](../brief.md#stop-if): S-02, touch-up time against hand-painting time.
- [assumptions](../assumptions.md#assumptions): A-028 (one orientation), A-033 (any layered format), A-036 (hand-painting minutes), A-051 (second finish), A-052 (`final.yaml`), A-053 (export details), A-054 (layered file copied in).
- Owner steps: open `raw-master.png` through `\\wsl.localhost\`, touch up in their own editor, save the flattened `touched-master.png` into the same version folder, note the minutes.

## Acceptance criteria
### AC-1: One file per size
- Given `finals/<final-id>/v001/` with `raw-master.png` and a `touched-master.png` of the same size (made in code for tests)
- When `wcp finish <final-id> --minutes 40 --layered <file>` runs
- Then `shopify/` holds `<final-id>-<name>.jpg` for every `channel: shopify` row of `config/sizes.yaml`, at that row's pixels (swapped for landscape). The layered file is copied in, `final.yaml` exists, the run log gains one `approved` line and one `exported` line per size, `finish-01-report.md` says `complete`, and the folder is sealed. The output ends with `Not for sale yet: <final-id> v<nnn> may not be listed until listings/<final-id>-v<nnn>.md is signed.` (O-019).
- Verify: `~/.venvs/wcp/bin/python -m pytest tests/test_finish.py -k export` (it also checks that last line); the sample run on the PC

### AC-2: The files are fit to sell
- Given the AC-1 exports
- When the file checks run
- Then each file decodes, has the row's pixel size, a 300 ppi tag and an sRGB profile, and no EXIF, XMP, comment or text chunk. Each is ≤ 500 MB, all together ≤ 5 GB, and no crop was smaller than its target (DONE-8, DONE-10).
- Verify: `pytest tests/test_finish.py -k checks`; a Pillow one-liner printing each export's size, `dpi`, profile description and other `info` keys

### AC-3: Bad input or a failure leaves the version open
- Given, one at a time: no `touched-master.png`, a touched master of another size, a missing layered file, minutes that are not a positive whole number, a crop offset outside the master, `WCP_FAULTS=truncate:2`, and Ctrl-C during the exports
- When `wcp finish` runs
- Then the input cases are refused before writing. The fault and the stop are flagged in that attempt's `finish-<nn>-report.md`. In every case there is no `approved` line, no `shopify/`, no layered copy, no `final.yaml` written by `wcp`, no `.partial` file, the folder is not sealed, and the exit code is non-zero. A clean re-run then succeeds with the next report number (Q-06).
- Verify: `pytest tests/test_finish.py -k fail`; `find ~/watercolor-data/finals -name '*.partial'` after the PC runs

### AC-4: A second finish never overwrites
- Given `v001` is sealed
- When `wcp finish` runs again on the same final, and then `wcp finish <final-id> --new-version`
- Then the first is refused and names `--new-version`. The second makes `v002` holding copies of `raw-master.png` and `raw-master.json` only. Every hash in `v001` is unchanged (Q-03, A-051).
- Verify: `pytest tests/test_finish.py -k version`; hash listings before and after on the PC

### AC-5: The hand-finishing record and S-02
- Given the first real final finished by the owner
- When the run log is read back
- Then its `approved` line holds the version, the minutes and a `layered_sha256` equal to the copied file's hash, and `raw-master.png` is still in the folder (Q-14, DONE-14). The finish output prints the average minutes over the first 10 finals and, once 10 exist and `hand_painting_minutes` is set, whether S-02 is reached (more than half). If the key is empty, it says so.
- Verify: `pytest tests/test_finish.py -k record`; `sha256sum` of the layered copy against the run-log line

## Files
- `wcp/finish.py`: input checks, crops and downscales, JPEG writing, file checks, run-log lines, sealing, `--new-version`, the S-02 line
- `wcp/cli.py`: adds the `finish` subcommand
- `config/wcp.yaml`: adds `hand_painting_minutes`, left empty for the owner (A-036)
- `tests/test_finish.py`: tests with temporary folders and images made in code

## Behaviour
<!-- optional -->

## Asset specification
- Channel: Shopify only (A-015). One final is one design in one orientation (A-028), exported at the 5 sizes in `config/sizes.yaml`. Only `channel: shopify` rows are exported, so later publisher rows never reuse these files.
- Format: baseline JPEG, sRGB with the profile embedded, 300 ppi, quality and resampling from A-053. Written fresh from pixel data, so no prompt or workflow text reaches a buyer.
- Limits: ≤ 500 MB per file, ≤ 5 GB per final (A-017, verified).
- Licence: nothing but the touched master goes in. No font, frame or third-party image.

## Out of scope
- The listing check itself (WI-015) and any upload (the owner's, by hand). Publisher page sizes. Pruning `work/` (WI-013). Tracing finals back to training (WI-013).

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_finish.py`: all pass.
2. On the PC: the AC-1 run on a real final, the metadata one-liner, then the AC-3 fault run and the AC-4 runs on a test final.
3. Check the `finish-<nn>-report.md` files, the run-log lines and the hash listings.
4. `wcp doctor` exits 0.
