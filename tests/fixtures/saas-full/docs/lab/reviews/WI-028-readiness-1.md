---
id: WI-028-readiness-1
type: review
subject: WI-028
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0005@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-028#612ae6c9]
date: 2026-10-17
---

# readiness review — WI-028

## Verdict
FAIL — the signed-off wording is neither linked nor in the repository, so AC-1 cannot be verified; empty-phrase variants would make the executor rewrite legal text.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | DoR R3, AC-1 | Wording location answered by Q-106 (`legal/first-send/`) but not applied, and nothing exists there yet (due 2026-10-30); until committed and linked, AC-1 is unverifiable. [Q-106 resolves the location only] | Owner commits the text; /ai-lab:plan links it |
| 2 | major | S5 | Omitting the insurer or policy-type phrase when empty yields sentences the legal review never saw unless the signed-off text includes variants; the committed text should give placeholders and every empty-field variant. [no Q] | /ai-lab:plan: add to the Q-106 follow-up for owner and lawyer |
| 3 | major | S3 | WI-004 specifies `MailTransport` only for system emails from `ne-pas-repondre@`; display name, `Reply-To` and custom headers not recorded; `rd/notifications/MailTransport.java` not in files (D3). [no Q] | /ai-lab:plan |
| 4 | major | S5 (T-018, NFR-019) | Client name (free text up to 200 chars, WI-020) enters the email with no content rule; T-018 and text rules cover only insurer and policy type; gap is in approved design § Reminders. [no Q] | /ai-lab:design |
| 5 | minor | AC-4 | "Text part holds the same content as HTML" has no comparison method; e.g. every model value and signed-off sentence appears in both. [no Q] | /ai-lab:plan |

Invented decisions: empty-phrase variant wording; content rule for the client name; `MailTransport` message interface.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
