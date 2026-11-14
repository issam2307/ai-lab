---
id: WI-031-readiness-1
type: review
subject: WI-031
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0004@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-031#3fdd0877]
date: 2026-10-17
---

# readiness review — WI-031

## Verdict
CONCERNS — the approval lock does not stop a concurrent "Actualiser" from inserting `PROPOSED` items into a batch that just became `APPROVED`.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | Approval locks the batch row, but WI-029's preparer reads the draft ID then inserts; the FK check waits on the lock and succeeds after commit, leaving `PROPOSED` items in an `APPROVED` batch (never sent, shown "à envoyer", policies back in next draft); no guard in either item. [no Q] | /ai-lab:plan: preparer locks the draft row and inserts only while `status = DRAFT` (WI-029 text); add a refresh-racing-approval case here |
| 2 | minor | S5 | No precedence for `approvalBlockedReason` when read-only and a pause both apply, or among refusal errors. [no Q] | /ai-lab:plan |
| 3 | minor | S5 | `EMAIL_NOT_OK` "differs from `recipient_email`": exact or normalised comparison (design § Book defines "corrected" as normalised). [no Q] | /ai-lab:plan |
| 4 | minor | AC-1 | "The next preparation … **may** hold the user-removed policy" cannot fail; say "holds". [no Q] | /ai-lab:plan |
| 5 | minor | AC-5 | Paused states unreachable via UI before WI-036 and WI-039; say whether the stubbed unit spec or the E2E proves the blocked texts. [no Q] | /ai-lab:plan |
| 6 | minor | D18 | French messages for `BATCH_NOT_DRAFT` and `BATCH_EMPTY` not given. [no Q] | /ai-lab:plan |

Invented decisions: blocked-reason precedence; email comparison rule; French texts for the two new codes.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
