---
id: WI-030-readiness-1
type: review
subject: WI-030
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0004@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-030#12016884]
date: 2026-10-17
---

# readiness review — WI-030

## Verdict
CONCERNS — the removal rule contradicts itself and the axe criterion's Verify cannot prove it.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 / AC-1 | "Only for a `PROPOSED` item of a `DRAFT` batch (otherwise `404`) and idempotent" conflict on the second DELETE; AC-1 calls twice without stating the second status. [no Q] | /ai-lab:plan: e.g. "`REMOVED` item in a `DRAFT` → 204, no change; other states → 404", asserted in AC-1 |
| 2 | major | AC-4 | "axe finds no violation" verified with `npm test`, but only `@axe-core/playwright` is declared and D17 puts axe in Playwright; UX-13 keyboard half uncovered. [no Q] | /ai-lab:plan: move axe and keyboard check to `flow-05-batch.spec.ts` |
| 3 | minor | S5 | `GET /batches/{id}` returns items with state, reason and `sent_at` but no client or policy fields; executor chooses the personal-data columns (visible to Operators with a grant). [no Q] | /ai-lab:plan: list the detail fields |
| 4 | minor | DoR R3 / AC-2 | Preview evidence waits on WI-028's wording. [Q-106 resolves location; text due 2026-10-30] | none beyond applying Q-106 to WI-028 |

Invented decisions: status of a repeated DELETE; item fields in batch history.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
