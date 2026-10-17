---
id: WI-007-readiness-1
type: review
subject: WI-007
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0012@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-007#ab584602]
date: 2026-10-17
---

# readiness review — WI-007

## Verdict
CONCERNS — deliverable, but how `OperatorAuditWriter` switches the tenant inside the caller's transaction and the format of ADR-0012's request reference are left to the executor (T-054, AC-4).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | WI-005's wrapper sets the tenant at connection checkout only; the item must say how the writer sets `app.tenant_id` mid-transaction (transaction-local `set_config` plus direct insert, or a new connection that commits even on rollback), whether the previous value is restored, and how it coexists with `@TenantId`. [no Q] | /ai-lab:plan |
| 2 | major | AC-4 | ADR-0012's `--request <support-thread-ref>` has no format; an unconstrained string lets a client value through, so `AuditMeta` cannot enforce AC-4; define pattern and length, plus `tenants/<uuid>/exports/<run>.zip`. [no Q] | /ai-lab:plan |
| 3 | minor | AC-1 / D7 | No tenant-B assertion (row invisible under B, writer under A cannot reach B); use `TwoTenantFixture`. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | Source of `ip` (depends on WI-006 #3 forwarded-header trust) and `actor_id` for `system` and `client` actors not recorded. [no Q] | /ai-lab:plan |

Invented decisions: tenant-switch mechanism and transaction behaviour of `OperatorAuditWriter`; request-reference format; `actor_id` for system and client actors; IP source.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
