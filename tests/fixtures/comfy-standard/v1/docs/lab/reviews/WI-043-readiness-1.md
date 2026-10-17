---
id: WI-043-readiness-1
type: review
subject: WI-043
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [brief@1.0, challenge@1.0, design@1.0, quality@0.1, WI-043#85c0b9fb]
date: 2026-10-17
---

# readiness review — WI-043

## Verdict
FAIL — undecided whether held-out prompts carry the LoRA trigger word (changes the KC-02 images), and no way to queue only rows 1–10.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | W1 prompts start with the manifest's `trigger` (WI-039); whether WI-036's held-out prompts include it, or it is added at queue time, is unstated. | `/ai-lab:plan` (WI-036 + WI-043) |
| 2 | major | S5 | `queue` (WI-037) takes a whole CSV (`prompt,negative[,seed]`), cannot select rows, and `heldout_prompts.csv` has an extra `n` column; "`queue <rows 10n−9…10n>`" needs a subset-CSV step or `--rows`, and `queue.py` is outside `files`. | `/ai-lab:plan` |
| 3 | minor | AC-1 | Pack can leak beyond file times: Windows "Date created" (untouched by `os.utime`) shows write order; file sizes may separate scans from generations; scan sRGB conversion and resize filter unstated. | `/ai-lab:plan`: write files in shuffled order |
| 4 | minor | S5 | Undecided: `blind` re-run with an existing pack; `verdict` with blank/invalid marks; who writes the result file in `eval/TA-01/`; known-limit header format. | `/ai-lab:plan` |
| 5 | minor | S5 | Evaluation generations default to `purpose: shop`, becoming sellable designs with C-11 disclosure and using D-numbers; accept or tag them. | `/ai-lab:plan` |

Invented decisions: trigger word in held-out prompts; row selection; scan colour conversion and resize filter; blind/verdict re-run and incomplete input; purpose of evaluation generations.

## Owner decision
—
