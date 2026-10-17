---
id: WI-043
type: work-item
status: draft
version: 0.2
depends_on: [WI-036, WI-037, WI-038, WI-039, design]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-02
traces: [R-010]
kind: new
execution: todo
risk_flags: []
files: [pipeline/tools/wclab/blind.py, pipeline/tools/tests/test_blind.py, pipeline/RUNBOOK.md]
size: S
---

# WI-043: Build the blind review and judge TA-01 (KC-02)

## Goal
`wclab blind` and `wclab verdict` produce a blind pack and a tally for a training attempt. TA-01's style match has been judged by the owner on held-out prompts 1–10 against the ≥ 6/10 threshold.

## Context
- [design § evaluation](../../03-design/design.md#evaluation) — prompts 10n−9…10n with fixed seeds; 10 generations + 10 random real scans; centre-crop to 848 : 1200, resize to 848 × 1200, 8-bit sRGB PNG, metadata stripped, random names, same file time; key in `eval/TA-nn/key/`; owner fills `verdict.csv`; tally on AI images only; the known-limit line.
- [challenge § kill criteria](../../01-discovery/challenge.md#kill-criteria) — KC-02 rule (3 attempts, < 6/10 → stop), date superseded: [backlog § planning decisions](../backlog.md#planning-decisions) Q-061 — judged when an attempt scores ≥ 6/10 or attempt 3 is scored, no later than 2026-11-28.
- [WI-037](WI-037-wclab-queue-finalize.md) — `queue --heldout TA-nn` (rows, seeds, 1 candidate, `style-vN`, trigger prepended, `heldout` in `queue.json`).
- [WI-038](WI-038-wclab-record-curate.md) — records carry `heldout`; [WI-062](WI-062-wclab-curate.md) — uncurated designs keep `keep: null`.
- [quality § DoD](../quality.md#definition-of-done) — D6, D7.
- Planner decisions:
  - **Generations:** `wclab queue --heldout TA-nn`, then `wclab record`. They stay `purpose: shop`, `keep: null` and are never curated, so `listing-check` refuses them.
  - **`blind TA-nn`** takes the 10 records with `heldout: TA-nn` and LoRA `style-vN`; refuses if any is missing, extra, or from another LoRA. Scans: 10 drawn at random from `scans.sha256`. Every file: an embedded ICC profile is converted to sRGB (`ImageCms`), else treated as sRGB; centre-crop to 848 : 1200, Lanczos resize to 848 × 1200; saved as 8-bit RGB PNG with no metadata; the 20 files are written in shuffled order with random names, then given one identical modification time.
  - It writes `eval/TA-nn/verdict.csv` with the header line `# known limit: the owner painted the 42 scans and may recognise them` and `file,match` rows (match empty), and the key to `eval/TA-nn/key/key.csv` (`file,source,id`). A second `blind TA-nn` with a pack present refuses.
  - **`verdict TA-nn`** refuses a blank or invalid `match` (lists the files); else writes `eval/TA-nn/result.txt` (`n/10`, PASS ≥ 6 / FAIL, date) and prints it.
  - **Outcome:** PASS ends KC-02 (passed). FAIL triggers WI-056.

## Acceptance criteria
### AC-1: Pack properties
- Given 10 fixture generations and fixture scans (one with a non-sRGB profile)
- When `blind TA-01` runs
- Then `eval/TA-01/` holds 20 PNGs of 848 × 1200, 8-bit RGB, no metadata chunks, random names, identical modification times, written in shuffled order; the key sits only in `key/`
- Verify: `pipeline\tools\wclab.bat test test_blind`

### AC-2: Held-out discipline
- Given generations with another `heldout` value, another LoRA, one missing, or a pack already present
- When `blind TA-nn` runs
- Then it refuses with a `Recovery:` line
- Verify: `pipeline\tools\wclab.bat test test_blind`

### AC-3: Tally
- Given a filled fixture `verdict.csv`, and one with a blank mark
- When `verdict TA-01` runs
- Then only AI images count, ≥ 6 gives PASS, < 6 FAIL, `result.txt` is written; the blank one is refused
- Verify: `pipeline\tools\wclab.bat test test_blind`

### AC-4: TA-01 judged
- Given `style-v1` and held-out rows 1–10
- When `queue --heldout TA-01`, `record`, `blind TA-01` run, the owner fills `verdict.csv` without opening `key/`, and `verdict TA-01` runs
- Then `eval/TA-01/result.txt` holds n/10 and PASS or FAIL; FAIL triggers WI-056
- Verify: `verdict` output + links to the 10 generations (D6, D7, M-01)

## Files / components
- `pipeline/tools/wclab/blind.py` — `blind`, `verdict`
- `pipeline/tools/tests/test_blind.py` — AC-1…AC-3
- `pipeline/RUNBOOK.md` — "Blind review" (owner steps, recovery anchors)

## Behavior
<!-- optional -->

## Run specification
`wclab queue --heldout TA-nn`, `wclab blind TA-nn`, `wclab verdict TA-nn`. Inputs: held-out rows with fixed seeds, `style-v1`, `<DATA>/scans`. Pinned: W1 `wf_version`, env lock. Metric: ≥ 6/10 (M-01).

## Out of scope
- Attempts 2 and 3 (WI-056, WI-057). Tuning on held-out prompts (forbidden by design).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9).
2. DoR R6: `doctor` exits 0. Then AC-4 on the PC.
3. D17 grep and `git diff --stat` are clean. The blind pack stays under `<DATA>`.

## Rollback
<!-- optional -->
