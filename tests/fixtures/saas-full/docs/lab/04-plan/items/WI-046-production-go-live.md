---
id: WI-046
type: work-item
status: draft
version: 0.1
depends_on: [WI-002, WI-006, WI-035, WI-043, nfr, design, ADR-0002, ADR-0005, ADR-0008, ADR-0009, ADR-0011, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-10
traces: [NFR-008, NFR-012, NFR-015, NFR-023, NFR-024, NFR-025, NFR-029, NFR-030, NFR-032, NFR-037]
kind: new
execution: todo
risk_flags: [external-party, irreversible, personal-data]
files: [deploy/production.sh, deploy/lifecycle/, .github/workflows/deploy.yml, .github/workflows/scan-deployed.yml, ops/checks/, docs/runbooks/go-live.md]
size: M
---

# WI-046: Create the production environment and run the go-live checks

## Goal
Production exists in fr-par with encryption at rest and 30-day snapshots (A-018 and A-024 recorded), every bucket carries its lifecycle rule, releases reach production by a deliberate dispatch, and the DNS, TLS, monitoring, billing-alert, DPA, Brevo-webhook and support-mailbox checks are done with evidence.

## Context
- [design § Environments](../../03-design/design.md#environments) — production resources; [§ Deployment](../../03-design/design.md#deployment) — release sequence, security group SSH and HTTPS only, personal accounts.
- [ADR-0009 Consequences](../../decisions/ADR-0009-environments-backup-restore.md#consequences) — encryption at rest on at creation, snapshot retention 7 → 30 days; import 1-day and export 7-day rules; second-region bucket with a 30-day rule for dumps and `journal/`.
- [design § Assumptions](../../03-design/design.md#assumptions) — A-018, A-021, A-024: when checked and what happens if false.
- [ADR-0008 Consequences](../../decisions/ADR-0008-code-hosting-ci-supply-chain.md#consequences) — image built once per tag, SSH deploy, daily scan of the deployed tag.
- [design § Data protection](../../03-design/design.md#data-protection) — TLS 1.2+, HSTS, no Caddy access log; [§ Web hardening](../../03-design/design.md#web-hardening) — the header list.
- [design § Monitoring and alerts](../../03-design/design.md#monitoring-and-alerts) — UptimeRobot on `/health` and keyword on `/health/alerts`, Sentry EU with alert emails, billing alerts at 80% of the €300 cap where offered.
- [ADR-0005 Consequences](../../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) — sending subdomain SPF, DKIM, DMARC; webhook secret path and header; [ADR-0011 Consequences](../../decisions/ADR-0011-support-mailbox.md#consequences) — mailbox setup (MX, SPF, DPA record with date and location, MFA, footer address).
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-012 (EU regions), NFR-032 (billing alerts), NFR-037 (dated DPA per sub-processor), NFR-024 (5-minute external check).
- [WI-002](WI-002-staging-deploy-pipeline.md) — `staging.sh` (role creation), `release.sh`, workflows; [WI-005](WI-005-tenant-context-rls.md) — `deploy/staging/check-a017.sh`; [WI-035](WI-035-brevo-events-bounces.md) — webhook route, header `X-RD-Webhook-Secret`; [WI-043](WI-043-ops-jobs-heartbeats.md) — `ops` service.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-019, T-022, T-024, T-026.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Config keys (production values in `/opt/renewaldesk/.env`, mode 600), Ops image.
- Domain: [NEEDS CLARIFICATION: same open point as WI-002 — the production domain, the sending subdomain and the support address are not named; certificates, SPF, DKIM, DMARC, the support MX and `SUPPORT_ADDRESS` need them.]
- Planner decisions: `deploy.yml` keeps tag → staging and adds a manual `workflow_dispatch` to production taking the tag, through the GitHub Environment `production` with its own SSH key secret; `scan-deployed.yml` scans the production tag once production exists. `deploy/production.sh` creates the instance, the database with encryption at rest, sets snapshot retention to 30 days, creates `rd_owner` and `rd_app` as WI-002 does, creates the buckets, applies `deploy/lifecycle/*.json`, and prints the settings read back. `ops/checks/` holds `dns-check.sh` (SPF, DKIM, DMARC on the sending subdomain; MX and SPF of the support domain) and `edge-check.sh` (TLS versions, HSTS, header list, no request line in Caddy's logs). `go-live.md` is the checklist, one evidence line per check.

## Acceptance criteria
### AC-1: Production resources, A-018, A-024 and A-017
- Given Scaleway credentials on the owner's machine
- When `deploy/production.sh` runs, then `check-a017.sh` against production
- Then instance and database are in fr-par, encryption at rest is on, snapshot retention reads 30 days, the security group allows SSH and HTTPS only, `rd_app` has no BYPASSRLS; A-018 and A-024 are marked confirmed, or the Assumptions stop rule applies before any client data
- Verify: script output and read-back in evidence

### AC-2: Buckets and lifecycle rules
- Given the production bucket and the second-region bucket
- When the rules are applied and read back
- Then `imports/` objects expire after 1 day, `exports/` after 7 days, `dumps/` and `journal/` after 30 days; the second region and its price are recorded (A-021)
- Verify: S3 lifecycle read-back in evidence

### AC-3: Release to production
- Given a tag already deployed on staging
- When the production dispatch runs
- Then the same image tag (app and `ops`) deploys through the swap with no non-200 `/health` answer, and the next daily scan targets that tag
- Verify: workflow logs; `curl` loop output; `scan-deployed.yml` run log

### AC-4: Edge, DNS and Brevo
- Given production up
- When `edge-check.sh` and `dns-check.sh` run, the Brevo webhook is set with the secret path and header, and a system email goes to the owner's address
- Then only TLS 1.2+ is offered, HSTS and the design headers are present; SPF, DKIM and DMARC align on the sending subdomain (the received headers show pass); support MX and SPF point to OVHcloud; Brevo's test event gets `200` and lands in `unmatched_email_event`
- Verify: script outputs, received headers and the webhook log line in evidence

### AC-5: Monitors, billing alerts, DPA register, support mailbox
- Given UptimeRobot, Sentry EU, the providers' billing settings, the DPA register and the OVHcloud mailbox
- When the app is stopped for 6 minutes, the Operator sets and lifts the account-wide pause, and each setting is reviewed
- Then the owner gets the `/health` and `/health/alerts` alerts within 5 minutes and the Sentry `alert` event; billing alerts at 80% of €300 are set where offered (others noted); the register lists Scaleway, Brevo, Stripe, Sentry and OVHcloud with dates and data locations; the mailbox has MFA, its DPA record, and the footer address matches it
- Verify: `docs/runbooks/go-live.md` completed with evidence lines (manual-check)

## Files / components
- `deploy/production.sh` — production resources and read-back.
- `deploy/lifecycle/` — bucket lifecycle rules.
- `.github/workflows/deploy.yml`, `.github/workflows/scan-deployed.yml` — production dispatch, scan target.
- `ops/checks/` — `dns-check.sh`, `edge-check.sh`.
- `docs/runbooks/go-live.md` — the checklist.

## Out of scope
- The pre-launch restore test, outage-notice test, breach-runbook rehearsal, SAQ A and the second legal engagement (MS-03 release criteria, owner); the C-12 Brevo check (owner); the load test (WI-047).

## Verification
1. `deploy/production.sh`; `check-a017.sh`; `ops/checks/dns-check.sh`; `ops/checks/edge-check.sh` — outputs in evidence.
2. Production dispatch of `deploy.yml` — green; every line of `go-live.md` has its evidence.

## Rollback
Until client data is stored, production can be deleted in the Scaleway console and the workflow commits reverted. Afterwards a bad release is undone by redeploying the previous tag; the database is never deleted. Encryption at rest cannot be added later: if it is off, recreate the database before any client data. Under 30 minutes.
