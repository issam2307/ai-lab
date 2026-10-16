---
id: design
type: design
status: draft
version: 0.1
depends_on: [brief, nfr]
last_updated: {{YYYY-MM-DD}}
---
<!-- tier: lite -->
<!-- budget: 140 -->
<!-- /tier -->
<!-- tier: standard full -->
<!-- budget: 220 -->
<!-- /tier -->

# Solution design — {{project name}}

<!-- Every section answers "what must an executor know that the code will not tell them". Reference R/NFR IDs; structural choices get an ADR. Headings are link targets for work items: keep them stable. -->

## Overview
<!-- One paragraph + one diagram (Mermaid) of components/steps and external parties. -->
{{overview}}

## Components
| Component / step | Responsibility | Implements | Owned data |
|---|---|---|---|

## Data
<!-- Entities/assets, key fields, ownership, retention, personal-data flags. -->
{{data}}

## Integrations
| External party | Purpose | Interface | Limits / terms | Failure handling |
|---|---|---|---|---|

<!-- profile: saas -->
## Tenancy and access
{{tenancy model, isolation point, roles and permissions}}

## API surface
{{resources, versioning, error model}}
<!-- /profile -->

<!-- profile: genai-pipeline -->
## Pipeline graph
{{steps/nodes with inputs and outputs; workflow files}}

## Models and assets
| Model / LoRA / node | Source | Hash / version | License |
|---|---|---|---|

## Compute budget
{{GPU/API, cost per asset, cost per training run, throughput}}

## Evaluation
{{metric, threshold, reference set, who reviews}}
<!-- /profile -->

<!-- profile: digital-product -->
## Asset production
{{pipeline from source files to deliverables, tools}}

## Formats and packaging
{{formats, dimensions, variants, file naming, delivery method}}

## Licensing and attribution
{{buyer license, third-party assets and their licenses}}
<!-- /profile -->

<!-- profile: automation -->
## Process flow
{{steps, triggers, schedules (Mermaid)}}

## Idempotency and retries
{{idempotency keys, retry/backoff, dedup}}

## Human approval points
{{which actions wait for a human, how they are presented}}

## Kill switch and alerting
{{how to stop everything, who is alerted, on what}}
<!-- /profile -->

## Security
{{authN/authZ, secrets, data protection — reference NFR IDs}}

## Verification strategy
<!-- How each NFR and kind of requirement will be proven: test levels, tools, environments, evidence produced. -->
{{strategy}}

## Operability
{{deployment, environments, monitoring, backup/restore, rollback}}

## Decisions
<!-- Index of ADRs with one line each. -->
| ADR | Decision | Status |
|---|---|---|

## Open design questions
<!-- optional -->
