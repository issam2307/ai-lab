---
id: definition-audit-1
type: review
subject: 2-definition
kind: audit
verdict: FAIL
reviewer: ai-lab:gap-auditor
date: 2026-10-16
---

# audit review — 2-definition

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

## Verdict
FAIL — 2 blockers, 11 majors, 9 minors (brief-challenge-1 findings 6–10 not repeated). Artifacts: brief.md, nfr.md, risks.md (draft); lab_check 0 errors, 0 warnings.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | R-022, Operator actor, C-11, NFR-001/002/006/007 | The Operator creates tenants and handles support and billing — cross-tenant access — but C-11 allows only Admin/Member, NFR-002 MFA covers broker users only, NFR-006/007 ignore operator permissions and actions, and NFR-001 says no user reads another tenant's data. | Operator role constraint + NFRs (MFA, access scope, audit); amend C-11. |
| 2 | blocker | C-01 vs Scope vs A-004/A-013 | KC-03 failure has three outcomes: stop signal (C-01), drop R-001 and continue (Scope), lower year-1 target (Assumptions). | Owner picks one; align all three. |
| 3 | major | C-12, RISK-005, NFR-012, NFR-010 | Brevo DPA/location checked "before the first paid plan", but pilot volume fits the free plan — client data could flow through Brevo before NFR-012 is verified. | Check before the first client email through Brevo on any plan. |
| 4 | major | R-016 vs NFR-019, RISK-004 | Free-text email signature can carry offers, bypassing NFR-019 per tenant. | Structured signature fields or legal-review rules. |
| 5 | major | NFR-023 vs RISK-005 | Pause threshold (2% hard bounces) equals Brevo's assumed suspension threshold and is per tenant/batch while suspension is account-wide — no margin for RISK-002. | Lower per-batch threshold; add account-wide check. |
| 6 | major | R-017, R-018 | No refund rule; seat counting and proration undefined. | Billing constraint. |
| 7 | major | NFR-015, R-018, R-020, NFR-007 | Retention defined only for client data; "all its data is deleted" would include invoices, billing records and the audit log (controller data) with no legal retention source. | Controller-data retention with C. com. L123-22 / LPF L102 B; confirm in C-03. |
| 8 | major | NFR-010, third-party table | Sub-processor DPAs only covered for Brevo (as assumption); none for Scaleway, Sentry (error payloads), Stripe. | NFR: DPA per sub-processor before first client data, dated record. |
| 9 | major | Brevo terms row, C-12 | Whether Brevo's terms allow sending for many third-party brokerages from one account is not checked. | Add to C-12. |
| 10 | major | G-01, M-01, R-010, R-011, R-005/R-008 | Policies without a usable email are only visible via R-010 (should); no notification when a batch is ready or a renewal is at risk; no rule moves the renewal date forward after "renewed". | Make R-010 must or add requirements; notification; next-renewal rule. |
| 11 | major | G-03 vs M-05, C-15 | G-03 "one sitting, without help" is not measured by M-05 (book coverage after 2 weeks); C-15's operator-assisted import contradicts G-03. | Add an unaided-import metric or restate G-03. |
| 12 | major | CPCE L34-5 row, RISK-004 | The QPC 2026-1210 statement has no source; the 2027-10-31 change is not tracked. | Cite conseil-constitutionnel.fr; add to RISK-004 trigger and C-03 scope. |
| 13 | major | NFR-025 vs NFR-015, cost table | Region-loss restore from a weekly copy means RPO up to 7 days; weekly copy has no retention (NFR-015 unverifiable); cost row prices Multi-AZ, not a second region. | RPO per scenario; weekly copy retention ≤ 30 days; price second-region bucket. |
| 14 | minor | operating cost, NFR-032 | No billing alerts; Brevo at 10× unpriced; second email provider, CI/scanning, load-test tooling, concierge mailer uncosted. | Cost table. |
| 15 | minor | NFR-017, NFR-030, NFR-025 vs RISK-007 | 24 h breach notice, 1-business-day support and 8 h RTO depend on one owner; no rule during an owner absence. | State the degraded rule. |
| 16 | minor | NFR-024, cost table | Scaleway DB-DEV-S has no SLA while NFR-024 targets 99%. | Note or change node. |
| 17 | minor | RISK-010 vs C-15, M-05 | RISK-010 uses < 90% and rows; C-15 uses < 70% and the whole book. | Align. |
| 18 | minor | Non-goals, C-06, RISK-006, RISK-008 | Stale 235 h references; RISK-008's ≈ 4 h/week becomes ≈ 3.3 h at 248 h. | Update. |
| 19 | minor | NFR-016 vs NFR-014 | "Immediately" unquantified; client deletion conflicts with the suppression list. | Quantify; keep a suppression entry after deletion. |
| 20 | minor | R-019, R-020, NFR-016 | Trace to G-03/G-04 but serve GDPR compliance. | Trace to C-03. |
| 21 | minor | R-018 | "Warnings beforehand" has no schedule. | Set the schedule. |
| 22 | minor | NFR-020 | 20% VAT unsourced; overseas departments not addressed. | Cite CGI art. 278; note DOM. |

Coverage: all universal and saas checklist lines covered except Operator authN/authZ and audit (#1), controller-data retention (#7), DPA with sub-processors (#8), payment refunds (#6); 10× cost incomplete (#14).

## Owner decision
<!-- Filled by the skill after asking: decision, owner's words, date. -->
2026-10-16 — consistency and sourcing fixes applied without owner decision: #5, #7, #8, #12, #13, #14 (partial), #15–#22. Owner decisions, 2026-10-16:
- #1: Operator role, MFA, Admin-granted ≤ 24 h support access, all actions logged (Q-039 → C-11, NFR-038).
- #2: KC-03 becomes a scope signal (Q-040 → C-01).
- #10: R-010 must, R-023, R-024, paid with R-001's hours; estimate 249 h (Q-041).
- #3/#9: Brevo verified before the first client email on any plan, including multi-tenant sending (Q-042 → C-12).
- #6: no refunds, no proration (Q-043 → C-16).
- #4: structured signature fields only (Q-044 → R-016, NFR-019).
- #11: M-09 added; assisted import is a declared G-03 miss (Q-045).
All findings addressed; re-audit as definition-audit-2.
