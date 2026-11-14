---
id: WI-008-readiness-2
type: review
subject: WI-008
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-008#04e620d0]
date: 2026-10-17
---

# readiness review — WI-008

## Verdict
CONCERNS — pass-1 findings #1–#3 are fixed (the `Draft`/`Rules`/`check` contract, BLOCKING-only idempotence, the R2 re-size clause), and #4 is fixed with code points until R2. The R2 reading is still not recorded, and one behavior that depends on it has no fallback.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | DoR R2 | Q-028 has no reading yet. The limits, the allowed characters and any extra title rules are unknown until the owner records them, and the item may need re-sizing or splitting then | owner reads the two Etsy Help pages; /ai-lab:plan records Q-028 and re-checks the size |
| 2 | minor | S5, AC-1 | If R2 says Etsy rejects non-ASCII letters, the auto-fix would delete `é` inside a tag ("café" → "caf") and change the keyword, which the design rejects for tag length. Delete or BLOCKING is not decided | /ai-lab:plan at R2 time (/ai-lab:design if it changes the Checker table) |
| 3 | minor | S5, AC-4 | No message text or flag field is fixed for an extra title rule that R2 adds | /ai-lab:plan at R2 time |

Invented decisions: delete or block non-ASCII letters if R2 rejects them; the message text of any extra title rule.

## Owner decision
Plan mode — approval at GATE-4.
