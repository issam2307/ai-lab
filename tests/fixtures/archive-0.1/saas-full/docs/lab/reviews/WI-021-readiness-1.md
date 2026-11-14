---
id: WI-021-readiness-1
type: review
subject: WI-021
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0007@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-021#1c42efe6]
date: 2026-10-17
---

# readiness review — WI-021

## Verdict
CONCERNS — deliverable, but large for one session; AC-3 can pass with the wrong duplicate scope; the text rule's "word.tld" pattern is undefined.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | CRUD, `TextRules`, `DuplicateKeys` on create and edit, a values endpoint with autocomplete UI, cascade, client-detail changes and an E2E; likely > ≈500 lines. [no Q] | /ai-lab:plan: split out the rules or the autocomplete |
| 2 | major | AC-3 | ADR-0007 key `(insurer, policy_number)` applies tenant-wide; AC-3 uses one client, so a per-client check passes. [no Q] | /ai-lab:plan: add same insurer and number on another client → `409` |
| 3 | major | S5, AC-2 | "`word.tld` token" pattern undefined; dotted abbreviations in real insurer names ("S.A.", "Cie.") could be refused at entry and import (WI-024 reuse). [no Q] | /ai-lab:plan: state the regex and test real dotted names; /ai-lab:change-request if the ADR rule must change |
| 4 | minor | S5 | Policy-number length and characters (D14), upper bounds for term and premium, whether `PUT` may move a policy to another client not stated. [no Q] | /ai-lab:plan |

Invented decisions: the `word.tld` regex; policy-number limits; term and premium bounds; whether `client_id` can change.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
