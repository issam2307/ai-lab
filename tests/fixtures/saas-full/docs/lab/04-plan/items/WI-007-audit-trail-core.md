---
id: WI-007
type: work-item
status: draft
version: 0.1
depends_on: [WI-005, design, ADR-0002, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-03
traces: [NFR-007, NFR-038, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/resources/db/migration/V007_1__audit.sql, backend/src/main/java/rd/audit/AuditEvent.java, backend/src/main/java/rd/audit/AuditMeta.java, backend/src/main/java/rd/audit/AuditWriter.java, backend/src/main/java/rd/audit/OperatorAuditWriter.java, backend/src/test/java/rd/audit/]
size: M
---

# WI-007: Build the append-only audit trail and its writers

## Goal
Tenant events, Operator events on a tenant and Operator-global events each have one writer, land in the right table and tenant, carry IDs, counts and dates only, and cannot be changed by the runtime role.

## Context
- [design § Audit](../../03-design/design.md#audit) — `audit_event` (tenant-scoped) and `operator_audit_event` (Operator-global, no RLS); `rd_app` has INSERT and SELECT only; meta holds IDs, counts and dates.
- [design § Entities](../../03-design/design.md#entities) — fields of both tables (`actor_type` `user`/`operator`/`system`/`client`, `actor_id`, `action`, `target_type`, `target_id`, `meta`, `ip`, `at`).
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — `OperatorAuditWriter` sets `app.tenant_id` to the target tenant so `WITH CHECK` passes; Operator-global events go to `operator_audit_event`.
- [ADR-0012 Consequences](../../decisions/ADR-0012-operator-data-return-export.md#consequences) — the export event's meta also holds a request reference and an object key.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-028, T-054.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Audit writers (defined here), Tenant RLS policy, Migration naming.

## Acceptance criteria
### AC-1: Tenant events
- Given a user of tenant A acting under `TenantContext`
- When `AuditWriter` records an action
- Then one `audit_event` row exists in A with actor, action, target, meta, IP and timestamp
- Verify: `AuditWriterIT`

### AC-2: Operator events land in the target tenant only
- Given an Operator context and target tenant B
- When `OperatorAuditWriter` records an action on B, then tries an insert while another tenant is set
- Then the row lands in B's `audit_event` with `actor_type operator`, and the mismatched insert fails; an Operator-global action lands in `operator_audit_event`
- Verify: `OperatorAuditWriterIT` (T-054 cross-tenant case)

### AC-3: Append-only
- Given rows in both tables
- When `rd_app` runs UPDATE or DELETE on either table
- Then both statements fail with a permission error
- Verify: `AuditAppendOnlyIT`

### AC-4: Meta holds no client values
- Given the `AuditMeta` builder
- When a writer adds meta
- Then it accepts only UUIDs, numbers, dates, enum codes and the two ADR-0012 fields (request reference, object key), so no client field value can be passed
- Verify: `AuditMetaTest`; code review note in evidence (D13)

## Files / components
- `V007_1__audit.sql` — both tables, `audit_event` policy, INSERT and SELECT grants only.
- `AuditEvent.java` — entity; `AuditMeta.java` — typed meta builder.
- `AuditWriter.java`, `OperatorAuditWriter.java` — the writers (Operator-global writes included in the latter).
- `backend/src/test/java/rd/audit/` — tests above.

## Out of scope
- The views (WI-016); the > 12-month purge as `rd_owner` (WI-043); each feature's own audited actions (their items, D12).

## Verification
1. `cd backend && ./mvnw verify` — `AuditWriterIT`, `OperatorAuditWriterIT`, `AuditAppendOnlyIT`, `AuditMetaTest`, `SchemaTest` green.

## Rollback
Revert and run the `-- DOWN:` block of `V007_1`; only test and staging rows exist at this stage. Under 15 minutes.
