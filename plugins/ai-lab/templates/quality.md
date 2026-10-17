---
id: quality
type: quality
status: draft
version: 0.1
depends_on: [brief]
last_updated: {{YYYY-MM-DD}}
---
<!-- budget: 80 -->

# Definition of Ready and Definition of Done — {{project name}}

## Definition of Ready
<!-- The base is fixed: the sizing rules. Add only project-specific conditions. -->
A work item is ready when it passes every AI LAB sizing rule (S1–S8) and its latest readiness review returns PASS — or CONCERNS the owner accepted. Project additions:

| # | Condition | Why |
|---|---|---|

## Definition of Done
<!-- Base lines first, then profile DoD additions, then lines derived from NFRs (cite NFR IDs). Every line must be checkable with evidence. -->
| # | Criterion | Evidence expected | Source |
|---|---|---|---|
| D1 | Every acceptance criterion is MET with evidence | evidence file per AC | base |
| D2 | All verification commands pass | command output in evidence | base |
| D3 | No change outside the item's listed files without a recorded reason | diff | base |
| D4 | Out-of-scope findings logged in deferred.md | deferred.md rows | base |
<!-- tier: full -->
| D5 | Security-relevant change reviewed against the threat model | reference to T IDs | full tier |
<!-- /tier -->
