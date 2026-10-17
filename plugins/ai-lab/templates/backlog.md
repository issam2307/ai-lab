---
id: backlog
type: backlog
status: draft
version: 0.1
depends_on: [brief, quality]
last_updated: {{YYYY-MM-DD}}
---
<!-- budget: 120 -->

# Backlog — {{project name}}

<!-- Written by ai-lab:backlog-planner. Add `design` to depends_on when a design exists. -->

<!-- tier: full -->
## Milestones
<!-- Each milestone is a releasable increment. Release criteria are checked by /ai-lab:release-readiness. -->
| ID | Milestone | Outcome (goals / metrics) | Release criteria |
|---|---|---|---|
<!-- /tier -->
<!-- tier: standard -->
## Milestones
<!-- optional -->
| ID | Milestone | Outcome (goals / metrics) | Release criteria |
|---|---|---|---|
<!-- /tier -->

<!-- tier: standard full -->
## Epics
| ID | Epic | Requirements | Milestone |
|---|---|---|---|
<!-- /tier -->

## Shared contracts
<!-- optional -->
<!-- Formats, rules and interfaces more than one item relies on. Each is defined here once (or cites the design section that defines it); items link #shared-contracts instead of restating it. -->
| Contract | Rule | Used by | Defined in |
|---|---|---|---|

## Delivery order
<!-- Topological order: every item comes in a later wave than each item it depends on. Items in one wave are parallel-safe (no shared files). -->
| Wave | Item | Epic | Depends on | Size | Hours |
|---|---|---|---|---|---|

## Coverage
<!-- One row per requirement R-nnn in the brief: the items that deliver it, or "deferred — <reason, owner answer Q-nnn or Supersedes line>". lab_check refuses uncovered requirements at the gate. -->
| Requirement | Work items |
|---|---|

## Planning decisions
<!-- optional -->
<!-- Owner answers taken during planning (milestone cut, deferrals, scope calls). Supersedes lines go here too. -->
| ID | Question | Answer | Date |
|---|---|---|---|

## Risks accepted in this phase
<!-- optional -->
<!-- New risks found in this phase and accepted by the owner (Q-nnn). The approved risk register is not edited; release-readiness reads these sections too. -->
| ID | Risk | Likelihood | Impact | Response (owner answer) |
|---|---|---|---|---|
