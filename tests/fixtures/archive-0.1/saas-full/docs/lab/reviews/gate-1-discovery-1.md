---
id: gate-1-discovery-1
type: review
subject: GATE-1
kind: gate
verdict: approved-with-changes
reviewer: owner
date: 2026-10-16
---

# GATE-1 — Discovery (go / no-go)

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| discovery | 1.0 | [discovery](../01-discovery/discovery.md) |
| challenge | 1.0 | [challenge](../01-discovery/challenge.md) |

## Decisions made in this phase
- Data entry: manual + CSV/Excel import, no integrations in v1 (Q-006).
- Pricing: €29/seat/month, 14-day trial, monthly, VAT on top (Q-009).
- Reminders: broker approves each batch; RenewalDesk sender showing brokerage name, replies to broker; informational content only (Q-010, Q-011, Q-014).
- Data: name, email, phone, postal address, insurer, policy type/number, renewal date, premium — no documents, no health data (Q-015).
- Auth: email + password, MFA mandatory, roles Admin / Member (Q-016).
- Stack and platforms: Java/Spring Boot + Angular; French-only; EU hosting (Scaleway/OVH); Brevo email (Q-018, Q-019).
- Budget: ≤ €300/month infra + ≈ €1,000 legal review; ~15 h/week (Q-008, Q-013).
- Validation first: 4-week concierge test with the pilots before coding; MVP date moves back ≈ 5 weeks; year-1 target set after the pilots (Q-024).
- Employment conflict cleared: owner is an independent consultant, no IP / non-compete clause (Q-023).
- Kill criteria kept: KC-01 (paid pre-orders, 2026-11-13), KC-02 (lost-clients review, 2026-11-13), KC-03 (referral demos, 2026-12-11), KC-04 (backlog ≤ 300 h, estimate 2026-10-30), KC-05 (weekly batch approval in concierge). KC-06 dropped.

**Challenger verdict: go-with-conditions.** Conditions before MVP coding: (1) contract cleared — met; (2) KC-01 passes; (3) KC-02 passes for the pilots' lines; (4) backlog ≤ 250 h or cut to single-tenant pilot version by 2026-10-30; (5) legal review before the first real send, concierge included. Failing (2) or (3) turns it into no-go.

## Open questions
<!-- optional -->
- Q-020 client objection / unsubscribe handling — not blocking (→ define).
- Q-021 data retention after cancellation — not blocking (→ define).
- Q-022 trial card requirement and trial end — not blocking (→ define).

## Risks to accept
<!-- optional -->
- RISK-001 — low revenue ceiling (≈ €2.9k–4.4k MRR at 50 brokerages); accepted by owner.
- RISK-002 — shared Brevo sender (deliverability / suspension); mitigate in design, residual accepted.
- Register stays `draft` until GATE-2.

## Check and review results
lab_check: 0 errors, 0 warnings · reviewers: idea-challenger — go-with-conditions ([challenge](../01-discovery/challenge.md)); no other reviewers at GATE-1.

## Owner decision
Go with conditions — approved on 2026-10-16: discovery@1.0, challenge@1.0. Conditions 2–5 recorded in [discovery](../01-discovery/discovery.md#go--no-go) as constraint candidates for the brief. Owner's words: "Agreed, conditions accepted."
