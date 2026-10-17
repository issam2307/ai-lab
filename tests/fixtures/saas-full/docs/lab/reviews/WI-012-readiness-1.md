---
id: WI-012-readiness-1
type: review
subject: WI-012
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0003@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-012#8319e5dc]
date: 2026-10-17
---

# readiness review — WI-012

## Verdict
CONCERNS — deliverable, but heavy; does not reflect Q-111; sign-in routing for an unenrolled session and the invalid-link text variant are undecided.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | Three layers: backend (`auth_lookup`, acceptance, free-period listener, broker sign-in), six or more screens, E2E helper infrastructure with the Flow 1/13 spec; likely > ≈500 lines; split screens and E2E from backend. [no Q] | /ai-lab:plan |
| 2 | major | AC-4, AC-5 | Q-111 not reflected: invitation screens must call the acknowledgement endpoint; UX-01 needs a refused call after confirm and before the tick. [Q-111 resolves once applied, with WI-010 #2] | /ai-lab:plan |
| 3 | major | AC-4, S5 | Sign-in can return a session in `MFA_ENROLMENT` (left before enrolling, or after a WI-015 reset); routing to `shared/mfa/` enrolment undecided; depends on WI-009 #3. [no Q] | /ai-lab:plan |
| 4 | major | AC-4, S5 | Flow 1's first-Admin variant of the invalid-link text cannot be chosen from a revealing-nothing `404`; no recorded source for the SPA's support address. [address is Q-105, open; variant choice: no Q] | /ai-lab:plan |
| 5 | minor | S5 | UI path behind the banner's "Régénérer" (password prompt, `POST /me/recovery-codes`, display) unspecified. [no Q] | /ai-lab:plan |
| 6 | minor | S3 | Helper computes TOTP codes: library in `e2e/package.json` (not listed, 9th file) or Node `crypto`; state which. [no Q] | /ai-lab:plan |
| 7 | minor | S5 | Free-period start audit code unnamed (see WI-010 #6). [no Q] | /ai-lab:plan |

Invented decisions: routing a sign-in returning `MFA_ENROLMENT`; invalid-link text variant and support-address source; Régénérer flow; TOTP computation in the helper; free-period audit code.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
