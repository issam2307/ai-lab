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

<!-- profile: processing-pipeline -->
## Pipeline graph
{{one row per stage: name · input (format, location) · output (format, location) · engine · config or workflow file · where it runs; the input and output columns are the contracts between stages}}

## Models and assets
| Engine / model / library / dataset | Source | Hash / version | Licence |
|---|---|---|---|

## Compute budget
{{compute or API used, cost per output unit and per training or batch run, throughput, spending cap}}

## Evaluation
{{metric, threshold, reference set, who reviews; storage, naming and lineage of outputs}}
<!-- /profile -->

<!-- profile: digital-product -->
## Asset production
{{pipeline from source files to deliverables, tools}}

## Formats and packaging
{{formats, dimensions, variants per channel, file naming, delivery method}}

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

## Risks accepted in this phase
<!-- optional -->
<!-- New risks found in this phase and accepted by the owner (Q-nnn). The approved risk register is not edited; release-readiness reads these sections too. -->
| ID | Risk | Likelihood | Impact | Response (owner answer) |
|---|---|---|---|---|
