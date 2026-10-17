---
id: WI-020
type: work-item
status: draft
version: 0.1
depends_on: [WI-008, WI-018, WI-019, brief, design, ux, ADR-0002, ADR-0007, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-04
traces: [R-004, R-015, NFR-010, NFR-013, NFR-016, NFR-023, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, irreversible]
files: [backend/src/main/resources/db/migration/V020_1__client.sql, backend/src/main/java/rd/book/client/, backend/src/main/java/rd/book/email/, frontend/src/app/broker/clients/, e2e/tests/flow-04-clients-policies.spec.ts, backend/src/test/java/rd/book/client/, backend/src/test/java/rd/book/email/]
size: M
---

# WI-020: Let users create, edit, search and delete clients

## Goal
Broker users keep their clients (C-10 fields only) with a checked email status, cannot add clients before the DPA is accepted, and deleting a client removes it at once with a privacy-journal entry.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-004 (name, email, phone, postal address), R-015 (bounced and complained shown, excluded until the address is corrected).
- [design § Book](../../03-design/design.md#book) — client fields; email check on entry or edit (syntax and MX, DNS timeout counts as valid, `ok` / `missing`); "corrected" means the normalised value changed; `DPA_REQUIRED`; deleting a client deletes its policies and reminder items in one transaction and writes a privacy-journal entry.
- [design § Entities](../../03-design/design.md#entities) — `client` fields incl. `email_status`, `objected_at`; `client` is a client table.
- [design § Resources](../../03-design/design.md#resources) — `GET/POST /clients`, `GET/PUT/DELETE /clients/{id}`; [roles](../../03-design/design.md#roles-and-permissions) — Admin, Member and Operator with a grant ✔, Operator without ✘.
- [ADR-0007 Consequences](../../decisions/ADR-0007-import-pipeline.md#consequences) — DNS lookups with a 2 s timeout, a timeout counts as valid (same timeout here).
- [ux.md Flow 4](../../03-design/ux.md#flow-4--manage-clients-and-policies) — list with search, badges, form, error texts, delete dialog, empty state; [Flow 1](../../03-design/ux.md#flow-1--first-sign-in-and-mfa-enrolment) — the DPA empty-state message.
- [WI-018](WI-018-dpa-acceptance-legal-pages.md) — `DpaGuard`, `shared/dpa/` status service; [WI-019](WI-019-support-grant-clause.md) — client-table policy text, `SupportSessionFixture`; [WI-008](WI-008-journal-jobs-storage.md) — `JournalWriter`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-007.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Email status (defined here), DPA guard, Client-table grant clause, Privacy journal (`client_deleted`), Tenant RLS policy, Migration naming, API conventions and errors, SPA routes, Formats and language, E2E sign-in helper, Test registries.
- Planner decisions: addresses are stored normalised (trimmed, lowercased). `EmailValidator` (syntax, then MX through an `MxResolver` port with a DNS implementation and a test stub, 2 s timeout) is reused by WI-024. `GET /clients?q=` matches name or email (case-insensitive, contains); sort key `name`. Phone accepts digits, spaces, `+` and `.` (as WI-017); text fields ≤ 200 characters. Edits never change `objected_at` (the suppression check at save is WI-027). Every later table holding a `client_id`, `policy_id` or reminder item ID references it `ON DELETE CASCADE`, so deleting the client row removes its policies, outcomes and reminder items in the same transaction. `GET /clients/{id}` returns `policyCount` (0 until WI-021 fills it).

## Acceptance criteria
### AC-1: Email status on save
- Given an Admin of tenant A and an `MxResolver` stub (domain with MX, without MX, timing out)
- When clients are saved with a valid address, an invalid syntax, a domain without MX, a timing-out domain and no address; and a `bounced` client is saved with the same address (case and space variants), then with a new one
- Then valid and timing-out addresses give `ok`, no address gives `missing`, the two invalid cases get `400 VALIDATION_FAILED` with field `email` code `EMAIL_INVALID` and save nothing; the same address keeps `bounced`, the new one sets `ok`
- Verify: `ClientEmailIT`, `EmailValidatorTest`

### AC-2: CRUD, DPA guard and tenant isolation
- Given tenant A with an accepted DPA, tenant C without, and seeded tenant B
- When a user of A lists, searches, reads and edits clients and calls B's client ID with `GET`, `PUT` and `DELETE`; a user of C creates a client
- Then A sees only A's clients, paged `{items, page, size, total}`; B's ID returns `404` and nothing changes in B; C gets `409 DPA_REQUIRED`
- Verify: `ClientIT` (cross-tenant cases, registry entries)

### AC-3: Deletion
- Given a client of A
- When it is deleted, and in a second case the transaction is forced to fail after the delete
- Then the row is gone at once with a `client_deleted` journal entry holding its ID in the same transaction, and `GET` returns `404`; the failed case leaves both unchanged
- Verify: `ClientDeletionIT` (later items add their own cascade tests)

### AC-4: Access rules
- Given an Admin, a Member, an Operator without and with a grant (`SupportSessionFixture`), and an anonymous caller
- When each calls every `/clients` endpoint
- Then Admin, Member and the Operator with a grant succeed; the Operator without a grant gets `403` and, reading `client` in that context, zero rows; anonymous gets `401`
- Verify: `RoleMatrixTest` rows; `ClientOperatorScopeIT`

### AC-5: Client screens and Flow 4 (clients)
- Given a user signed in through the helper
- When they open the empty list, add, search, open, edit and delete a client, enter an invalid address, re-save a bounced address, and an Admin of a tenant without DPA opens the list
- Then the Flow 4 texts show: "Aucun client pour l'instant" with "Importer un fichier" and "Ajouter un client", "Adresse e-mail invalide", text badges "Rebond", "Plainte", "Opposition", "Sans e-mail", "Modifiez l'adresse pour la réactiver", "Supprimer <nom> et ses N polices ? Cette action est définitive."; without DPA "Ajouter un client" is disabled with the Flow 1 message; axe finds no violation on client detail (UX-13)
- Verify: `cd frontend && npm test` — `clients.spec.ts`; `cd e2e && npx playwright test tests/flow-04-clients-policies.spec.ts`

## Files / components
- `V020_1__client.sql` — `client` with the grant-clause policy, grants, `-- DOWN:` block.
- `rd/book/client/` — controller, service, entity.
- `rd/book/email/` — `EmailValidator`, `MxResolver`.
- `frontend/src/app/broker/clients/` — list, detail, form, delete dialog.
- `e2e/tests/flow-04-clients-policies.spec.ts` — client cases (WI-021, WI-022 add theirs).
- `backend/src/test/java/rd/book/client/`, `backend/src/test/java/rd/book/email/` — tests above, registry entries, role rows.

## Out of scope
- Policies (WI-021); suppression check at save (WI-027); objections (WI-032); setting `bounced` / `complained` (WI-035); read-only refusals (WI-039); per-request audit under a grant (WI-040).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest` (grant clause on `client`), `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-04-clients-policies.spec.ts` — green.

## Rollback
Revert and run the `-- DOWN:` block of `V020_1` (drops `client`); only staging fake data exists. Client deletion itself is meant to be final (NFR-016) and is not undone by rollback. Under 15 minutes.
