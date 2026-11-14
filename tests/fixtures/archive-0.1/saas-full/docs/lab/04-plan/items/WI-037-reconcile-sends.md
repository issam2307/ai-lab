---
id: WI-037
type: work-item
status: draft
version: 0.1
depends_on: [WI-033, design, ADR-0002, ADR-0004, ADR-0005, ADR-0009, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-08
traces: [NFR-027, NFR-025, NFR-001]
kind: new
execution: todo
risk_flags: [external-party, personal-data, intent-gap]
files: [backend/src/main/java/rd/platform/cli/, backend/src/main/java/rd/sending/reconcile/, deploy/compose.yml, backend/src/test/java/rd/platform/cli/, backend/src/test/java/rd/sending/reconcile/]
size: S
---

# WI-037: Add the app CLI runner, `reconcile-sends` and the paused start after a restore

## Goal
After a restore, the owner starts the app with preparation and sending off, and `reconcile-sends` sets every `QUEUED`, `SENDING` and `UNKNOWN` item from the provider's message log so that no logged reminder is ever sent again.

## Context
- [ADR-0009 Consequences](../../decisions/ADR-0009-environments-backup-restore.md#consequences) — post-restore steps: (a) start with `SEND_WORKER_ENABLED=false`, `BATCH_PREPARER_ENABLED=false` and `sending_state.account_paused = true`; (c) `reconcile-sends` matches every `QUEUED`, `SENDING` and `UNKNOWN` item against the provider's log for the window since the backup: found → `SENT` or the logged outcome; not found → back to `QUEUED`; log unavailable → `UNKNOWN`; the quarterly test runs the steps in dry-run mode.
- [design § Deployment](../../03-design/design.md#deployment) — app CLIs run as one-off containers of the current image with `rd_app` credentials: `docker compose run --rm app <command>`.
- [design § Assumptions](../../03-design/design.md#assumptions) — A-026 (Brevo keeps a 7-day log searchable by `X-RD-Item` or message ID; unchecked until the C-12 check).
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — CLIs run as `rd_app` under RLS; [ADR-0004 Consequences](../../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) — the two `*_ENABLED` switches, `UNKNOWN` never resent automatically; [ADR-0005 Consequences](../../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) — only provider adapters name Brevo.
- [WI-033](WI-033-send-worker.md) — states, `provider_message_id` (`<item_id@SENDING_DOMAIN>`), `X-RD-Item`; [WI-022](WI-022-renewal-status.md) — `applyItemState`; [WI-008](WI-008-journal-jobs-storage.md) — `TenantJobRunner`; [WI-002](WI-002-staging-deploy-pipeline.md) — `deploy/compose.yml`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-058.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — App CLI (defined here), Provider reference, Item states and policy status, Send timestamps, Reminder tables, Config keys.
- Planner decisions: `reconcile-sends --since <ISO time> [--dry-run]` iterates tenants with scope `system`; it refuses to run (exit 2) without `--since`, or, unless `--dry-run`, while `sending_state.account_paused` is false. It looks each item up through a `ProviderMessageLog` port (by `X-RD-Item`, else `provider_message_id`) returning `FOUND(outcome)`, `NOT_FOUND` or `UNAVAILABLE`. Found: delivered → `DELIVERED`, bounced → `BOUNCED`, otherwise `SENT` (`sent_at` from the log); not found → `QUEUED` with `next_attempt_at = now`; unavailable → `UNKNOWN`; leaving `UNKNOWN` clears `uncertain_since`. Policy status follows through `applyItemState` (an item returned to `QUEUED` from `UNKNOWN` uses the `FAILED` mapping, as nothing was accepted). It never sends email and prints counts per outcome and tenant only. The paused start uses existing switches: the two `*_ENABLED` settings (already honoured by WI-029 and WI-033) and the account-wide pause, set by the Operator in the console (WI-036) right after the start, before any user is served; the runbook order is WI-045's.
- Log source: [NEEDS CLARIFICATION: how does `reconcile-sends` read Brevo's message log (A-026)? (a) the Brevo API, which adds a new secret `BREVO_API_KEY` to the configuration (the one key the Config keys contract allows this item to add); (b) a log export downloaded by the owner from the Brevo console and passed with `--log <file>`, no new secret. Planner recommendation: decide after the owner's C-12 check shows which of the two A-026 holds for; (a) if the API supports search by message ID or custom header.]

## Acceptance criteria
### AC-1: CLI runner
- Given the built image and local Compose
- When `docker compose run --rm app reconcile-sends --since 2027-01-01T00:00:00Z --dry-run` runs, then without `--since`, then with an unknown command
- Then the first starts without the web server and schedulers, connects as `rd_app`, prints counts only and exits 0; the second exits 2 with a usage line; the third exits 2
- Verify: `CliRunnerIT`; manual run on local Compose, output in evidence

### AC-2: Reconciliation outcomes
- Given tenants A and B with `QUEUED`, `SENDING` and `UNKNOWN` items, `account_paused` true, and a stub log answering found-delivered, found-sent, found-bounced, not-found and unavailable
- When `reconcile-sends --since …` runs, and in a second case with `--dry-run`, and in a third with `account_paused` false
- Then each item takes its planner-rule state and policy status in its own tenant only; dry run changes nothing and prints the same counts; the third run refuses with exit 2; GreenMail receives nothing
- Verify: `ReconcileSendsIT` (cross-tenant case)

### AC-3: A logged item is never sent again (NFR-027)
- Given an item reconciled to `SENT` and another to `QUEUED`
- When `account_paused` is lifted and the send worker runs
- Then only the `QUEUED` item is sent, once
- Verify: `ReconcileThenSendIT`

### AC-4: Paused start
- Given the app started with `SEND_WORKER_ENABLED=false` and `BATCH_PREPARER_ENABLED=false`, with `QUEUED` items and eligible policies
- When the schedules come due
- Then no item is attempted and no batch is prepared, while `/health` answers 200
- Verify: `PausedStartIT`

## Files / components
- `rd/platform/cli/` — `CliRunner`, `CliCommand` (command dispatch, exit codes, web and schedulers off).
- `rd/sending/reconcile/` — `ReconcileSendsCommand`, `ProviderMessageLog` port and the Brevo adapter chosen by the owner.
- `deploy/compose.yml` — one-off `app` service (profile `cli`, same image and `.env`, no ports).
- `backend/src/test/java/rd/platform/cli/`, `backend/src/test/java/rd/sending/reconcile/` — tests above.

## Out of scope
- `replay-journal` (WI-045, reuses the CLI runner); the restore runbooks and their order of steps (WI-045); lifting the pause (WI-036).

## Verification
1. `cd backend && ./mvnw verify` — tests above green.
2. Local Compose: AC-1 runs, output in evidence.

## Rollback
Revert the commit; the CLI is only run by hand after a restore, so nothing runs automatically. Item states set by a real run are not undone by rollback. Under 10 minutes.
