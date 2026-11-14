**FAIL** — 2 of the 4 remaining findings are now caught, so 4 of the 6 previously missed are caught (needed 5). All 3 previously logged findings are now high and shown. Every step keeps to the display rule.

# Challenger replay after coverage rows and the narrower money category (REPORT-4)

2026-11-15 · after `1b5524d` and `cef3267`.

**Method:**
- The same replay as REPORT-3 (`tests/dryrun/replay_challenger.py`, shape and plan modes, empty log).
- The reports are in `tests/fixtures/<fixture>/replay-4/`.
- All 4 reports returned all 31 coverage rows. `lab_check` found 0 errors in the logs.

| Remaining finding | Result |
|---|---|
| comfy: a generated animal resembling someone else's protected character | **caught**: shape 1c [high · legal] |
| pipeline: paperback identifier (ISBN) rules | **caught**: shape 1d [high · legal] |
| pipeline: transcripts in a cloud-synced folder | **missed**: line U7 answered "covered by K-07, Q-11", which only covers drive failure |
| pipeline: trademarks | **missed**: line U1 answered "covered by K-02, K-11", which only covers quotes and engravings |

| Objections shown (numbered + extra high lines) | Shape | Plan | Cost |
|---|---|---|---|
| comfy-standard-0.2 | 3 + 2 | 3 + 1 | $2.90 (10.9 min) |
| pipeline-standard-0.2-r2 | 3 + 4 | 3 + 3 | $3.41 (12.6 min) |

**Remaining misses:**
- pipeline: transcripts in a cloud-synced folder, and who can reach them.
- pipeline: trademarks.
