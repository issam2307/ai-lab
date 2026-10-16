---
id: {{subject}}-{{kind}}-{{n}}
type: review
subject: {{ID or phase}}
kind: {{readiness|acceptance|audit|challenge}}
verdict: {{PASS|CONCERNS|FAIL|ACCEPT|REJECT}}
reviewer: {{ai-lab:agent-name}}
basis: []
date: {{YYYY-MM-DD}}
---

# {{kind}} review — {{subject}}

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only.
     Readiness records: set `basis` to the output of `lab_check.py basis <WI>` at review time — the JIT check compares it. -->

## Verdict
{{verdict and one-line reason}}

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|

## Per criterion
<!-- optional -->
<!-- Acceptance: one row per AC and per DoD line. Readiness: one row per sizing rule. -->
| Criterion | Result (MET / NOT MET / NO EVIDENCE · PASS / FAIL) | Evidence |
|---|---|---|

## Owner decision
<!-- Filled by the skill after asking: decision, owner's words, date. -->
{{decision}}
