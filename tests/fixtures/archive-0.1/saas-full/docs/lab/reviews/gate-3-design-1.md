---
id: gate-3-design-1
type: review
subject: GATE-3
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---
<!-- budget: 50 -->

# GATE-3 — Design

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| design, ux, threat-model | 0.1 → 1.0 | [design](../03-design/design.md) · [ux](../03-design/ux.md) · [threat-model](../03-design/threat-model.md) |
| ADR-0001 – ADR-0012 | 0.1 → 1.0 | [decisions](../decisions/) — approving an ADR accepts its decision |

## Decisions made in this phase
- **Shape:** one Spring Boot + Angular app, Docker Compose behind Caddy on one Scaleway fr-par instance, managed PostgreSQL with RLS per tenant (ADR-0001, ADR-0002, Q-052).
- **Email:** Brevo only, at-most-once sending, no standby (ADR-0004, ADR-0005, Q-068, Q-083). **Import:** encrypted file re-parsed per step (ADR-0007, Q-062, Q-069, Q-070).
- **Auth:** own accounts, TOTP + recovery codes, Operator sole-Admin reset after call-back (ADR-0003, Q-054, Q-061).
- **Pilot billing (ADR-0006):** one payment link per pilot, no-code portal, no Stripe code; VAT via Stripe Tax Basic, ≈ €0.87/month (Q-099); billing starts at subscription, even inside the free period (Q-100).
- **Support mailbox (ADR-0011):** OVHcloud Email Pro (Q-074); the app emails the support address on every Admin change, keeping NFR-030 as approved (Q-101).
- **Data return (ADR-0012):** Operator `export-tenant` script under RLS, AES-256 zip, link by email, password by phone (Q-098).
- **Ops:** GitHub Free + gitleaks + Trivy (ADR-0008, Q-059); 30-day snapshots + weekly cross-region dump, restore tests in production project (ADR-0009, Q-058); concierge mailer on Brevo free (ADR-0010, Q-060).
- **Hours:** owner estimates rows 41: 3, 42: 3, 43: 1 (Q-102) → backlog **249 h**, 1 h under C-02 (250 h). Owner workload ≈ 8.1 h/month (≈ 10.1 h in pilot weeks 3–6).
- No `Supersedes:` line. Q-065's readings are already in brief 2.0 and nfr 2.0.

## Open questions
- None blocking. Assumptions to check on schedule: A-017, A-018, A-020 – A-022, A-024 – A-026, A-028 (Dashboard quantity change without proration, test mode before the first pilot billing date) in design.md; A-027 (SAQ A) in brief.md.

## Risks to accept
- None new. RISK-008 margin shrinks from 2 h to 1 h under C-02 (249 h).

## Check and review results
- lab_check: 0 errors; warnings: size budgets only (brief 154/150, design 467/220, ux 155/140, CR-001 134/80).
- gap-auditor: [design-audit-1](design-audit-1.md) FAIL, [design-audit-2](design-audit-2.md) FAIL; all findings fixed in one revise pass, GATE-3 to open without a third audit (Q-075). The CR-001 rework was audited as the change request ([CR-001-audit-1](CR-001-audit-1.md), [CR-001-audit-2](CR-001-audit-2.md)). The design revision that applied it, and the Q-098 – Q-102 pass, were **not** re-audited at this gate (two-pass limit).

## Owner decision
Approved on 2026-10-17: design@1.0, ux@1.0, threat-model@1.0, ADR-0001@1.0 – ADR-0012@1.0. Owner's words: "Approve — design, ux, threat model and ADR-0001 to ADR-0012 as they stand, 249 h."
