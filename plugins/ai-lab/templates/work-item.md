---
id: WI-{{nnn}}
type: work-item
status: draft
version: 0.1
depends_on: []
last_updated: {{YYYY-MM-DD}}
profile: {{profile}}
epic: {{EP-nn|none}}
traces: [{{R-nnn}}]
kind: {{new|modify|fix}}
execution: todo
risk_flags: []
files: [{{path}}]
size: {{S|M}}
---
<!-- budget: 90 -->

# WI-{{nnn}}: {{title — verb + object}}

## Goal
{{one sentence: what is true after this item that was not true before}}

## Context
<!-- Links with anchors to every piece of context the executor needs, and one line saying what to take from each. Nothing else needs to be read. -->
- {{[design § data](../../03-design/design.md#data) — the X entity and its fields}}

## Acceptance criteria
<!-- 1 to 5 criteria. More than 5 → split the item. -->
### AC-1: {{title}}
- Given {{precondition}}
- When {{action}}
- Then {{observable outcome}}
- Verify: {{command or check that proves it}}

## Files / components
<!-- Same list as front-matter `files`, with one line on the expected change. -->
- `{{path}}` — {{change}}

## Behavior
<!-- optional -->
<!-- Required when kind is modify or fix. -->
- Current: {{…}}
- Expected: {{…}}
- Unchanged: {{behaviors that must not change — each becomes a regression check}}

<!-- profile: saas -->
## Touchpoints
<!-- optional -->
{{API endpoints, UI screens, tables/migrations touched; tenant-isolation note}}
<!-- /profile -->
<!-- profile: processing-pipeline -->
## Run specification
{{entry point and config or workflow file, pinned versions (hashes), seed and parameters, inputs, evaluation metric and threshold}}
<!-- /profile -->
<!-- profile: digital-product -->
## Asset specification
{{format, dimensions, variants and target channels, licence constraints, QA checklist lines}}
<!-- /profile -->
<!-- profile: automation -->
## Run behavior
{{trigger, idempotency key, failure/retry behavior, rate limits, dry-run command}}
<!-- /profile -->

## Out of scope
- {{…}}

## Verification
<!-- Commands or checks to run, in order, and what passing looks like. -->
{{commands}}

## Rollback
<!-- optional -->
<!-- Required when risk_flags is not empty: how to undo, and how fast. -->
