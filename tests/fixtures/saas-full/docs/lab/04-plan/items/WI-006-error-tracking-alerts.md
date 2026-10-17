---
id: WI-006
type: work-item
status: draft
version: 0.1
depends_on: [WI-003, WI-005, design, ADR-0002, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-01
traces: [NFR-029, NFR-037, NFR-012]
kind: new
execution: todo
risk_flags: [external-party, personal-data, intent-gap]
files: [backend/src/main/resources/logback-spring.xml, backend/src/main/java/rd/platform/observability/SentryConfig.java, backend/src/main/java/rd/platform/observability/Scrubber.java, backend/src/main/java/rd/platform/observability/ClientErrorController.java, backend/src/main/java/rd/platform/observability/OwnerAlerts.java, backend/src/main/resources/db/migration/V006_1__sending_state.sql, frontend/src/app/shared/errors/client-error-reporter.ts, backend/src/test/java/rd/platform/observability/]
size: M
---

# WI-006: Add error tracking, logging hygiene and the owner-alert mechanism

## Goal
Errors reach Sentry EU scrubbed of client data and tokens, logs hold IDs and route templates only for 30 days, front-end errors are forwarded only for signed-in sessions within limits, and any owner alert turns `/health/alerts` to `ALERT`.

## Context
- [design § Data protection](../../03-design/design.md#data-protection) — logs carry IDs and route templates; token routes listed; Sentry gets no bodies, query strings, token URLs or emails; SPA reports route templates, never `location.href`.
- [design § Monitoring and alerts](../../03-design/design.md#monitoring-and-alerts) — `/health/alerts` returns `ALERT` while any owner alert is active, each alert also a Sentry event tagged `alert`; JSON logs, daily files, `maxHistory=30`.
- [design § Resources](../../03-design/design.md#resources) — `POST /client-errors`: forwarded only with a valid session; 10 per IP per minute, 30 per session per hour; body ≤ 8 KB; no DB access.
- [design § Integrations](../../03-design/design.md#integrations) — Sentry Java SDK with `sendDefaultPii=false` and a `beforeSend` scrubber.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — `/health/alerts` and `/client-errors` read only `sending_state`, `ops_heartbeat` or nothing (T-039).
- [design § Entities](../../03-design/design.md#entities) — `sending_state`: single row `account_paused`, `since`, `reason` (created here, false).
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-021, T-043, T-057.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Owner alert (defined here), Test registries.
- Alert lifetime: [NEEDS CLARIFICATION: how long does a one-off alert (a batch with > 5% failed sends, WI-033) keep `/health/alerts` at `ALERT`, and where is it held? ADR-0002 limits `/health/alerts` to `sending_state` and `ops_heartbeat`, and the design names no alert table and no clear action.]

## Acceptance criteria
### AC-1: Sentry scrubbing
- Given an exception whose event carries a client email, a token URL (`/o/<token>`), a query string and a request body
- When it passes `beforeSend`
- Then none of them remain, `sendDefaultPii` is false and the DSN comes from `SENTRY_DSN`
- Verify: `ScrubberTest` on sample events

### AC-2: Logs with route templates and IDs only
- Given requests to a token route and to an error path
- When logs are captured
- Then each line is JSON with the route template (e.g. `/o/{token}`) and IDs, never the raw path, token or an email; rolling is daily with `maxHistory=30`
- Verify: `LoggingHygieneIT` (log capture); review of `logback-spring.xml`

### AC-3: Client errors
- Given `POST /api/v1/client-errors`
- When sent anonymously, with a session, more than 10 times a minute from one IP or 30 times an hour per session, or with a body over 8 KB
- Then the anonymous report is dropped, the signed-in one is forwarded scrubbed, the excess gets `429 RATE_LIMITED` with `Retry-After`, the large body is refused; the SPA reporter sends route templates only
- Verify: `ClientErrorControllerIT` (authenticated with a test principal); `client-error-reporter.spec.ts`

### AC-4: Owner alert and `/health/alerts`
- Given no active alert, then a raised alert, then `sending_state.account_paused = true`
- When `GET /health/alerts` is called
- Then it answers `OK`, then `ALERT` with one Sentry event tagged `alert`, then `ALERT`; the body is only `OK` or `ALERT`
- Verify: `OwnerAlertsIT`

### AC-5: No tenant data on these routes
- Given tenants A and B seeded
- When `/health/alerts` and `/client-errors` are called
- Then the responses hold no tenant data, and both routes have their inventory entries
- Verify: `EndpointInventoryTest` green with the new entries; `OwnerAlertsIT` assertion

## Files / components
- `logback-spring.xml` — JSON, daily rolling, `maxHistory=30`.
- `observability/SentryConfig.java`, `Scrubber.java` — SDK setup and scrubber.
- `observability/ClientErrorController.java` — session-only forwarding, limits, size cap.
- `observability/OwnerAlerts.java` — raise alert, `/health/alerts`.
- `V006_1__sending_state.sql` — single-row table, grants.
- `frontend/src/app/shared/errors/client-error-reporter.ts` — route-template reports.
- `backend/src/test/java/rd/platform/observability/` — tests above.

## Out of scope
- Alert sources (WI-033, WI-036, WI-043); UptimeRobot and Sentry org setup (WI-046); Caddy's access log (WI-002).

## Verification
1. `cd backend && ./mvnw verify` — the tests above and `EndpointInventoryTest` green.
2. `cd frontend && npm test` — `client-error-reporter.spec.ts` green.

## Rollback
Revert; run the `-- DOWN:` block of `V006_1`; unset `SENTRY_DSN` to stop forwarding at once. Under 15 minutes.
