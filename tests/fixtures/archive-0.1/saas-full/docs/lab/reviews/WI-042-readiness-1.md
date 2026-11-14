---
id: WI-042-readiness-1
type: review
subject: WI-042
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0006@1.0, ADR-0009@1.0, ADR-0012@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-042#8deba237]
date: 2026-10-17
---

# readiness review — WI-042

## Verdict
CONCERNS — irreversible and wide: three capabilities in one M item, the deletion test can pass while a table is missed, and Rollback has no recovery path for a wrong deletion.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | Closure, deletion date and an irreversible deletion job with migration and E2E; split `TenantDeletion`, the `account-lifecycle` job and `V042_1` into their own item for separate review and owner approval. [no Q] | /ai-lab:plan |
| 2 | major | AC-3 / S5 | "Deletes every row of the tenant's tables" leaves enumeration to the executor; AC-3 seeds only some tables (`renewal_outcome`, `import_job`, `invitation`, `recovery_code`, `reminder_batch` unnamed); state that job and test enumerate every `tenant_id` table from the catalog and assert zero rows except `audit_event`. [no Q] | /ai-lab:plan |
| 3 | major | risk | Rollback says journal replay re-applies a deletion "by design", so a wrong deletion is unrecoverable; state the manual path (restore and skip that tenant's `tenant_deleted` entry, needs WI-045/ADR-0009 support) or record it as accepted; make the job guard explicit (only `READ_ONLY` with `deletion_due_at ≤ now`). [no Q] | /ai-lab:plan; /ai-lab:change-request if ADR-0009's replay must support a skip |
| 4 | minor | S5 | Entities keep `support_grant` 12 months while deletion removes every tenant row except `audit_event`; say outright that grants are deleted. [no Q] | /ai-lab:plan |
| 5 | minor | Rollback | `V042_1` DOWN block must revoke only the DELETE privileges it added (e.g. `client` already has DELETE for NFR-016); name the tables. [no Q] | /ai-lab:plan |
| 6 | minor | AC-4 | Flow 14's "confirmation naming the brokerage" for "Date de suppression" not asserted. [no Q] | /ai-lab:plan |

Invented decisions: tenant table enumeration for deletion; job selection guard (implied only); recovery from a wrong deletion; table list in `V042_1` grants.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
