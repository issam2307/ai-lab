---
name: saas
unit_of_work: user story
max_files: 8
size_guide: "≈ ≤500 changed lines excluding tests; one user-visible behavior or one API capability, end to end"
ux: true
executor_roles: [backend-dev, frontend-dev]
verifier_role: test-engineer
verification_types: [unit-test, integration-test, e2e-test, manual-check]
---

# Profile: saas

Web applications, multi-tenant products, public or internal APIs.

## Discovery prompts
- Who pays, who uses, who administers? Are they the same tenant?
- Single-tenant, multi-tenant shared schema, or tenant-per-database? What must never leak across tenants?
- What existing tool or spreadsheet does the user replace? What is the switching cost?
- Authentication source (own accounts, SSO, social)? Roles?
- Expected tenants, users per tenant, and requests per second at 12 months?
- Which integrations are day-one (payments, email, CRM)?

## NFR & compliance checklist
- Tenant isolation (data, cache, files, background jobs, logs).
- AuthN/AuthZ model, session handling, password/secret storage.
- GDPR: lawful basis, data inventory, retention, export and deletion, processors list, DPA with sub-processors, data residency.
- Availability target and maintenance windows; backup frequency, restore time tested.
- Latency targets for the top 3 user actions.
- Rate limiting and abuse protection; audit log for admin actions.
- Operating cost per tenant at expected and 10× load; third-party pricing tiers.
- Accessibility level (WCAG 2.1 AA by default for public UIs).
- Payment handling: PCI scope (prefer hosted checkout), refunds, tax/VAT.

## Design sections
Tenancy model · API surface (resources, versioning, errors) · Data model and migrations · AuthN/AuthZ · Background jobs · Observability · Deployment and environments.

## Executor roles
- `backend-dev` — items whose files are server code, data access, migrations, background jobs or API contracts.
- `frontend-dev` — items whose files are UI code, styles, client state or UI tests.
- `test-engineer` (verifier, Standard/Full) — after the implementer: runs the item's verification, adds the missing tests the DoD requires (tenant-isolation, regression, end-to-end), never changes production code.

## DoD additions
- Tenant-isolation test exists for every new data access path.
- Migrations are reversible or have a documented forward-fix.
- API changes are backward compatible or versioned.
- No secret in code or logs.

## Known pitfalls
- Tenant filter applied in the UI or controller instead of the data layer.
- "Admin" features shipped without audit logging.
- Free-tier third-party limits discovered in production.
