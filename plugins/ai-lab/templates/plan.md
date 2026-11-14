---
id: plan
type: plan
status: draft
version: 0.1
depends_on: [brief]
last_updated: {{YYYY-MM-DD}}
---
<!-- budget: 100+10/item -->

# Plan — {{project name}}

## Solution
<!-- Written by the architect. The simplest shape that meets every requirement and quality requirement in the brief within its constraints, in at most 10 lines; then one `###` subsection per component, stage or flow so items can link to it precisely. -->
{{solution}}

<!-- type: saas game digital-product automation other -->
<!-- Use the type profile's "Plan sections" as the subsections. -->
<!-- /type -->

## Decisions
<!-- Choices that are expensive to reverse, constrain several items, or carry cost or licence weight. Prices, limits and licence terms come with a source URL, or are logged as unverified in assumptions.md. -->
| ID | Decision | Chosen | Alternative considered | Why | Cost / licence | Source |
|---|---|---|---|---|---|---|

## How it is checked
<!-- For each quality requirement and each kind of requirement: how it is proven (test, tool, sample, measurement). Items turn these into Verify lines. -->
| What | Checked by | Evidence |
|---|---|---|

## Done rules
<!-- Every item meets these before it is accepted. The base lines, plus the type profile's "Done additions", plus one line per quality requirement items must prove. -->
| ID | Rule | Evidence expected |
|---|---|---|
| DONE-1 | Every acceptance criterion's Verify command ran and passed | evidence record |
| DONE-2 | No test or check weakened or removed | the diff |

## Shared rules
<!-- Written by the planner: every format, naming rule or interface more than one item relies on, written once. Items link here instead of restating it. -->
| Rule | Definition | Used by |
|---|---|---|

## Item order
<!-- Written by the planner: in dependency order; the first items test the riskiest assumption. -->
| # | Item | Size | Hours | Depends on | Risky because |
|---|---|---|---|---|---|

**Total:** {{hours}} h against {{available time and its source}}.

## Coverage
<!-- One row per requirement in the brief: the items that deliver it, or "not now — reason" only when the brief already says so. -->
| Requirement | Items |
|---|---|

## Not in this version
<!-- optional -->
<!-- Items cut to fit the time available, with the hours each saves. -->
