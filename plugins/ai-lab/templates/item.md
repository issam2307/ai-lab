---
id: WI-{{nnn}}
type: item
status: draft
version: 0.1
depends_on: [plan]
last_updated: {{YYYY-MM-DD}}
type_profile: {{type}}
traces: [{{R-nnn}}]
kind: {{new|modify|fix}}
execution: todo
risk_flags: []
files: [{{path}}]
size: {{S|M}}
hours: {{n}}
---
<!-- budget: 90 -->

# WI-{{nnn}}: {{title — verb + object}}

## Goal
{{one sentence: what is true after this item that was not true before}}

## Context
<!-- Links with anchors to everything the builder needs, one line each saying what to take from it. Nothing else needs to be read. -->
- {{[plan § data](../plan.md#data) — the X record and its fields}}

## Acceptance criteria
<!-- 1 to 5. More than 5 → split the item. -->
### AC-1: {{title}}
- Given {{precondition}}
- When {{action}}
- Then {{observable outcome}}
- Verify: {{command or check that proves it}}

## Files
- `{{path}}` — {{expected change}}

## Behaviour
<!-- optional -->
<!-- Required when kind is modify or fix. -->
- Current: {{…}}
- Expected: {{…}}
- Unchanged: {{behaviours that must not change — each has a regression check above}}

<!-- type: saas -->
## Touchpoints
<!-- optional -->
{{endpoints, screens, tables or migrations touched; how account separation is kept}}
<!-- /type -->
<!-- type: game -->
## Play check
<!-- optional -->
{{target platform build, performance target, what a playtester should see}}
<!-- /type -->
<!-- type: digital-product -->
## Asset specification
<!-- optional -->
{{format, dimensions, variants and channels, licence constraints, checklist lines}}
<!-- /type -->
<!-- type: automation -->
## Run behaviour
<!-- optional -->
{{trigger, inputs and outputs, safe re-run key, retries, rate limits, dry-run or sample-run command, quality measure}}
<!-- /type -->

## Out of scope
- {{…}}

## Verification
<!-- Commands or checks to run, in order, and what passing looks like. -->
{{commands}}

## Rollback
<!-- optional -->
<!-- Required when risk_flags is not empty: how to undo, and how fast. -->
