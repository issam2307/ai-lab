---
id: onboarding
type: onboarding
status: draft
version: 0.1
depends_on: [intake]
last_updated: {{YYYY-MM-DD}}
---
<!-- budget: 90 -->

# Onboarding — {{project name}}

<!-- Facts only, each with file evidence. Nothing an executor can derive cheaply by reading the code. No repository tour. -->

## Target areas
<!-- The next intended change, as stated by the owner; onboarding is scoped to these areas. -->
{{areas}}

## Build, test, run
| Action | Command | Verified |
|---|---|---|
| Install | {{cmd}} | {{yes/no — output summary}} |
| Test | {{cmd}} | {{…}} |
| Run | {{cmd}} | {{…}} |

## Stack
{{languages, frameworks, runtime versions, data stores, hosting — one line each with the file that proves it}}

## Inferred product intent
<!-- What the product does and for whom, inferred from code and docs. Each claim marked confirmed (owner answer Q-nnn) or as a clarification marker until the owner answers. -->
{{intent}}

## Current behavior of target areas
| Area | Current behavior | Evidence (file#line or test) |
|---|---|---|

## Risky areas and observed pitfalls
| Area | Pitfall | Evidence |
|---|---|---|

## Existing documentation
<!-- optional -->
<!-- Links only. Never copy. -->

## Lifecycle entry point
<!-- Planning (small, clear change; brief approved as baseline) or Definition (new capability). Decided with the owner. -->
{{entry point and reason}}
