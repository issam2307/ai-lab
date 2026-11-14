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
| brief | 0.1 | [brief](../02-definition/brief.md) |

## Decisions made in this phase
- **Build authorised (C-01).** KC-01 passed: median 8 of 13 tags kept. KC-02 says build: the baseline median was 14 min, about 7 of which went on template reformatting. That cause was on the list you wrote on 2026-10-16 before baseline listing 1 ([Test results](../02-definition/brief.md#test-results)).
- **Goals.**
  - G-01: review ≤ 9 min (M-01).
  - G-02: paste-ready drafts (M-03, M-04, M-07).
  - G-03: AI cost ≤ €20 and an average saving of ≥ 5 min per listing each month (M-05, M-06).
- **Requirements (13): 12 must, 1 could.**
  - The tool reads notes.txt and the PDF (R-002).
  - The tool fixes the template layout; the model writes only the section content (R-004).
  - Etsy format check with blocking flags (R-005).
  - Cost guard at €15 (R-011).
  - No brand names unless they are in notes.txt (R-012).
  - Only facts found in the inputs (R-013).
  - No AI-use line (R-010).
  - Saving drafts to files (R-009) is the only could.
- **Not in v1:** image ordering, Etsy API or publishing, keyword data or a pasted keyword list (Q-014).
- **Constraints.**
  - Build capped at 2–3 days. At 24 h, ship the musts and drop R-009 first (C-08).
  - A 30-min Etsy Writing Assistant trial before the build starts (C-10).
  - Etsy's rules are re-verified at plan (C-09).
- **Supersedes:** discovery KC-03. The check-by date stays 2026-12-18. With fewer than 10 tool-drafted listings by then, decide on those available if there are ≥ 5, otherwise extend once to 2027-01-31 (C-07). **Your approval confirms this.**

## Open questions
<!-- optional -->
- None blocking. Q-012 (Writing Assistant) runs as the C-10 trial before the build.

## Risks to accept
<!-- optional -->
- RISK-001 (payback ~19–29 months), RISK-003 (Etsy's AI rules confirmed by your reading only) and RISK-005 (PDFs sent to the AI provider, on condition of a no-training provider). All three were accepted by you on 2026-10-16.
- Mitigated: RISK-002 (tags borderline), RISK-004 (single provider), RISK-006 (PDF cost), RISK-007 (thin PDF text).

## Check and review results
- **lab_check:** 0 errors, 1 warning. The warning is that brief.md is 128 lines against a budget of 110, because of the Test results and audit fixes.
- **Reviewers:** ai-lab:gap-auditor.
  - [Pass 1](definition-audit-1.md): FAIL, with 2 blockers, both fixed.
  - [Pass 2](definition-audit-2.md): CONCERNS, with 0 blockers. All 12 findings were fixed by your "fix now" decision.
  - No third pass.

## Owner decision
**Approved** on 2026-10-16. In the owner's words: "Approved, including the KC-03 change." This confirms the Supersedes line for KC-03. Design is not skipped ("a) Run design"). The brief is approved at version 1.0, and the next phase is 3-design.
