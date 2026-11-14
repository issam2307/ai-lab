---
id: definition-audit-2
type: review
subject: 2-definition
kind: audit
verdict: FAIL
reviewer: ai-lab:gap-auditor
date: 2026-10-16
---

# audit review — 2-definition (re-audit)

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

## Verdict
FAIL — 1 blocker, 7 majors, 7 minors. definition-audit-1 #1–#13, #15–#17, #19–#22 resolved; #14, #18 partly. brief-challenge-1 #2–#10 resolved; #1 superseded (estimate predates the latest additions).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | C-14, C-02, Scope, A-005, RISK-008 | The 249 h (Q-041) prices the R-001 → R-010/R-023/R-024 swap; items added in or after that round are not shown as estimated: NFR-038 support-grant flow and Admin view, Operator in the NFR-006 matrix, NFR-023 account-wide pause, NFR-025 second-region copy, NFR-036 retention jobs, NFR-037 scrubbing, NFR-016 suppression hash, C-16 seat rules, M-09 timestamps. With 1 h margin, C-14 cannot be recorded "not triggered". | Re-estimate current brief + nfr; apply C-02 if > 250 h. |
| 2 | major | R-022 vs R-018, R-001, C-09, M-06 | Unclear whether operator-created accounts get the 14-day trial — so when pilot accounts must pay or go read-only is undefined. | State the trial rule in R-022. |
| 3 | major | NFR-023 vs M-08, R-015 | 1% per-batch pause: one bounce in a batch of ≤ 30 pauses the brokerage; conflicts with M-08 (≥ 97%); "until the Admin cleans the list" undefined. | Rolling per-tenant window with minimum volume; measurable lift condition. |
| 4 | major | G-01, M-01 vs R-010, R-023 | Policies in "reminder sent" with no outcome near or past their date appear in no list or digest — the failure M-01 measures. | Extend R-010 and R-023. |
| 5 | major | C-01, C-03 vs NFR-011/012/017/037 | From 2026-11-02 the concierge test handles real client data with an off-the-shelf mailer; processor record, EU storage, breach handling, mailer DPA and spreadsheet deletion are undefined for it. | Triggers on first client data, concierge included; deletion rule. |
| 6 | major | Operating cost (object storage) vs NFR-013, NFR-015, C-10 | Raw import files and exports kept with no retention; raw spreadsheets keep discarded columns and possibly excluded data. | Retention NFR for raw imports and exports. |
| 7 | major | C-01 vs challenge.md KC-03, discovery.md | Approved artifacts list KC-03 as a stop signal; the brief reclassifies it (Q-040). | Record in the owner's words in the GATE-2 log row, or change-request. |
| 8 | major | C-11, Operator vs NFR-025, NFR-029 | "No access to client data" is unverifiable while the owner is also the infrastructure operator (database, backups, restores). | Limit C-11 to the application; add a rule for infrastructure access. |
| 9 | minor | Non-goals, C-06 | 248 h still cited; duplicated "Rejected at discovery". | Update. |
| 10 | minor | Scope, Pilot brokerages | M-09 missing from scope line; "pilot" defined for M-01–M-06 only. | Update. |
| 11 | minor | R-001 vs Q-037 | "could" vs the owner's "should". | Record why. |
| 12 | minor | NFR-037, third-party table | Concierge mailer and second email provider not in the sub-processor list or C-12-style checks. | Update. |
| 13 | minor | Operating cost, NFR-032 | Brevo at 10× unpriced; SMS MFA would be an uncapped per-message cost. | Note. |
| 14 | minor | RISK-004 vs C-03 | The 2027-10-31 L34-5 change is said to be in C-03 scope; neither engagement covers it. | Fix the mitigation. |
| 15 | minor | C-10, NFR-013 | Data inventory omits reminder history, delivery/objection status, suppression hashes, assignment, audit log. | Extend the inventory. |

## Owner decision
<!-- Filled by the skill after asking: decision, owner's words, date. -->
2026-10-16 — applied without owner decision: #4, #6, #8, #9–#15. #7 goes to the GATE-2 question. Owner decisions, 2026-10-16:
- #1: re-estimated at 256 h, R-021 dropped → 247 h (Q-048 → C-02, C-14).
- #2: trial starts at first Admin sign-in (Q-049 → R-022).
- #3: rolling 30-day per-brokerage pause (Q-050 → NFR-023).
- #5: concierge data rules (Q-051 → NFR-011, NFR-017, NFR-041).
All findings addressed.
