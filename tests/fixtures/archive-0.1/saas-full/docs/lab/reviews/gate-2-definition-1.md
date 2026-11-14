---
id: gate-2-definition-1
type: review
subject: GATE-2
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-16
---

# GATE-2 — Definition

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| brief | 0.1 → 1.0 | [brief](../02-definition/brief.md) |
| nfr | 0.1 → 1.0 | [nfr](../02-definition/nfr.md) |
| risks | 0.1 → 1.0 | [risks](../risks.md) |

## Decisions made in this phase
- Goals G-01 to G-04 (no missed renewal; broker-approved reminders; one-sitting import; self-serve per-seat revenue); metrics M-01 to M-09, year-1 target M-07 set at the KC-03 check through change-request (Q-029, Q-038, Q-045).
- MVP: 22 must requirements (R-002–R-020, R-022–R-024), multi-tenant, operator-onboarded (R-022, trial from first Admin sign-in — Q-049); self-serve R-001 and assignment R-021 deferred; estimate 247 h ≤ 250 h (Q-048).
- Lead segment: business-line books; one reminder per renewal, lead time per brokerage (default 90 days) (Q-027, Q-028).
- MVP date 2027-04-30 (C-06, Q-026); concierge 2026-11-02 → 2026-11-30 before coding (C-01).
- KC-03 reclassified from stop signal to scope signal: if it fails, self-serve stays out, M-07 is lowered, the MVP continues for the pilots (Q-040). This changes the reading of challenge.md/discovery.md — recorded in the GATE-2 log row.
- New stop signals: C-13 (cause split of the 9 losses, 2026-11-13), C-14 (estimate > 250 h — not triggered), C-15 (< 70% usable book, 2026-11-30).
- Pilots = the 2 LOI brokerages (Q-035).
- Operator role with Admin-granted ≤ 24 h support access; infrastructure access logged and reported (C-11, NFR-038, NFR-039).
- Billing: no card at trial; no refunds, no proration; failed payment → 7-day retries then read-only; deletion 30 days later (Q-022, Q-033, Q-043).
- Retention: 30-day export window after closure, then deletion; invoices 10 years; concierge spreadsheets deleted ≤ 30 days after the test (Q-021, NFR-036, Q-051).
- Availability 99%; daily backups 30 days; RPO 24 h (7 days on region loss), RTO 8 business hours (Q-030, NFR-025).
- Brevo assumed (C-12), verified before the first client email on any plan; per-brokerage 30-day bounce pause (Q-032, Q-042, Q-050).
- Legal: €1,200 engagement (first-send items by 2026-10-30) + ≈ €800 before paid launch (C-03, C-04, Q-046).
- Operating cost ≤ €72/month excl. Stripe fees at 50 brokerages (nfr.md#operating-cost).

## Open questions
<!-- optional -->
- None blocking. All Q-020 to Q-051 answered.

## Risks to accept
<!-- optional -->
- RISK-001 low revenue ceiling — accepted (discovery), reconfirmed Q-047.
- RISK-002 residual Brevo suspension — accepted (discovery), reconfirmed Q-047.
- RISK-007 single operator — accepted Q-047.
- Mitigated, watch closely: RISK-003 (L113-15-2-1 decree could move multirisque pro losses mid-term), RISK-006 (e-invoicing from 2027-09-01, not budgeted), RISK-008 (247 h vs ≈ 320 h of owner time, ≈ 3.4 h/week left for everything else).

## Check and review results
lab_check: 0 errors, 0 warnings · reviewers: idea-challenger — go-with-conditions, findings 1–10 applied ([brief-challenge-1](brief-challenge-1.md)); gap-auditor — FAIL then FAIL, every finding fixed or decided by the owner ([definition-audit-1](definition-audit-1.md), [definition-audit-2](definition-audit-2.md)); no third audit run after the Q-048–Q-051 edits.

## Owner decision
Approved on 2026-10-16: brief@1.0, nfr@1.0, risks@1.0. Owner's words: "Approved. KC-03 is now a scope signal, not a stop signal: if referrals fail, we drop self-serve and keep building for the pilots."
