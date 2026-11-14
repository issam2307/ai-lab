---
id: CR-001-audit-1
type: review
subject: CR-001
kind: audit
verdict: FAIL
reviewer: ai-lab:gap-auditor
date: 2026-10-17
---

# audit review — CR-001 (re-scope to the C-02 ceiling)

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

Artifacts audited: CR-001@0.1, brief@1.0, nfr@1.0, risks@1.0, challenge@1.0, discovery@1.0, design@0.1, threat-model@0.1 (ux and ADRs through design.md references). lab_check: 0 errors; warnings: design.md 531/220, ux.md 143/140, CR-001 90/80, the new T-025 risk ID dangling (defined at apply).

## Verdict
FAIL — 2 blockers, 9 majors, 1 minor. Arithmetic checks: 3 + 2 + 1 + 1 + 3 + 3.5 + 8 + 5 + 24 + 12 + 4 − 6 = 60.5; 308.5 − 60.5 = 248 h. Not yet traceable (#3, #4).

## Findings
| # | Severity | Location | Finding | Fix |
|---|---|---|---|---|
| 1 | blocker | CR-001 Impact rows "brief: C-02, C-14, A-005" and "challenge: KC-04" | C-02, C-14 and challenge A-005 say that above 250 h the project takes the single-tenant fallback; KC-04 kills above 300 h. The CR re-scopes the multi-tenant MVP and calls C-02 and KC-04 "unchanged". The 308.5 h firing is recorded nowhere in challenge.md. Defensible reading (KC-04's check date is 2026-10-30, and the estimate by then is 248 h) is not recorded. | Edit the C-02 and C-14 response clause ("re-scope to ≤ 250 h or single-tenant fallback"); record the 308.5 h → 248 h reading and Q-077 against KC-04 (challenge 2.0, or at least the CR gate row). |
| 2 | blocker | CR-001 Impact table | IDs made false and not listed: NFR-015 (30-day Admin export, R-018 deletion, scheduled-deletion test); NFR-016 (R-019 export ≤ 2 min); NFR-006, NFR-007 (export as an audited Admin action); NFR-030 (outage-notice mechanism was rows 10–11); NFR-032 ("second email provider"); M-07 ("Stripe subscriptions"); R-020 (period end without a subscription); brief Users and actors (Admin subscribes, manages seats, exports; Operator data access); nfr Compliance table (PCI "Hosted Checkout"; GDPR Art. 20 cites R-019); RISK-011 (TEM in provider list); RISK-002 text. | Add each one as an edit row with its new wording. |
| 3 | major | Cuts #6 (rows 4, 11, 27) | 3.5 h inferred, not confirmed, and larger than the 2 h margin. Row 4 holds only if no `/webhooks/stripe` remains; row 11 includes the outage-notice procedure that NFR-030 (kept) requires; row 27 enforces C-16 and NFR-015 for R-020 (kept). Putting rows 11 and 27 back gives 250.0 h. | Owner confirms each row explicitly; manual replacements written into NFR-030 and R-020 / NFR-015. |
| 4 | major | Cuts #7–#11, Q-079 | Cut hours are "rough figures", not traced to the 247 h baseline (Q-048). NFR-034's 4 h may include Gatling and staging work that NFR-026's load test still needs. The NFR-028 deferral cites Q-079 and Q-084, and neither question names NFR-028. | Owner confirms the figures are hours removed from the 247 h; confirm the 1× NFR-026 load test stays; source the NFR-028 deferral. |
| 5 | major | R-019, C-11, NFR-039 (Q-081) | Operator export is under-specified: request not authenticated (compare the Q-061 call-back); no delivery channel (no client data by email; NFR-040, NFR-008 apply); no tenant scoping (`rd_owner` bypasses RLS, but NFR-001 names exports); no response time; not in the tenant's audit log. Widens T-023. | Call-back; script under tenant context with a cross-tenant test; encrypted file through export storage with 7-day expiry; tenant audit event; response time checked against GDPR Art. 12(3) and 28(3)(e). |
| 6 | major | R-017, C-16, NFR-020, NFR-022, Operating cost | Payment-link claims have no source: SAQ A scope, L441-9 invoices, Stripe-kept invoices (NFR-036), whether the 0.7% Billing fee applies, seat quantity changes, card update and cancel without a Portal. The overseas-VAT check and lapsed-payment detection have no manual replacement. | Verify against the Stripe Payment Links documentation and the PCI guide; second legal engagement checks an invoice; state the onboarding VAT check and how often failed payments are checked. |
| 7 | major | R-023; G-01 | R-023 closed a G-01 gap (Q-041); removed with no replacement or risk, and not in the self-serve CR list. | New RISK (trigger: M-01 > 0 in a pilot month; response: reinstate R-023), or a cheaper variant. |
| 8 | major | "self-serve CR"; G-04, M-07, Scope | The self-serve CR has no trigger; its carried list is incomplete (rows 4, 24–26, R-019 screen, rows 9–11, R-023); with R-001 added it breaks C-02 again. Nothing says how non-pilot brokerages pay before then. | Scope names the trigger, the carried items with their hours, whether it sits outside C-02, and the billing rule for non-pilot tenants. |
| 9 | major | M-01, M-03, M-05, M-08, M-04 (Q-080) | Measured brokerages self-report monthly; M-03 feeds KC-05 (weekly); no screen gives M-01 or M-05 directly; screenshots by email would carry client data; M-04 "by observation" has no sample size and contradicts its "Timestamps" source. | Operator reads counts under a short support grant (C-11, NFR-038, audited), weekly for M-03; set a minimum number of observed batches for M-04. |
| 10 | major | "New manual work"; C-05, RISK-007, RISK-008 | Manual work not estimated: billing and seat counts, failed-payment checks, read-only switch, D-7 and D-1 warnings, manual deletion, exports, metrics, M-04 sessions, outage Admin list. RISK-008 only updated to "248 h"; design's 4.75 h/month is out of date. | Estimate h/month; add to RISK-008 and owner workload; check against C-05. |
| 11 | major | R-018/C-09, R-019, M-*, RISK-002, Stripe row | Statements with no number: "larger residual", "manual reconciliation", "on a lapsed payment", "warnings … manual", "report monthly", "written request", "tracked by the owner". | Give each a number and a verification method. |
| 12 | minor | Impact row "design, ux, threat-model, ADR-…" | Revision list misses ADR-0009, ADR-0010, ADR-0011, A-023, and threat rows T-012, T-020, T-023, T-031, T-038, T-055, T-056. | List them for the design revision (/ai-lab:design). |

## Coverage
Covered: performance (NFR-026), availability, security, privacy, legal, platform terms, operating cost, third-party dependencies (RISK-002 accepted, Q-083), tenant isolation, sessions, rate limits, cost per tenant at 10×, accessibility, payment (to re-verify, #6). Missing: operations and support (outage notice, #3), failure modes (lapsed-payment detection, #6), owner workload (#10). Discovery needs no change; challenge needs at least the KC-04 record (#1); G-04 stays if the self-serve CR is defined (#8); G-01 stays with the R-023 risk (#7).

## Owner decisions proposed by the auditor
1. C-02 response clause and KC-04 record — (a) rewrite C-02 and C-14, note the 308.5 h → 248 h reading in challenge 2.0 (Recommended); (b) CR and gate log only; (c) single-tenant fallback.
2. Rows 4, 11, 27 — (a) cut, with manual replacements in NFR-030 and R-020 / NFR-015 (Recommended); (b) put rows 11 and 27 back, 250.0 h. Confirm the 1× NFR-026 load test stays.
3. Self-serve CR trigger and non-pilot payment — (a) KC-03 trigger, outside C-02, cap on payment-link tenants; (b) pilots only until that CR (Recommended).
4. G-01 without R-023 — (a) new RISK with an M-01 trigger (Recommended); (b) reinstate R-023 by cutting 8 h elsewhere.
5. Metrics and export authorization — (a) short support grants for counts; call-back and encrypted file for exports (Recommended); (b) counts-only self-report template.
