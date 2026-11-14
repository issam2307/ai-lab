---
id: WI-039-readiness-1
type: review
subject: WI-039
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0004@1.0, ADR-0006@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-039#40cbcd9e]
date: 2026-10-17
---

# readiness review — WI-039

## Verdict
CONCERNS — deliverable, but the read-only filter cannot see the tenant of a token-resolved route, so invitation acceptance would not be refused as Q-110 requires.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 / AC-2 | Filter refuses only requests of a `READ_ONLY` context tenant and runs after `TenantContext` filters; `POST /invitations/{token}` resolves the tenant in the handler from the token prefix (ADR-0002), so the filter never sees it; Q-110's Supersedes line keeps invitation acceptance refused; mechanism undecided (e.g. handler checks `access_state`), its file not listed, AC-2 cannot reach it with a session. [Q-110 resolves the rule, not the mechanism] | /ai-lab:plan |
| 2 | minor | S5 | Unknown `reason` value and disallowed transition mixed; only `state`/`TRANSITION_NOT_ALLOWED` given. [no Q] | /ai-lab:plan |
| 3 | minor | AC-4 | Contract says an Operator in support mode gets the grant tenant's `account` on `/me`; no AC. [no Q] | /ai-lab:plan |
| 4 | minor | S1 | Five ACs across backend, filter, `/me`, SPA service and directive, banner, Operator screen, labels for three items and an E2E; top of M even after the Q-104 split (WI-049). [Q-104] | — (watch size) |

Invented decisions: how a token-resolved write (invitation acceptance) is refused; field and code for an unknown reason.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
