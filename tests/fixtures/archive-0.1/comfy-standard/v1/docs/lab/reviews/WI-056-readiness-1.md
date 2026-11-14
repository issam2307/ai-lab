---
id: WI-056-readiness-1
type: review
subject: WI-056
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, brief@1.0, challenge@1.0, design@1.0, nfr@1.0, quality@0.1, WI-056#e2f44da7]
date: 2026-10-17
---

# readiness review — WI-056

## Verdict
FAIL — the one config change under test (the experiment's hypothesis) is left to the executor, and the linked artifacts contradict each other on how a cloud run is handled.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 / S1 | "The change from TA-01 is chosen by the executor": the hypothesis of a KC-02 experiment with no owner sign-off; "one change" is undefined (one key? one subset change?). | `/ai-lab:plan` at trigger time: write the change from the TA-01 verdict notes, owner-approved, before readiness |
| 2 | major | AC-1 | `git diff --no-index` on the toml files cannot show a caption or subset change, which ADR-0003 allows; Verify could pass with an unstated caption change. | `/ai-lab:plan`: include the caption hash diff from the manifest |
| 3 | major | risk | Planner decision says a cloud run "follows WI-055's procedure" here, but WI-055's Out of scope says any other cloud attempt needs its own item; if it happens here, `money`/`external-party` flags and Rollback are missing. | `/ai-lab:plan`: "on NFR-010 failure, stop and report; a separate cloud item follows" |
| 4 | major | DoR / plan | KC-02 is due 2026-11-14 (challenge), but the calendar puts contingent attempts in week 6 (11-21–11-27) with no accepted risk; the executor cannot tell whether KC-02 has already fired. | `/ai-lab:plan` (owner answer or risk), or `/ai-lab:change-request` to move the date |
| 5 | minor | S4 / AC-5 | AC-5 needs `export` (WI-041) and `regen` (WI-042), neither in `depends_on`; which design is generated for the new reference is unstated. | `/ai-lab:plan` |

Invented decisions: the TA-02 config change, and what counts as "one" change.

## Owner decision
—
