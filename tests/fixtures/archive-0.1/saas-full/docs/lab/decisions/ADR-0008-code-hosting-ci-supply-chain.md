---
id: ADR-0008
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0008: GitHub Free private repository, GitHub Actions, gitleaks and Trivy, images in Scaleway Container Registry

## Context
NFR-008 requires a secret scanner in CI and no secret in the repository, images or logs. NFR-009 requires a dependency scan in CI and patching within 7 days for critical and 30 days for high vulnerabilities. NFR-001 and NFR-006 require isolation and role tests in CI. NFR-032 asks for CI and scanners to be priced in design. The owner chose a private GitHub repository with Actions, Dependabot and secret scanning (Q-053). GitHub's native secret scanning is **not available** for private repositories owned by a personal account on GitHub Free ([GitHub docs](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning)). GitHub Free gives 2,000 Actions minutes and 500 MB of artifact and Packages storage per month for private repositories ([GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. GitHub Free; Actions; **gitleaks** CLI in CI and as a pre-commit hook; **Trivy** scans of dependencies and the image in CI; Dependabot version updates; images pushed to Scaleway Container Registry | Meets NFR-008 and NFR-009 at €0. The registry sits in the same region as the server (free pulls). Avoids the 500 MB Packages cap. | Secret scanning runs in CI rather than as GitHub push protection | Actions €0 within 2,000 min. Registry €0.027/GB-month ([Scaleway registry FAQ](https://www.scaleway.com/en/docs/container-registry/faq/)) ≈ €0.05. Reversible. |
| B. Same, plus GitHub's paid secret-protection add-on | Push protection at the server | Paid per committer and needs an organisation plan (price not verified here) | Recurring cost. Reversible. |
| C. Same, with images in GitHub Container Registry | One vendor | Images of ≈ 250 MB each exhaust the 500 MB shared storage | €0 until the cap, then paid. |

## Decision
**Option A** — gitleaks in GitHub Actions plus a pre-commit hook, replacing the GitHub "secret scanning" of Q-053 because the native feature is not available on the free plan. Owner decision Q-059, 2026-10-17. The deciding reason: it meets NFR-008 and NFR-009 at no cost.

## Consequences
- CI pipeline on every push: build, unit tests, integration tests (Testcontainers PostgreSQL with RLS), cross-tenant and role-matrix suites (NFR-001, NFR-006), ArchUnit, gitleaks, Trivy (fail on critical or high with a fix available), Angular build and accessibility checks (NFR-035). E2E (Playwright) runs on the main branch.
- A scheduled workflow (daily, ≈ 3 min) runs Trivy against the image tag currently deployed, so a CVE published after release is caught without a push; a critical or high finding fails the run and GitHub emails the owner, which starts the NFR-009 7-day or 30-day clock.
- Dependabot: version updates and alerts are enabled. NFR-009 does not depend on them, because Trivy is the gate. Assumption A-020 (design.md), checked when the repository is created.
- Release: tag `vX.Y.Z` → image built once and tagged immutably → pushed to the Scaleway registry → deploy job over SSH (ADR-0009). Secrets are GitHub Actions secrets (SSH deploy key, registry token), never written to the repository or image (NFR-008).
- The repository holds code and seeded test data only, never client data, so EU residency does not apply to it (NFR-012).
- Minutes budget: about 15 min per full pipeline run, about 100 runs per month, plus ≈ 90 min of scheduled scans, inside 2,000. Overflow is $0.006/min on 2-core Linux runners (same source).
