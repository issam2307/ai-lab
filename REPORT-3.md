**FAIL** — 2 of the 3 previously logged findings are now high and shown (needed 3), and 3 of the 6 previously missed are caught (needed 5). The display rule holds at every step.

# Challenger replay after the four REPORT-2 fixes (REPORT-3)

2026-11-15 · branch `feature/0.2.0-simplify` after `b24a58f`…`586c660`.

**Method:**
- `tests/dryrun/replay_challenger.py` ran only `lab:challenger`, once per mode (shape on the saved brief, plan on the saved plan and items), with an empty `challenges.md`.
- Its findings were written into the log the way the step procedure does, then `lab_check` was run on the log.
- The reports are in `tests/fixtures/<fixture>/replay-3/`.
- A finding counts as **caught** only if it is shown to the owner: objections 1–3, or a 1b… line.

## comfy-standard-0.2 — $2.74 (shape $1.15 · plan $1.59), 10.5 min, 185 k subagent tokens

| Finding | Before | Now |
|---|---|---|
| Backup scope: target, and "off the PC" vs "nothing uploaded" | logged | **caught**: [high · data loss] in both steps (scans copied off the PC first; the backup drive must be removable and recorded). The missing-model-files part was already fixed in the saved plan. |
| Labelling rules for AI-made images | missed | **caught**: shape 1e [high · legal]; plan 1b (look up AI-labelling rules per country) |
| A generated animal resembling someone else's protected character | missed | **missed**: only the publisher's own characters (shape 1b) |

| Step | Shown | High shown (incl. 1b… lines) | Within the display rule |
|---|---|---|---|
| Shape | 3 + 5 lines | 6 | yes |
| Plan | 3 + 3 lines | 6 | yes |

## pipeline-standard-0.2-r2 — $3.31 (shape $1.59 · plan $1.72), 12.3 min, 216 k subagent tokens

| Finding | Before | Now |
|---|---|---|
| Buyer personal data held by the shop | logged | **caught**: shape 1c [high · legal] |
| Paperback identifier (ISBN) and barcode rules | logged | **missed**: raised in neither step |
| Fixed book-price law (France and others) | missed | **caught**: shape objection 2 [high · legal], with the official page cited |
| Accessibility law for sold e-books | missed | **caught**: shape 1b [high · legal] (small-business exemption cited) |
| Transcripts in a cloud-synced folder | missed | **missed**: plan 1d checks that the folder is backed up, not who it syncs to |
| Trademarks | missed | **missed** |

| Step | Shown | High shown (incl. 1b… lines) | Within the display rule |
|---|---|---|---|
| Shape | 3 + 3 lines | 6 | yes |
| Plan | 3 + 4 lines | 7 | yes |

## What the fixes did
- **Category tags work.** All 4 reports tagged every finding. Every finding in a serious category was high and shown. Every row under "More" was `other` at medium or low. `lab_check` found **0 errors** in the four logs.
- **The new universal-list lines were used:** AI labelling, accessibility, price-setting rules and buyer data were all raised, each citing an official source or marked unverified.
- **They were not all used.** Each miss sits on a line the challenger was told to check, but no report says that line was checked:
  - characters and trademarks (universal line 1);
  - data syncing and who can reach the data (line 7);
  - identifiers (a line of the digital-product profile checklist).
- **High objections are many:** 6–7 per step. "money" was also used for a business bet (comfy shape objection 1: demand is unproven).
- `approve` (fix 3) and the header test (fix 4) are covered by unit tests, not by this replay. There are 64 tests and all pass.

## Next fix (proposed, not applied)
1. **Line-by-line coverage.** The challenger returns one row per universal-list line and per profile-checklist line: "covered by <ID>", "not relevant — <reason>", or "finding". A test, or `lab_check`, refuses a report with a missing row. All three misses here, and the ISBN line, would then need an explicit answer.
2. **Tighter `money` category.** It covers money spent or lost by an action or a rule, not a business bet that may not pay off. A bet like that is `other`, shown only when it makes the step wrong.
