---
id: intake
type: intake
status: approved
version: 1.0
depends_on: []
last_updated: 2026-10-16
---

# Intake — RenewalDesk

## Description
<!-- The owner's raw description, verbatim or lightly cleaned. Do not interpret yet. -->
RenewalDesk: a multi-tenant SaaS for independent insurance brokers in France. Brokers track their clients' policy renewal dates, send renewal reminder emails to clients, and see a renewal pipeline per month. Each brokerage is a tenant with a few users. Paid by subscription per seat with Stripe.

## Classification

| Field | Value | Why |
|---|---|---|
| Mode | greenfield | Repo has only `.git/` on branch `main` with zero commits; no source, manifests or docs found (checked 2026-10-16). |
| Profiles | saas | Multi-tenant web app (brokerage = tenant), per-seat subscription, pipeline UI; automation, digital-product and genai-pipeline offered and declined (Q-001). |
| Tier | full | Money (Stripe subscriptions), personal data of others (brokers' clients), regulated domain (insurance), public commercial product; confirmed by owner (Q-002). |

## Tier rationale
<!-- Which of these apply: handles money · personal data · customers at scale · regulated domain · irreversible actions · >1 month of work. Any of the first four → Full. -->
Four Full-tier criteria fire:
- **Handles money** — paid per-seat subscriptions billed through Stripe.
- **Personal data of others** — brokers store their clients' names, email addresses and insurance policy details, and send emails to those clients.
- **Regulated domain** — insurance (French insurance intermediaries; GDPR/CNIL rules on client data and email contact).
- **Public product** — sold to any independent brokerage as a SaaS; scale at 12 months not yet stated (to be established in discovery).

Irreversible actions: reminder emails sent to end clients cannot be recalled. Work size beyond one month is likely but not yet estimated.

## Known constraints
<!-- optional -->
<!-- Deadlines, budget, platforms already chosen, things the owner said are non-negotiable. -->
- Market: independent insurance brokers in France (French-language product implied — to confirm in discovery).
- Tenancy: one brokerage = one tenant, a few users per tenant.
- Billing: subscription priced per seat, Stripe as payment provider (already chosen).
- Core features named: renewal-date tracking, renewal reminder emails to clients, monthly renewal pipeline view.

## Intake questions

| ID | Date | Question | Answer |
|---|---|---|---|
| Q-001 | 2026-10-16 | Which profiles apply? | saas only. |
| Q-002 | 2026-10-16 | Which rigor tier? | Full. |
| Q-003 | 2026-10-16 | Project slug? | renewaldesk. |
