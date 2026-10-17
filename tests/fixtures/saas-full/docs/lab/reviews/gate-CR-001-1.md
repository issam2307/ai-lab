---
id: gate-CR-001-1
type: review
subject: CR-001
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---

# CR-001 gate — Re-scope to the C-02 ceiling

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| CR-001 | 0.1 → 1.0 | [CR-001](../changes/CR-001-rescope-to-c02-ceiling.md) |
| brief | 2.0 | [brief](../02-definition/brief.md) |
| nfr | 2.0 | [nfr](../02-definition/nfr.md) |
| risks | 2.0 | [risks](../risks.md) |
| challenge | 2.0 | [challenge](../01-discovery/challenge.md) |

## Decisions made in this change
- **Re-scope, not stop.** KC-04 fired at 308.5 h on 2026-10-17. Cuts of 60.5 h bring the backlog to **248 h**, 2 h under C-02. KC-04's threshold is unchanged and the firing is recorded in challenge.md (Q-077, Q-078, Q-086).
- **Kept:** the multi-tenant MVP, RLS isolation, MFA, audit logs, GDPR (objection, erasure, retention, privacy journal), the security rows, and Operator support grants.
- **Cut or deferred to the self-serve CR (66.5 h + R-001):**
  - per-seat Checkout, Portal and seat sync;
  - R-018 automation and trial logic, NFR-028 webhooks;
  - the R-019 export screen, R-023 digest, NFR-034 10× load test, TEM standby;
  - design rows 4, 9–11, 15, 24–27.

  The self-serve CR is triggered by KC-03 passing, built after 2027-04-30 against its own budget (Q-088, Q-096).
- **Pilots only.** If KC-03 fails, G-04 and M-07 are capped at the 2 pilots until a later change request (C-01, Q-096).
- **Manual operations replace automation:**
  - payment link per pilot; portal set to cancel at period end, no quantity changes;
  - a twice-weekly Stripe check (failed payments, cancellations, free-period ends, ≤ 4 days to detect);
  - read-only switch 7 days after a failed payment;
  - D-7 and D-1 warnings by hand;
  - deletion date from the Stripe paid-through date, after checking for open exports;
  - Stripe-dashboard changes emailed to Admins;
  - Operator exports after a call-back, under tenant context, encrypted, audited, within 5 business days;
  - metrics read under short support grants.

  These come to +3.75 h/month of owner time (Q-079 – Q-097).
- **Held design changes applied:** R-010, NFR-023, NFR-027, NFR-036, NFR-037 wording; cost lines (≈ €81.03/month, under the €300 cap); RISK-011 provider-account rule (Q-072).

## Open questions
- None blocking. A-027 (SAQ A for payment links) is confirmed with Stripe before the first pilot invoice.

## Risks to accept
- RISK-002 larger residual without the standby: already accepted (Q-083).
- RISK-013 reply-to (T-025): already accepted (Q-067b).
- New, mitigated, watch closely:
  - RISK-014: no weekly digest; trigger M-01 > 0 from pilot month 2.
  - RISK-008: 248 h against ≈ 320 h, ≈ 3.3 h/week spare, recurring operations ≈ 8.5 h/month.

## Check and review results
- lab_check: 0 errors. Warnings:
  - size budgets: brief 154/150, CR-001 134/80, design 531/220, ux 143/140;
  - 4 "reopened" warnings, which clear when this gate approves.
- Reviews by the gap-auditor:
  - [CR-001-audit-1](CR-001-audit-1.md): FAIL, every finding answered (Q-086 – Q-095);
  - [CR-001-audit-2](CR-001-audit-2.md): CONCERNS, every finding fixed (Q-096, Q-097). No third pass.
- No work items exist, so no readiness check was run.

## Next
`/ai-lab:design` resumes at step 4. The solution-architect revises the drafts per the CR-001 [design hand-off](../changes/CR-001-rescope-to-c02-ceiling.md#design-hand-off), the owner re-estimates against 248 h, then GATE-3.

## Owner decision
Approved on 2026-10-17: CR-001@1.0, brief@2.0, nfr@2.0, risks@2.0, challenge@2.0. Owner's words: "A — Approve: 248 h with tenant isolation, GDPR and security untouched, convenience and commercial automation deferred."
