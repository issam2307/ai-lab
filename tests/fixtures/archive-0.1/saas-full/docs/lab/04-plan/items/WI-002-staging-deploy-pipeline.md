---
id: WI-002
type: work-item
status: draft
version: 0.1
depends_on: [WI-001, design, ADR-0001, ADR-0002, ADR-0008, ADR-0009]
last_updated: 2026-10-17
profile: saas
epic: EP-01
traces: [NFR-008, NFR-009, NFR-024, NFR-031]
kind: new
execution: todo
risk_flags: [external-party, wide-footprint]
files: [deploy/compose.yml, deploy/compose.local.yml, deploy/Caddyfile, deploy/staging.sh, deploy/release.sh, .github/workflows/deploy.yml, .github/workflows/scan-deployed.yml, backend/src/main/java/rd/platform/HealthController.java]
size: M
---

# WI-002: Create the staging environment and the tag-based deploy pipeline

## Goal
A version tag deploys to an on-demand staging environment through the two-container swap with no failed request, behind Caddy with TLS and no access log, and the deployed tag is scanned daily.

## Context
- [design § Deployment](../../03-design/design.md#deployment) — Compose services `caddy`, `app-a`, `app-b`, `migrate`, `ops`; the release sequence; jobs and sessions survive the overlap.
- [design § Environments](../../03-design/design.md#environments) — Local (Compose with PostgreSQL and GreenMail) and Staging (BASIC2-A2C-4G + DB-DEV-S by script, deleted after use, email to GreenMail).
- [ADR-0008 Consequences](../../decisions/ADR-0008-code-hosting-ci-supply-chain.md#consequences) — tag `vX.Y.Z` → image built once, immutable tag, Scaleway registry, SSH deploy; daily Trivy on the deployed tag.
- [ADR-0009 Consequences](../../decisions/ADR-0009-environments-backup-restore.md#consequences) — staging created from a script and deleted afterwards; no client data, no real email.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — create `rd_owner` (owner, used by `migrate`) and `rd_app` (runtime, no ownership, no BYPASSRLS); A-017 itself is checked in WI-005.
- [design § Data protection](../../03-design/design.md#data-protection) — TLS 1.2+, HSTS, Caddy without an access log.
- [design § Public endpoints](../../03-design/design.md#public-endpoints) — `GET /health`: liveness with a DB check, no tenant data.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Config keys (values go in the server's `/opt/renewaldesk/.env`, mode 600).
- Staging hostname: [NEEDS CLARIFICATION: what are the production domain and the staging hostname? The design writes `<domain>`; Caddy needs a hostname for its certificate.]

## Acceptance criteria
### AC-1: Staging up and down by script
- Given Scaleway CLI credentials on the owner's machine
- When `deploy/staging.sh up` runs, then `deploy/staging.sh down`
- Then `up` creates a BASIC2-A2C-4G instance and a DB-DEV-S in fr-par with roles `rd_owner` and `rd_app`, a staging bucket and GreenMail as mail sink; `down` deletes all of them
- Verify: script output and `scw instance server list` / `scw rdb instance list` before and after

### AC-2: Tag deploys through the swap
- Given staging is up and tag `vX.Y.Z` is pushed
- When `deploy.yml` runs
- Then the image is built once, pushed with an immutable tag, and `release.sh` pulls it, runs `migrate` as `rd_owner`, starts the idle app service, waits for `/health`, lets Caddy switch and stops the old service
- Verify: workflow log; a `curl` loop on `/health` every second during the deploy shows no non-200 answer (NFR-031 rehearsal)

### AC-3: Edge settings
- Given the staging Caddy
- When `https://<staging host>/health` is requested
- Then TLS 1.2+ is served with a `Strict-Transport-Security` header, and Caddy writes no request log line
- Verify: `curl -sI` shows HSTS; `Caddyfile` has no `log` directive; `docker compose logs caddy` after requests shows no request line

### AC-4: Daily scan of the deployed tag
- Given a deployed tag
- When `scan-deployed.yml` runs (daily schedule, or manual dispatch)
- Then Trivy scans that tag and the run fails on a critical or high finding
- Verify: manual dispatch run log

### AC-5: Health endpoint
- Given the app running locally with `compose.local.yml`
- When `GET /health` is called with the database up, then down
- Then it answers 200, then 503, with no tenant data in the body
- Verify: `curl -i localhost:8080/health` in both states

## Files / components
- `deploy/compose.yml` — `caddy`, `app-a`, `app-b`, `migrate` (the `ops` service is added by WI-043); `.env` injected.
- `deploy/compose.local.yml` — PostgreSQL and GreenMail for local runs.
- `deploy/Caddyfile` — TLS, HSTS, health-checked upstream over both app services, no access log.
- `deploy/staging.sh` — `up` / `down` with the Scaleway CLI, role creation, GreenMail.
- `deploy/release.sh` — the swap sequence run over SSH.
- `.github/workflows/deploy.yml`, `.github/workflows/scan-deployed.yml` — release and daily scan.
- `backend/src/main/java/rd/platform/HealthController.java` — `GET /health`.

## Out of scope
- Production (WI-046); the `ops` container and its jobs (WI-043); `/health/alerts` (WI-006); the staging dataset (WI-047).

## Verification
1. `deploy/staging.sh up`, then push a tag — `deploy.yml` green, `curl` loop shows only 200 during the swap.
2. `curl -sI https://<staging host>/health` — HSTS present; Caddy logs hold no request lines.
3. Manual dispatch of `scan-deployed.yml` — Trivy ran on the deployed tag.
4. `deploy/staging.sh down` — resources gone.

## Rollback
Staging holds no client data: `deploy/staging.sh down` removes it; revert the workflow commit; a bad release is undone by redeploying the previous tag through the same swap ([design § Rollback](../../03-design/design.md#rollback)). Under 30 minutes.
