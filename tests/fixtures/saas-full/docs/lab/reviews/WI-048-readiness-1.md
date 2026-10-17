---
id: WI-048-readiness-1
type: review
subject: WI-048
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [backlog@0.1, design@1.0, nfr@2.0, quality@0.1, ux@1.0, WI-048#714e8823]
date: 2026-10-17
---

# readiness review — WI-048

## Verdict
CONCERNS — deliverable, but AC-1 can pass with violations on the top 5 screens, the state matrix is unbounded, and the item lets the executor edit signed-off legal text.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | AC-1 | "Or each remaining one is in `deferred.md`" lets AC-1 pass with any violations, including the top 5 screens where UX-13 and D17 require zero AA violations; allow deferral only outside the top 5. [no Q] | /ai-lab:plan |
| 2 | major | S1, S5 | "Every route … in each state seeded data reaches" is unbounded for an S item; executor picks states and error forcing; read-only and support-mode setups may need `e2e/support/` changes outside files; list the route × state set. [no Q] | /ai-lab:plan |
| 3 | major | S5 | "`public/legal/` — cookie list correction if it differs" means editing the signed-off privacy notice (Q-107) without review; report a mismatch to the owner, or state the cookie-name list may be edited without legal review. [Q-107 settles the source, not edit rights] | /ai-lab:plan |
| 4 | minor | AC-3 | Manual audit "on staging", but staging exists only while created; Verification has no up/down step. [no Q] | /ai-lab:plan |
| 5 | minor | AC-4 | Preview is a sandboxed iframe axe cannot inject into and does not show the text part; fetch HTML from the preview endpoint, read the text part from GreenMail. [no Q] | /ai-lab:plan |
| 6 | minor | AC-2 | "Announced with their reason" needs a screen reader; name screen reader and browser. [no Q] | /ai-lab:plan |

Invented decisions: route × state matrix and error-state forcing; whether the legal cookie list may be edited; where the manual cookie audit runs; how email HTML and text part are checked.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
