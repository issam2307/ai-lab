---
id: WI-010
type: item
status: approved
version: 1.0
depends_on: [plan, WI-002, WI-008, WI-009]
last_updated: 2026-11-14
type_profile: automation
traces: [R-004, Q-03, Q-06, Q-08]
kind: new
execution: todo
risk_flags: []
files: [wcp/enlarge.py, wcp/cli.py, workflows/enlarge.json, config/sizes.yaml, tests/test_enlarge.py]
size: M
hours: 5
---

# WI-010: Enlarge picks to print masters

## Goal
`wcp enlarge <run-id>` turns each pick in `picks.yaml` into a numbered final version holding a raw master at exactly the 24×36 in size at 300 ppi, with its settings, run-log lines and a report. The owner can then mark masters for flaws.

## Context
- [plan § Enlarging and print sizes](../plan.md#enlarging-and-print-sizes): master 7200×10800 or 10800×7200; passes of a resize of at most ×2 then `UltimateSDUpscaleNoUpscale` with SDXL, the style LoRA and the character LoRA at low denoise; the last pass exact; settings copied.
- [plan § Pipeline flow](../plan.md#pipeline-flow): stages 5 and 6.
- [plan § Quality measure and reference set](../plan.md#quality-measure-and-reference-set) and [How it is checked](../plan.md#how-it-is-checked) (the R-004 row): the owner marks 10 masters at 100 % zoom; 9 or more must be clean.
- [plan § Shared rules](../plan.md#shared-rules): rows Picks file, Final version folder, Settings file (enlarge fields), Run log (`picked`, `enlarged`), Run report, Stop switch, Forced faults (tests only), ComfyUI calls, Candidate size, Character file, Create-only writes, No image viewing.
- [assumptions](../assumptions.md#assumptions): A-046 (one job per pass, `work/`, `.partial` folder).
- WI-002 evidence: the measured peak memory per pass, and the denoise, tile size and steps in `workflows/enlarge.json`.

## Acceptance criteria
### AC-1: Picks become raw masters
- Given a run folder and a `picks.yaml` with 2 picks, one portrait and one landscape
- When `wcp enlarge <run-id>` runs
- Then each pick gets `finals/<final-id>/v001/` with `raw-master.png` at 7200×10800 or 10800×7200, `raw-master.json` (passing `validate_settings`) and `work/`. The run log gains a `picked` and an `enlarged` line for each pick, and `enlarge-01-report.md` says `complete`. Memory stays within the card with both LoRAs loaded.
- Verify: the sample run; a one-liner printing the width and height of each master; the report

### AC-2: The pass chain lands exactly on the master size
- Given candidates of 832×1248 and 1248×832
- When the pass list is computed
- Then each pass is at most ×2, and the list is 1664×2496, 3328×4992, 6656×9984, 7200×10800 (or the same sizes swapped for landscape). Each pass uses the pick's own prompt, seed, style LoRA and character LoRA, and `passes` records denoise, tile size and steps.
- Verify: `pytest tests/test_enlarge.py -k passes`

### AC-3: Re-enlarging makes a new version
- Given `v001` exists for a pick
- When the same pick is enlarged again
- Then `v002` is written, and every hash in `v001` is unchanged. A `picks.yaml` that names an unknown output ID, or two picks for one scene, is refused (Q-03).
- Verify: `pytest tests/test_enlarge.py -k version`; hash listings before and after on the PC

### AC-4: Failures and stops leave no half master
- Given a run with `WCP_FAULTS=truncate:1`, and a run stopped with Ctrl-C between passes
- When both end
- Then the reports flag the fault or say `stopped`. No `v<nnn>.partial` folder and no `.partial` file is left, and the exit code is non-zero (Q-06).
- Verify: both reports; `find ~/watercolor-data/finals -name '*.partial'`

### AC-5: The print check score
- Given an enlarge run with 10 picks, and the owner's marks in `runs/<run-id>/print-marks-01.csv` (`final_id, version, clean, note`, a template written by enlarge)
- When `wcp enlarge --score <run-id>` runs
- Then it prints the clean count against "9 or more of 10" (G-04, DONE-6)
- Verify: `pytest tests/test_enlarge.py -k score`; the owner's real score, kept in the evidence

## Files
- `wcp/enlarge.py`: reads picks, plans the passes, runs one job per pass, writes the version folder and the marks template, and scores
- `wcp/cli.py`: adds the `enlarge` subcommand
- `workflows/enlarge.json`: adds the `wcp:style-lora` and `wcp:character-lora` loaders
- `config/sizes.yaml`: rows for 8×10 (2400×3000), 11×14 (3300×4200), 16×20 (4800×6000), 18×24 (5400×7200) and 24×36 (7200×10800, the master). Pixel sizes are given for portrait; landscape swaps them. Channel `shopify` (Q-08).
- `tests/test_enlarge.py`: tests with a fake ComfyUI client

## Behaviour
<!-- optional -->

## Run behaviour
The owner runs it after filling `picks.yaml`, and it then runs unattended. Re-runs are safe: each one writes the next version. The stop switch is checked between passes. There is no retry. The quality measure is the owner's 100 % zoom marks.

## Out of scope
- Size exports and touch-up (WI-011). Pruning `work/` (WI-013). Tuning the denoise beyond what the first 10 marks call for.

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_enlarge.py`: all pass.
2. Run AC-1, then AC-3, then the two AC-4 runs.
3. Print the master sizes.
4. After the owner has marked the masters, run `wcp enlarge --score <run-id>`.
5. `wcp doctor` exits 0.
