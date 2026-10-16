---
id: definition-audit-1
type: review
subject: brief
kind: audit
verdict: FAIL
reviewer: ai-lab:gap-auditor
date: 2026-10-16
---

# audit review — brief

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

## Verdict
FAIL. There are 2 blockers: goal G-03 contradicts the accepted RISK-001, and the test results that authorise the build (C-01) are not recorded in any artifact. Audited: brief.md (Lite, profile automation) against intake.md and discovery.md; lab_check 0 errors, 0 warnings.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | G-03 vs RISK-001; M-05 | G-03 ("time saved outweighs running cost and build effort", judged monthly) cannot be met, because the accepted payback is ~19–29 months. No metric compares time saved with cost; M-05 checks cost only | /ai-lab:define |
| 2 | blocker | Scope "Test results", C-01 | The KC-01 and KC-02 results and the pre-written script-fixable list have no record. discovery.md#problem lists only tag-format errors and re-attaching files or pasting notes; "template reformatting" being on the list cannot be checked | /ai-lab:define |
| 3 | major | Problem and value, C-01 vs discovery#problem | "Re-attaching files" is setup, which the text-only timer leaves out. Either the 14-min baseline is not comparable with M-01, or only template reformatting explains the promised 5-min saving | /ai-lab:define |
| 4 | major | R-005 vs NFR-002 vs M-03 | "Fix or flag" lets a draft that breaks a rule reach the owner, while NFR-002 and M-03 require 100 %. M-03 is measured by the tool's own checker, so it can never catch a gap in the checker | /ai-lab:define |
| 5 | major | NFR-003, M-05, C-04, RISK-006 | No cost limit or alert before the invoice; RISK-006 page cap has no number; A-008 unproven until design | /ai-lab:define |
| 6 | major | NFR-001 | "Prohibited practices" not covered: third-party brand names or misleading claims in titles and tags. Verify against Etsy's IP Policy and Seller Policy | /ai-lab:define |
| 7 | major | R-002, M-04 | The PDF benefit was measured on a chat product that took the whole PDF. With extracted text only, planner PDFs may yield little text, so M-04 ≤ 2 may not carry over | /ai-lab:define |
| 8 | minor | R-007 vs NFR-005 | "Missing input" is ambiguous (the PDF is optional); R-007 is a should while NFR-005 makes the same behaviour mandatory | /ai-lab:define |
| 9 | minor | R-005, NFR-002 | The checker covers only a subset of Etsy's rules; verify title character rules and the full tag character set | /ai-lab:define |
| 10 | minor | C-06 | "Only from…" cannot be checked when an LLM writes the draft; "past listings" is undefined. Reword as "no external keyword data" | /ai-lab:define |
| 11 | minor | R-010 | No trigger to revisit if a future product is created with AI | /ai-lab:define |
| 12 | minor | RISK-005; data | Provider data retention not covered; where the style file, run log and drafts are stored and backed up is not stated | /ai-lab:define |
| 13 | minor | Quality bar n/a line | "Far below provider limits" has no source; verify at design | /ai-lab:design |
| 14 | minor | C-07, M-02 | No rule if fewer than 10 tool-drafted listings exist by 2026-12-18; no action when M-02 is between 7 and 8 | /ai-lab:define |
| 15 | minor | Non-goals, Q-012 | A free 30-min trial of Etsy's Writing Assistant is cheap compared with a 16–24 h build | /ai-lab:define |
| 16 | minor | Coverage: operations | No owner or procedure for updating the checker's limits, refreshing the style file, or updating dependencies | /ai-lab:define |

## Per criterion
<!-- optional -->
| Criterion | Result (MET / NOT MET / NO EVIDENCE · PASS / FAIL) | Evidence |
|---|---|---|
| Universal: performance, availability, secrets, failure modes, third-party, owner workload | PASS | NFR-006, RISK-004, NFR-004, NFR-005, C-08 |
| Universal: legal / platform terms | PASS (partial) | NFR-001, RISK-003; prohibited practices missing (#6) |
| Universal: operating cost | PASS (partial) | NFR-003, M-05; no limit or alert (#5) |
| Universal: operations and support; data retention | FAIL | #16, #12 |
| Universal: authN/authZ | NOT MET | n/a not justified (local single user implied) |
| Automation: rate limits, HITL, GDPR, secrets/OAuth, alerting, cost | PASS | n/a line, C-03, NFR-004, NFR-005 |

## Owner decision
<!-- Filled by the skill after asking: decision, owner's words, date. -->
Owner answers, 2026-10-16 (define round 2), applied to brief.md:
- #1: G-03 rewritten as AI cost ≤ €20 and time saved ≥ 50 min, with the new metric M-06 (3a).
- #2: script-fixable list and per-listing log recorded in brief#test-results (1a). The list date is pending as Q-017.
- #3: text review only; ~7 of 14 min were template reformatting, re-attaching files ~2 min untimed (2a).
- #4: blocking flag; NFR-002 now reads "no unflagged violation"; M-03 is measured by Etsy accepting the paste (4a).
- #5, #7: cost guard R-011 and PDF pilot measurement (RISK-006, RISK-007) accepted.
- #6: brand-name rule R-012 accepted.
- #8–#14, #16: wording and operations bundle accepted.
- #15: Writing Assistant trial C-10 accepted.

Owner's words: "I accept all four."
