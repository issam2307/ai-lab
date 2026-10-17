---
id: WI-021
type: work-item
status: draft
version: 0.1
depends_on: [WI-020, brief, design, ux, ADR-0002, ADR-0007, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-04
traces: [R-005, R-007, NFR-013, NFR-019, NFR-010, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, irreversible]
files: [backend/src/main/resources/db/migration/V021_1__policy.sql, backend/src/main/java/rd/book/policy/, backend/src/main/java/rd/book/rules/, backend/src/main/java/rd/book/client/, frontend/src/app/broker/clients/, e2e/tests/flow-04-clients-policies.spec.ts, backend/src/test/java/rd/book/policy/]
size: M
---

# WI-021: Let users create, edit and delete a client's policies

## Goal
Broker users keep each client's policies with the C-10 fields, insurer and policy type pass the one text rule, duplicates are refused or flagged by the ADR-0007 keys, and deleting a client deletes its policies.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-005 (fields, term default 12 months), R-007 (duplicate).
- [design § Book](../../03-design/design.md#book) — policy fields (number optional, Q-070), no notes or free-text field; insurer and policy type ≤ 60 characters with autocomplete from the tenant's values; `DPA_REQUIRED`; duplicate keys.
- [ADR-0007 Consequences](../../decisions/ADR-0007-import-pipeline.md#consequences) — the text rule (≤ 60 characters; no URL: `://`, `www.`, `@` or a `word.tld` token; no `%` or `€`; field code `TEXT_NOT_ALLOWED`) and the duplicate keys (full match `409 DUPLICATE_POLICY`, existing policy unchanged; fallback key with empty insurer or policy type → warning only).
- [design § Entities](../../03-design/design.md#entities) — `policy` fields incl. `renewal_status`; client table.
- [design § Pipeline and at-risk](../../03-design/design.md#pipeline-and-at-risk) — indexes `policy(tenant_id, renewal_date)` and `policy(tenant_id, renewal_status)`.
- [design § Resources](../../03-design/design.md#resources) — `GET/POST /clients/{id}/policies`, `GET/PUT/DELETE /policies/{id}`; [roles](../../03-design/design.md#roles-and-permissions) — as clients.
- [ux.md Flow 4](../../03-design/ux.md#flow-4--manage-clients-and-policies) — form rules, autocomplete, "Cette police existe déjà", "Une police semblable existe déjà".
- [WI-020](WI-020-clients.md) — client service, `ON DELETE CASCADE` rule, `policyCount`, `DpaGuard` use; [WI-019](WI-019-support-grant-clause.md) — policy text, `SupportSessionFixture`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-007, T-018.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Insurer and policy-type text and Duplicate keys (both defined here), DPA guard, Client-table grant clause, Policy cycle change event (WI-022 adds the publish to this item's date edit), Tenant RLS policy, Migration naming, API conventions and errors, Formats and language, E2E sign-in helper, Test registries.
- Planner decisions: `renewal_status` holds `TODO` (default), `REMINDER_SENT` or `LOST` ("renewed" is an outcome, WI-022). Only the renewal date is required (as at import, ADR-0007); `term_months` is a positive integer, default 12; premium ≥ 0 with two decimals, optional. Key values are normalised (trimmed, inner spaces collapsed, lowercased; empty equals empty). Duplicate keys apply on create and on edit (the policy itself excluded). A partial match saves and returns `warnings: [{code: "POSSIBLE_DUPLICATE"}]`. Autocomplete: `GET /api/v1/policies/values?field=insurer|policyType&q=` returns up to 20 of the tenant's distinct values (additive endpoint, same roles as `GET /policies/{id}`; not in design § Resources).

## Acceptance criteria
### AC-1: CRUD, DPA guard, isolation and cascade
- Given tenant A (DPA accepted) with a client, tenant C without DPA, and seeded tenant B
- When a user of A creates a policy with only a renewal date, then without one; reads, edits and deletes policies; calls B's client and policy IDs; deletes the client; a user of C creates a policy
- Then the first policy gets term 12 and `TODO`; the missing date gets `400 VALIDATION_FAILED`; B's IDs return `404` and nothing changes in B; deleting the client deletes its policies in the same transaction; C gets `409 DPA_REQUIRED`
- Verify: `PolicyIT` (cross-tenant cases, registry entries), `PolicyCascadeIT`

### AC-2: Insurer and policy-type rule
- Given "AXA", "Allianz IARD", a 60-character value, a 61-character value, "axa.fr", "www.axa", "a@b", "x://y", "10 %" and "50 €"
- When `TextRules` checks each, and a policy is saved with each as insurer and as policy type
- Then the first three pass; every other value gets `400 VALIDATION_FAILED` with field code `TEXT_NOT_ALLOWED` on that field
- Verify: `TextRulesTest`, `PolicyIT`

### AC-3: Duplicate keys
- Given policies of one client: one with insurer and number, one with insurer and type but no number, one with no number and no insurer
- When a policy matching each is created (the number case with different case and spaces), and another policy is edited into the first match
- Then the first two matches and the edit get `409 DUPLICATE_POLICY` and leave the existing policy unchanged; the match with an empty insurer saves with the `POSSIBLE_DUPLICATE` warning
- Verify: `DuplicateKeysTest`, `PolicyDuplicateIT`

### AC-4: Access rules and autocomplete
- Given an Admin, a Member, an Operator without and with a grant, an anonymous caller, and insurers in tenants A and B
- When each calls the policy endpoints and `GET /policies/values?field=insurer&q=al`
- Then Admin, Member and the Operator with a grant succeed, the Operator without a grant gets `403`, anonymous `401`; the values come from A only
- Verify: `RoleMatrixTest` rows; `PolicyValuesIT`

### AC-5: Policy screens and Flow 4 (policies)
- Given a user signed in through the helper on a client page
- When they add, edit and delete policies, use autocomplete, break the text rule, enter a duplicate and a partial duplicate, then delete the client
- Then policies list with `jj/mm/aaaa` and `1 234,56 €`; the form has no notes field and term pre-filled with 12; the rule message names the rule; "Cette police existe déjà" and the warning "Une police semblable existe déjà" show; the delete dialog gives the policy count
- Verify: `cd frontend && npm test` — `policy-form.spec.ts`; `cd e2e && npx playwright test tests/flow-04-clients-policies.spec.ts`

## Files / components
- `V021_1__policy.sql` — `policy` (`client_id` FK `ON DELETE CASCADE`, grant-clause policy, both indexes), grants, `-- DOWN:` block.
- `rd/book/policy/` — controller, service, entity, values endpoint.
- `rd/book/rules/` — `TextRules`, `DuplicateKeys` (reused by WI-024, WI-028).
- `rd/book/client/` — `policyCount` in the client response.
- `frontend/src/app/broker/clients/` — policy list on client detail, policy form.
- `e2e/tests/flow-04-clients-policies.spec.ts` — policy cases.
- `backend/src/test/java/rd/book/policy/` — tests above, registry entries, role rows.

## Out of scope
- Statuses, outcomes and `PolicyCycleChanged` (WI-022); import (WI-023, WI-024); read-only refusals (WI-039).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest`, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-04-clients-policies.spec.ts` — green.

## Rollback
Revert and run the `-- DOWN:` block of `V021_1` (drops `policy`); only staging fake data exists. Deleted policies are not restored by rollback. Under 15 minutes.
