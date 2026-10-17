---
id: quality
type: quality
status: draft
version: 0.1
depends_on: [brief, nfr, design, threat-model]
last_updated: 2026-10-17
---

# Definition of Ready and Definition of Done — RenewalDesk

## Definition of Ready
<!-- The base is fixed: the sizing rules. Add only project-specific conditions. -->
A work item is ready when it passes every rule in `${CLAUDE_PLUGIN_ROOT}/rules/sizing.md` and the readiness review returns PASS. Project additions:

| # | Condition | Why |
|---|---|---|
| R1 | No coding item starts before the concierge test ends (2026-11-30) and neither stop signal C-13 (check by 2026-11-13) nor C-15 (check by 2026-11-30) has triggered. | C-01: coding starts only after the concierge test; C-13 and C-15 stop or re-scope the project through change-request. |
| R2 | An item that builds a tenant data path starts only after A-017 is confirmed: on the first staging deploy `rolbypassrls` is false for `rd_app` and the cross-tenant RLS test passes as `rd_app`. The foundation item that runs this check is exempt. | [design.md Assumptions](../03-design/design.md#assumptions): if A-017 is false, ADR-0002 is revised through change-request before any tenant data path is built. |
| R3 | The item that builds the reminder email template links the reminder wording and objection handling signed off by the first legal engagement (C-03, due 2026-10-30). | NFR-019: the template wording is approved by the legal review before the first send; the executor must not invent it. |
| R4 | Import items have the pilots' anonymised spreadsheets available as test fixtures in the repository. | NFR-033 is verified with the pilots' anonymised files ([Verification strategy](../03-design/design.md#verification-strategy)). |

## Definition of Done
<!-- Base lines first, then profile DoD additions, then lines derived from NFRs (cite NFR IDs). Every line must be checkable with evidence. -->
| # | Criterion | Evidence expected | Source |
|---|---|---|---|
| D1 | Every acceptance criterion is MET with evidence | evidence file per AC | base |
| D2 | All verification commands pass | command output in evidence | base |
| D3 | No change outside the item's listed files without a recorded reason | diff | base |
| D4 | Out-of-scope findings logged in deferred.md | deferred.md rows | base |
| D5 | Security-relevant change reviewed against the threat model | reference to T IDs in the evidence file | full tier |
| D6 | Risk-flagged item (`risk_flags` non-empty): its Rollback section is stated and the NFR evidence the item names is attached at acceptance | evidence file, item Rollback section | full tier (sizing.md per-item escalation) |
| D7 | Every new data access path (endpoint, job, script, cache, file) has a cross-tenant integration test: a user of tenant A gets nothing of seeded tenant B; the endpoint-inventory test stays green | CI report naming the new test | saas profile; NFR-001 |
| D8 | Each database migration is reversible (down-script) or has a documented forward fix; non-backward-compatible migrations are marked for an announced window outside Mon–Fri 08:00–19:00 Paris | migration file + PR checklist line | saas profile; NFR-031 |
| D9 | API changes are backward compatible or versioned under the [API conventions](../03-design/design.md#conventions) | diff review in evidence | saas profile |
| D10 | No secret in code, images or logs: gitleaks passes in CI; Trivy reports no new critical or high vulnerability on the built image | CI scan reports | saas profile; NFR-008, NFR-009 |
| D11 | Every new or changed endpoint is in the endpoint × role test matrix, Operator with and without an active support grant included | CI report | NFR-006, NFR-038 |
| D12 | Every new audited action (NFR-007 list, Operator actions) has an integration test proving the audit row (actor, tenant, timestamp) | CI report | NFR-007 |
| D13 | New log lines and error events carry IDs only — no client field, token or token URL; Sentry scrubbing covers any new client field | log-sample test or code review note in evidence | NFR-029, NFR-037 |
| D14 | No stored field outside the C-10 list, no free-text field on clients or policies | schema diff review in evidence | NFR-013 |
| D15 | No new cookie, tracker or third-party script; no new external service or sub-processor without a dated DPA record and an EU region | Playwright cookie check; DPA register diff | NFR-018, NFR-012, NFR-037 |
| D16 | An item changing the send path keeps the NFR-027 fault-injection suite green (SMTP timeout, cut after DATA, worker killed while `SENDING`: no duplicate) | CI report | NFR-027 |
| D17 | A user-visible flow from [ux.md](../03-design/ux.md#flows) the item delivers is covered by a Playwright E2E test; an item touching one of the top 5 screens keeps the axe check green | CI report | NFR-035; [Verification strategy](../03-design/design.md#verification-strategy) |
| D18 | All user-visible text (UI, emails, error messages) is in French | screenshot or E2E assertion in evidence | C-08 |
