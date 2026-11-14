---
id: WI-010-readiness-1
type: review
subject: WI-010
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0003@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-010#32e3c2b2]
date: 2026-10-17
---

# readiness review — WI-010

## Verdict
FAIL — the UX-01 gate is an open clarification as written, and AC-2 grants `MFA_VERIFIED` at confirm, contradicting the recorded Q-111 answer.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, AC-2, AC-5 | The UX-01 gate clarification marker is still open; AC-2 upgrades to `MFA_VERIFIED` at confirm and AC-5 enables continue on the tick only. [Q-111 resolves: confirm checks the code, a separate acknowledgement call grants `MFA_VERIFIED`; AC-2 and AC-5 must be rewritten] | /ai-lab:plan |
| 2 | major | S5 | Q-111 leaves unrecorded: (a) the acknowledgement endpoint path, not in design § Resources (no Supersedes line, unlike Q-110); (b) whether it joins the Read-only writes allowed list; (c) the abandon case (confirm sets `mfa_enrolled_at`, no acknowledgement, later sign-in reaches `MFA_VERIFIED` without acknowledging) and where acknowledgement state lives. [Q-111 partial] | /ai-lab:plan (abandon rule may need an owner answer) |
| 3 | major | S1 | Backend (TOTP, enrolment, recovery codes, second step, throttle, audit) plus two Angular components; Q-111 adds an endpoint; move `shared/mfa/` components into their own S item. [no Q] | /ai-lab:plan |
| 4 | minor | AC-4 | Unstated whether a `429`-refused attempt counts as a failure or extends the wait, and whether wrong codes at enrolment confirm feed the counter. [no Q] | /ai-lab:plan |
| 5 | minor | S5 | Recovery-code alphabet and entry normalisation, TOTP secret length, `otpauth` issuer and label, QR library, download filename left to the executor. [no Q] | /ai-lab:plan |
| 6 | minor | S5 | Audit action codes for sign-in and failed MFA not named (WI-016's `action-labels.ts`); same gap in WI-011, WI-012, WI-014. [no Q] | /ai-lab:plan |
| 7 | minor | S5 | Operator throttle depends on WI-009 #2 (`operator_user` counter columns). [no Q] | /ai-lab:plan |

Invented decisions: UX-01 gate (Q-111 resolves); acknowledgement endpoint path, read-only status and abandon behaviour; recovery-code alphabet and normalisation; TOTP secret length and issuer label; QR library; whether a 429 counts as a failure; audit action codes.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
