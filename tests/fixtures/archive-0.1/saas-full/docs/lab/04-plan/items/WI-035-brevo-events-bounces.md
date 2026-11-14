---
id: WI-035
type: work-item
status: draft
version: 0.1
depends_on: [WI-033, brief, nfr, design, ADR-0002, ADR-0004, ADR-0005, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-08
traces: [R-015, R-008, NFR-027, NFR-023, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, external-party]
files: [backend/src/main/resources/db/migration/V035_1__email_event.sql, backend/src/main/java/rd/sending/events/, backend/src/test/java/rd/sending/events/, backend/src/test/resources/brevo/]
size: M
---

# WI-035: Ingest Brevo events and record bounces and complaints

## Goal
Brevo's delivery, bounce, complaint and block events reach the right tenant's item and client through the authenticated webhook, bounced and complained addresses are excluded until corrected, and events without a usable reference are kept pseudonymised for the Operators only.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-015 (recorded on the client, shown, excluded until corrected), R-008.
- [ADR-0005 Consequences](../../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) — events `hard_bounce`, `spam`, `delivered`, `invalid_email`, `blocked`; secret header and secret path; the mapping (delivered → `DELIVERED`; hard bounce or invalid → `BOUNCED`, client `bounced`; spam → client `complained`; blocked → `BOUNCED` with reason blocked, client `bounced`, not in the bounce rate; no parsable `X-RD-Item` → `unmatched_email_event`, address as HMAC only); only this adapter names Brevo.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — Brevo webhook row: tenant from the `X-RD-Item` prefix (scope `system`), item updated under RLS, swap test (T-037); `unmatched_email_event` is Operator-global.
- [ADR-0004 Consequences](../../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) — `UNKNOWN` items resolved by events whenever they arrive.
- [design § Entities](../../03-design/design.md#entities) — `email_event` (client table) and `unmatched_email_event` fields, 35 days; [§ Book](../../03-design/design.md#book) — "corrected" = normalised address changed.
- [design § Public endpoints](../../03-design/design.md#public-endpoints) — `POST /webhooks/brevo/{secret}`; [§ Data protection](../../03-design/design.md#data-protection) — the secret path is never logged.
- Brevo payload fields: [Brevo transactional webhooks](https://developers.brevo.com/docs/transactional-webhooks) (event name, email, date, `X-Mailin-custom`); the test fixtures copy the documented samples.
- [WI-022](WI-022-renewal-status.md) — `RenewalStatusService.applyItemState`; [WI-020](WI-020-clients.md) — `ON DELETE CASCADE` rule, `email_status`; [WI-027](WI-027-suppression-seed.md) — `SuppressionService` key handling.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-013, T-037, T-040.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Email event hook (defined here), Provider reference, Email status, Item states and policy status, Reminder tables, Client-table grant clause, Tenant RLS policy, Migration naming, Config keys (`BREVO_WEBHOOK_PATH_SECRET`, `BREVO_WEBHOOK_HEADER_SECRET`), Test registries.
- Planner decisions: the secret header is `X-RD-Webhook-Secret`; path and header are compared in constant time and either mismatch answers `404` with nothing stored. Every matched event writes one `email_event` (type as received; unique `(item_id, type)`, a repeat is ignored). Item transitions apply from `SENT` or `UNKNOWN` (delivered → `DELIVERED`, bounce → `BOUNCED`) and from `DELIVERED` (bounce → `BOUNCED`); `BOUNCED` is final; a `blocked` item gets `last_error_code = BLOCKED`. Leaving `UNKNOWN` clears `uncertain_since`. `BOUNCED` calls `applyItemState(…, BOUNCED)`. The client status changes only while the client's current address equals the item's `recipient_email`. Unmatched events store `email_hmac = HMAC-SHA256(current SUPPRESSION_KEY, lowercase(trim(email)))` in lowercase hex. After commit the handler publishes `EmailEventRecorded(tenantId or null, type)`. The answer is `200` for any authenticated event.

## Acceptance criteria
### AC-1: Webhook authentication
- Given a valid event payload
- When it is posted with a wrong path secret, a wrong or missing header secret, and both right
- Then the first two get `404` and store nothing; the last gets `200` with no session or CSRF token needed; logs show the route template only
- Verify: `BrevoWebhookAuthIT`; `RoleMatrixTest` row (public route)

### AC-2: Event mapping
- Given items of tenant A in `SENT`, `UNKNOWN` (with `uncertain_since`) and `DELIVERED`, their clients `ok`
- When `delivered`, `hard_bounce`, `invalid_email`, `spam` and `blocked` events arrive for them, one of them twice
- Then items and clients follow the ADR-0005 mapping and the planner rules, bounced items' policies return to "to do" through `applyItemState`, the `UNKNOWN` item leaves that state, one `email_event` row per item and type exists, and `EmailEventRecorded` is published after commit
- Verify: `BrevoEventMappingIT` (sample payloads)

### AC-3: Tenant resolution and unmatched events (T-037)
- Given items in tenants A and B
- When an event carries B's prefix with A's item ID, another has no or a malformed `X-Mailin-custom`
- Then neither tenant changes; both land in `unmatched_email_event` with type, time and HMAC only (no address); no Admin endpoint returns them
- Verify: `BrevoWebhookTenantIT`; `EndpointInventoryTest` entry

### AC-4: Exclusion until corrected (R-015)
- Given a client of A bounced by an event, and another client whose address was changed before its bounce event arrived
- When the next preparation runs, the bounced client's address is re-saved unchanged, then changed, and preparation runs again
- Then the first client is excluded, keeps `bounced` after the same-address save, becomes `ok` after the change and is eligible again; the second client stays `ok`
- Verify: `BounceExclusionIT`

### AC-5: Retention link and cascade
- Given `email_event` rows for a client's items
- When the client is deleted, and `SchemaTest` runs
- Then the rows are deleted with the items; `email_event` carries the grant-clause policy and `unmatched_email_event` is on the global list
- Verify: `EmailEventCascadeIT`; `SchemaTest`

## Files / components
- `V035_1__email_event.sql` — `email_event` (`item_id` FK `ON DELETE CASCADE`, unique `(item_id, type)`, grant-clause policy), `unmatched_email_event`, grants, `-- DOWN:` block.
- `rd/sending/events/` — webhook controller, Brevo payload adapter, event mapper, `EmailEventRecorded`.
- `backend/src/test/java/rd/sending/events/` — tests above, registry entry.
- `backend/src/test/resources/brevo/` — sample payloads.

## Out of scope
- Pause rates and lifts (WI-036, listens to `EmailEventRecorded`); the 35-day purge (WI-044); configuring the webhook in Brevo (WI-046); complaints as objections (legal review, C-03).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest`, `EndpointInventoryTest` green.

## Rollback
Revert and run the `-- DOWN:` block of `V035_1`; events posted while the route is gone are not recorded, and client statuses already set stay. Under 15 minutes.
