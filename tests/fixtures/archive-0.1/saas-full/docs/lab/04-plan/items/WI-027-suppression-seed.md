---
id: WI-027
type: work-item
status: draft
version: 0.1
depends_on: [WI-011, WI-020, design, nfr, ADR-0002, ADR-0010, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-07
traces: [R-014, NFR-014, NFR-016, NFR-041, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, intent-gap]
files: [backend/src/main/resources/db/migration/V027_1__suppression.sql, backend/src/main/java/rd/reminders/suppression/, backend/src/main/java/rd/book/client/, ops/suppression-seed/hmac-file.sh, ops/suppression-seed/load.sh, backend/src/test/java/rd/reminders/suppression/]
size: S
---

# WI-027: Add the suppression list and the concierge objection seed

## Goal
Objected addresses are kept per brokerage as keyed HMACs matched under every key in use, a client saved with a suppressed address is marked objected, and the concierge pilots' objections can be turned into HMACs and loaded into their tenant before the first Admin invitation.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-014 (client excluded from all future batches of that brokerage).
- [design § Reminders](../../03-design/design.md#reminders) — suppression hash `HMAC-SHA256(SUPPRESSION_KEY[key_id], tenant_id || lowercase(trim(email)))`, checked at preparation, approval, send, client save and import; concierge objections seeded at tenant creation.
- [design § Secrets and keys](../../03-design/design.md#secrets-and-keys) — no re-hashing: each row stores its `key_id`, checks compute the HMAC under every key ID present; the key exists before the concierge seed.
- [design § Entities](../../03-design/design.md#entities) — `suppression` fields (client table), kept until the tenant is deleted.
- [ADR-0010 Consequences](../../decisions/ADR-0010-concierge-test-mailer.md#consequences) — the seed: assigned tenant UUID, HMAC file kept encrypted in the bucket, loaded from the `ops` container as `rd_owner` before the first Admin invitation (an NFR-039 session), file deleted once seeded, equality test between script and app.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — `rd_owner` seeds suppression in the `ops` container.
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-014 (objection survives edits and re-imports), NFR-016 (only the hash remains after deletion), NFR-041.
- [WI-020](WI-020-clients.md) — client service (save hook), `objected_at`; [WI-011](WI-011-operator-creates-tenant.md) — tenant `PENDING`; [WI-008](WI-008-journal-jobs-storage.md) — `KeyRing` key-setting format.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-048, T-050.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Suppression hash (defined here), Config keys (`SUPPRESSION_KEY` entries), Client-table grant clause, Tenant RLS policy, Migration naming, Test registries.
- Planner decisions: the HMAC input is the tenant UUID as lowercase canonical text immediately followed by the trimmed, lowercased address, UTF-8; the output is lowercase hex. New rows use the current (first) key; a check matches `(key_id, email_hmac)` for each configured key. The HMAC file holds one `key_id;hmac` line per address. `hmac-file.sh <tenant-uuid> <addresses-file>` writes it from `SUPPRESSION_KEY`; `load.sh <tenant-uuid> <hmac-file>` inserts the rows as `rd_owner`, skips existing ones, prints counts only, and refuses a tenant that does not exist or is not `PENDING`. Neither script prints an address. WI-043 adds both to the `ops` image. A client saved (created or edited) with a suppressed address gets `objected_at`; saves never clear it.
- Timing: [NEEDS CLARIFICATION: ADR-0010 has the HMAC file made before the concierge data's deletion deadline (30 days after 2026-11-30), but this item is in wave 14, weeks after coding starts. Does the owner write and run `hmac-file.sh` before that date as a concierge operation outside the backlog (this item then tests it unchanged and adds the loader), or is that script pulled ahead of wave 14?]

## Acceptance criteria
### AC-1: Hash and multi-key matching
- Given `SUPPRESSION_KEY` with key k2 (current) and k1, an address of tenant A stored under k1 and another under k2
- When `SuppressionService` checks both addresses with case and space variants, adds a new address, and checks A's address under tenant B
- Then both stored addresses match, the new row is stored under k2, and B finds no match
- Verify: `SuppressionHashTest` (fixed vectors), `SuppressionServiceIT` (cross-tenant case)

### AC-2: Table isolation
- Given suppression rows in A and B, and an Operator context without a grant on A
- When `suppression` is read under A, under B and in that Operator context
- Then each tenant sees only its rows and the Operator sees none
- Verify: `SuppressionServiceIT`; `SchemaTest` (grant clause on `suppression`)

### AC-3: Client save marks objected
- Given an address suppressed in A
- When a client of A is created with it, another client of A is edited to it, a client of B is created with it, and the first client is then edited to a new address
- Then both clients of A get `objected_at`, B's client does not, and the last edit keeps `objected_at`
- Verify: `ClientSuppressionIT`

### AC-4: Seed scripts
- Given test addresses, a test `SUPPRESSION_KEY`, a `PENDING` tenant A and a `FREE_PERIOD` tenant on local Compose
- When `hmac-file.sh` runs and its lines are compared with `SuppressionHash`; `load.sh` runs twice for A, then for the `FREE_PERIOD` tenant and for an unknown UUID
- Then every line equals the app's HMAC; the first load inserts the rows and prints the count, the second inserts none; the other two runs are refused; no address appears in any output
- Verify: `SeedHmacEqualityTest` (runs the script); manual `load.sh` runs on local Compose, output in evidence

## Files / components
- `V027_1__suppression.sql` — `suppression` (grant-clause policy, unique `(tenant_id, key_id, email_hmac)`), grants, `-- DOWN:` block.
- `rd/reminders/suppression/` — `SuppressionHash`, `SuppressionService`.
- `rd/book/client/` — suppression check on save.
- `ops/suppression-seed/hmac-file.sh`, `ops/suppression-seed/load.sh` — seed scripts.
- `backend/src/test/java/rd/reminders/suppression/` — tests above.

## Out of scope
- The objection page and one-click unsubscribe (WI-032); the checks at preparation, approval and send (WI-029, WI-031, WI-033) and at import (WI-032's `RowCheck`); the NFR-041 deletion record and the production key generation (owner, documents); packaging in the `ops` image (WI-043).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest` green.
2. Local Compose: AC-4 `load.sh` runs, output in evidence.

## Rollback
Before any pilot is seeded: revert and run the `-- DOWN:` block of `V027_1`. Once a pilot is seeded, never drop `suppression` (objections would be lost, NFR-014): revert the code only and keep the table, or forward-fix. Under 15 minutes.
