---
id: WI-001
type: work-item
status: draft
version: 0.1
depends_on: [design, ADR-0001, ADR-0002, ADR-0008, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-01
traces: [NFR-008, NFR-009, NFR-031]
kind: new
execution: todo
risk_flags: [wide-footprint]
files: [backend/pom.xml, backend/src/main/java/rd/RenewalDeskApplication.java, backend/src/main/resources/application.yml, backend/src/test/, Dockerfile, .env.example, .github/workflows/ci.yml, .pre-commit-config.yaml]
size: M
---

# WI-001: Set up the repository, build and CI pipeline

## Goal
Every push is built, tested against PostgreSQL with the two database roles, checked for module boundaries, and scanned for secrets and vulnerabilities in CI.

## Context
- [ADR-0008 Consequences](../../decisions/ADR-0008-code-hosting-ci-supply-chain.md#consequences) — CI steps on every push; gitleaks in CI and as a pre-commit hook; Trivy fails on critical or high with a fix available.
- [ADR-0001 Consequences](../../decisions/ADR-0001-modular-monolith-single-instance.md#consequences) — ArchUnit enforces module boundaries (no cross-module repository access).
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — roles `rd_owner` (owns the schema, migrations) and `rd_app` (runtime, owns nothing, RLS applies).
- [design § Migrations](../../03-design/design.md#migrations) — Flyway runs as `rd_owner`; `rd_app` cannot run DDL.
- [design § Verification strategy](../../03-design/design.md#verification-strategy) — tool list (JUnit 5, Testcontainers PostgreSQL at the production major version, GreenMail, Toxiproxy, gitleaks, Trivy).
- [backlog § Shared contracts](../backlog.md#shared-contracts) — rows Repository layout, Build dependencies, Config keys, Integration test base: this item creates all four.
- [quality § Definition of Done](../quality.md#definition-of-done) — D10 (gitleaks and Trivy reports).
- PostgreSQL major version: [NEEDS CLARIFICATION: which PostgreSQL major version will the Scaleway DB-DEV-S run? The design requires Testcontainers at the production major version but does not name it.]

## Acceptance criteria
### AC-1: Build and integration test on the two roles
- Given a clean checkout
- When `cd backend && ./mvnw verify` runs
- Then the app compiles, a sample unit test passes, and a sample integration test starts Testcontainers PostgreSQL, migrates with Flyway as `rd_owner` and queries as `rd_app`, which cannot run DDL
- Verify: `cd backend && ./mvnw verify` green; `IntegrationTestBaseIT` asserts a `CREATE TABLE` as `rd_app` fails

### AC-2: Secrets blocked
- Given a commit containing a fake API key
- When it is committed locally with the pre-commit hook installed, and when it is pushed
- Then the hook refuses the commit and the CI gitleaks step fails
- Verify: push a throwaway branch with a test secret → CI run red at gitleaks; remove it → green

### AC-3: Image built and scanned
- Given the `Dockerfile` building the Spring Boot jar into a runtime image
- When CI runs
- Then the image is built and Trivy scans dependencies and the image, failing on a critical or high finding with a fix available
- Verify: CI log shows the Trivy steps and their exit status

### AC-4: Configuration keys declared, no secret committed
- Given the Config keys contract
- When `application.yml` and `.env.example` are read
- Then every listed key is declared, secrets bound from the environment with empty example values, and the app starts with test values
- Verify: review against the contract list; `RenewalDeskApplicationIT` context loads with test values; gitleaks green

### AC-5: Module boundaries enforced
- Given the package-per-component layout
- When a class in one module package uses another module's repository
- Then the ArchUnit test fails
- Verify: `ArchitectureTest` green, with a negative case proving the rule fires

## Files / components
- `backend/pom.xml` — Maven build with the Build dependencies contract's libraries, Surefire and Failsafe.
- `backend/src/main/java/rd/RenewalDeskApplication.java` — application entry point.
- `backend/src/main/resources/application.yml` — every Config keys contract key, bound from the environment.
- `backend/src/test/` — `IntegrationTestBase`, `ArchitectureTest`, `resources/db/init-roles.sql` (creates `rd_owner` and `rd_app`).
- `Dockerfile` — runtime image of the jar (the SPA bundle is added by WI-003).
- `.env.example` — every key, no values.
- `.github/workflows/ci.yml` — build, unit and integration tests, ArchUnit, gitleaks, Trivy.
- `.pre-commit-config.yaml` — gitleaks hook.

## Out of scope
- Staging, deploy and the daily scan of the deployed tag (WI-002); Angular, Playwright and axe jobs (WI-003).
- Tenant context, two-tenant fixture and schema test (WI-005).

## Verification
1. `cd backend && ./mvnw verify` — all tests green, including `IntegrationTestBaseIT`, `RenewalDeskApplicationIT`, `ArchitectureTest`.
2. Push to GitHub — `ci.yml` green with gitleaks and Trivy steps shown.
3. Throwaway branch with a fake secret — gitleaks step red (then delete the branch).

## Rollback
Revert the commit; nothing is deployed and no data exists. Under 10 minutes.
