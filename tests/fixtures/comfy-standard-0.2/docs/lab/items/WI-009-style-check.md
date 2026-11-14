---
id: WI-009
type: item
status: approved
version: 1.0
depends_on: [plan, WI-008]
last_updated: 2026-11-14
type_profile: automation
traces: [R-002, Q-05]
kind: new
execution: todo
risk_flags: []
files: [wcp/evaluate.py, wcp/cli.py, config/test-scenes.yaml, tests/test_evaluate.py]
size: M
hours: 4
---

# WI-009: Run the blind style check

## Goal
`wcp eval <style-version>` builds a blind review of 10 generated pieces mixed with 10 reference paintings. Once the owner has marked it, `wcp eval` records the score against the style goal (G-02) and the owner's stop rule (S-01).

## Context
- [plan § Quality measure and reference set](../plan.md#quality-measure-and-reference-set): mixed under random numbers; the key is opened only after marking; G-02 needs 7 or more; S-01 stops below 6.
- [plan § Style model training](../plan.md#style-model-training): attempts are numbered.
- [brief § Goals](../brief.md#goals) (G-02) and [brief § Stop if](../brief.md#stop-if) (S-01, in the owner's words).
- [plan § Shared rules](../plan.md#shared-rules): rows Scans, captions, reference list; Style version folder; Candidate size; Settings file; Run log; Run report; ComfyUI calls; No image viewing.
- [assumptions](../assumptions.md#assumptions): A-043 (the owner writes the test scenes), A-047 (when S-01 counts as reached).
- Generating reuses the job code from WI-008 (`wcp/generate.py`), writing into the style-check folder instead of `runs/`.

## Acceptance criteria
### AC-1: A blind review folder
- Given ComfyUI is running, `wc-style-v<m>` exists, and the owner has filled `config/test-scenes.yaml` (10 entries: text, orientation, seed)
- When `wcp eval wc-style-v<m>` runs
- Then `style-check-<k>/review/` holds `01.png` to `20.png` in random order: 10 generated pieces, and 10 reference scans cropped to 2:3 around the centre in their own orientation and resized to the candidate size. All 20 have the same pixel size and no embedded text. `key/key.csv` maps each number to its source, `marks.csv` has columns `number, sells_as_mine`, and the generated pieces' settings files sit in `generated/`. A report is written.
- Verify: the sample run; a one-liner that prints each review file's size and text-chunk count

### AC-2: The reference set stays apart
- Given a style version whose `training-list.csv` contains a reference hash
- When `wcp eval` runs on it
- Then it refuses. In the code, `reference-list.csv` is read only by `wcp/dataset.py` and `wcp/evaluate.py` (Q-05).
- Verify: `pytest tests/test_evaluate.py -k apart`; `grep -rn reference-list wcp/`

### AC-3: The score is recorded
- Given a filled `marks.csv` (a test file, and later the owner's)
- When `wcp eval wc-style-v<m> --score` runs
- Then `style-check-<k>/score.yaml` records the generated pieces marked yes (0–10), the reference pieces marked yes, whether G-02 passes (7 or more), and the S-01 status from A-047. An incomplete marks file is refused.
- Verify: `pytest tests/test_evaluate.py -k score`

### AC-4: A second check never overwrites
- Given `style-check-1/` exists
- When `wcp eval` runs again on the same version
- Then it writes `style-check-2/` with the same seeds, and the hashes of `style-check-1/` are unchanged
- Verify: `pytest tests/test_evaluate.py -k rerun`

### AC-5: The owner's first real score
- Given the first real style version and the owner's marks
- When `--score` runs
- Then the score is reported against "7 or more of 10" and against S-01 (DONE-6)
- Verify: `score.yaml`, kept in the evidence

## Files
- `wcp/evaluate.py`: builds the review folder, the key and the marks template, and scores
- `wcp/cli.py`: adds the `eval` subcommand
- `config/test-scenes.yaml`: the structure of 10 entries; the owner writes the texts (A-043)
- `tests/test_evaluate.py`: tests with a fake ComfyUI client and images made in code

## Behaviour
<!-- optional -->

## Run behaviour
The owner runs it after each training attempt. The owner opens `review/` through `\\wsl.localhost\`, marks every number, and only then opens `key/`. Re-runs are safe, because each makes a new `style-check-<k>`. When `score.yaml` says S-01 is reached, no further training attempt, set or item is started: the owner decides whether to stop.

## Out of scope
- The character check (WI-012) and the print check (WI-010). Retraining is the owner's call, made with WI-006.

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_evaluate.py`: all pass.
2. `wcp eval wc-style-v1`, then print the review files' sizes and text chunks.
3. After the owner has marked the review, run `wcp eval wc-style-v1 --score` and show `score.yaml`.
4. `wcp doctor` exits 0.
