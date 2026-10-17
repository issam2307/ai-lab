---
id: WI-032
type: work-item
status: draft
version: 0.1
depends_on: [WI-024, WI-027, WI-028, WI-031, WI-033, brief, nfr, design, ux, ADR-0002, ADR-0005, ADR-0007, ADR-0009, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-07
traces: [R-014, NFR-014, NFR-023, NFR-007, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, irreversible]
files: [backend/src/main/java/rd/reminders/objection/, backend/src/main/resources/templates/objection/, backend/src/main/resources/static/objection/, backend/src/main/java/rd/importing/rows/, frontend/src/app/broker/audit/action-labels.ts, e2e/tests/flow-07-objection.spec.ts, backend/src/test/java/rd/reminders/objection/]
size: M
---

# WI-032: Let a client object through the reminder link or one-click unsubscribe

## Goal
A reminder's recipient objects without login or JavaScript; on confirmation or one-click unsubscribe the address is suppressed for that brokerage, its clients are marked objected, their open items are removed, and later imports and batches keep the address out.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-014 (link in every email, excluded from all future batches of that brokerage).
- [design § Reminders](../../03-design/design.md#reminders) — Objection: `/o/{token}` server-rendered, no login, no JavaScript; `GET` changes nothing; confirming or the one-click `POST`, in one transaction, inserts `suppression`, marks every client of that tenant with that address objected, removes their `PROPOSED`/`QUEUED` items, writes an audit event (actor `client`) and a privacy-journal entry.
- [design § Public endpoints](../../03-design/design.md#public-endpoints) — `GET/POST /o/{token}`, no session.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — tenant-bound token on `reminder_item.objection_token_hash`, tenant from the prefix (scope `public`), swap test (T-036).
- [ADR-0005 Consequences](../../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) — `List-Unsubscribe-Post: List-Unsubscribe=One-Click` (the mail client posts `List-Unsubscribe=One-Click` to the same URL).
- [ADR-0007 Consequences](../../decisions/ADR-0007-import-pipeline.md#consequences) — a suppressed address is imported with the client marked objected; [ux.md Flow 3](../../03-design/ux.md#flow-3--import-a-spreadsheet) — flag reason "Adresse ayant demandé à ne plus recevoir de rappels".
- [ADR-0009 Consequences](../../decisions/ADR-0009-environments-backup-restore.md#consequences) — journal entry `objection`: tenant ID, email HMAC, key ID.
- [ux.md Flow 7](../../03-design/ux.md#flow-7--client-objection) — page, confirmation and invalid-link texts; UX-10 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-014 (effect within 1 minute, survives edits and re-imports; E2E object → re-import → prepare → absent).
- [WI-011](WI-011-operator-creates-tenant.md) — `TenantBoundToken`; [WI-027](WI-027-suppression-seed.md) — `SuppressionService`; [WI-031](WI-031-batch-approval-validity.md) — `ItemRemoval.forClients`; [WI-024](WI-024-import-preview-commit.md) — `RowCheck` list; [WI-008](WI-008-journal-jobs-storage.md) — `JournalWriter`; [WI-033](WI-033-send-worker.md) — creates the tokens and sends the email the E2E follows.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-014, T-036, T-043.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Objection token lifecycle (resolved here), Suppression hash, Privacy journal (`objection`), Item removal, Audit writers, Tenant-bound token, Client-table grant clause, Formats and language, Test registries.
- Planner decisions: the address objected is the item's `recipient_email`. A confirm is the form `POST` from the page; a `POST` whose body is `List-Unsubscribe=One-Click` is the one-click case and answers `200` with the confirmation page. `/o/**` is outside CSRF protection (no session, no cookie). An unknown, malformed or deleted token answers `404` with the invalid-link page. A repeated objection writes nothing new and shows the confirmation. Audit action `OBJECTION_RECORDED` (actor `client`, target the item, meta: count of clients marked), label "Opposition d'un client". Pages use a same-origin stylesheet in `static/objection/` (CSP `default-src 'self'`), `lang="fr"`, no script. The import `RowCheck` flags a row whose address matches `SuppressionService`, imports it, and sets `objected_at` on its client (new or matched) at commit.

## Acceptance criteria
### AC-1: The page changes nothing until confirmed
- Given a sent item of tenant A with its token, and the same random part with tenant B's prefix
- When `GET /o/{token}` is called, then with the swapped and an unknown token
- Then the page shows the brokerage name and "Vous ne recevrez plus de rappels d'échéance de la part de <cabinet>." with "Confirmer", contains no `<script>`, and no row changes; the other two get `404` with "Ce lien n'est plus valide. Contactez votre courtier pour toute demande."
- Verify: `ObjectionPageIT` (T-014, T-036 swap); `EndpointInventoryTest` entries

### AC-2: Confirmation and one-click take effect at once
- Given clients of A with the item's address (two, different case), each with a `PROPOSED` or `QUEUED` item, and a client of B with the same address
- When the form `POST` runs; in a second case the one-click `POST`; then either is repeated
- Then in one transaction: one `suppression` row in A, both A clients `objected_at`, their open items `REMOVED` (`OBJECTED`), one audit event (actor `client`), one `objection` journal entry with HMAC and key ID only; the confirmation shows "C'est noté. Pour toute question, contactez directement <cabinet> : <reply-to>."; B is unchanged; the repeat adds nothing
- Verify: `ObjectionIT` (cross-tenant case, audit row, journal row)

### AC-3: Imports keep the objection
- Given an import file of A with two rows carrying A's suppressed address (case variant): one for a new client, one matching an existing client without `objected_at`; and the same file imported in tenant B
- When each file is previewed and committed
- Then in A both rows are flagged "Adresse ayant demandé à ne plus recevoir de rappels", imported, and both clients are `objected_at`; in B nothing is flagged
- Verify: `ImportSuppressionIT`

### AC-4: Flow 7 and NFR-014 end to end (UX-10)
- Given local Compose with GreenMail, a user signed in through the helper, and a policy due within the lead time
- When the batch is approved and sent, the recipient opens the email's link with JavaScript disabled, confirms, the user re-imports the client's row and refreshes the batch
- Then the page loads without login, the confirmation shows, the import flags the row, the client shows "Opposition", and the client is absent from the new batch; the Admin audit log shows "Opposition d'un client"
- Verify: `cd e2e && npx playwright test tests/flow-07-objection.spec.ts`

## Files / components
- `rd/reminders/objection/` — `/o/{token}` controller and objection service.
- `templates/objection/` — page, confirmation, invalid link; `static/objection/` — stylesheet.
- `rd/importing/rows/` — suppression `RowCheck`.
- `frontend/src/app/broker/audit/action-labels.ts` — the objection label.
- `e2e/tests/flow-07-objection.spec.ts` — Flow 7 and NFR-014.
- `backend/src/test/java/rd/reminders/objection/` — tests above (import case included).

## Out of scope
- Token creation and the email headers (WI-033, WI-028); complaints as objections (legal review, C-03); replaying objections after a restore (WI-045).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `EndpointInventoryTest` green.
2. `cd e2e && npx playwright test tests/flow-07-objection.spec.ts` — green.

## Rollback
Revert the commit; no schema change. Objections already recorded are kept on purpose (NFR-014, irreversible by design); never delete `suppression` rows to undo a release. Under 10 minutes.
