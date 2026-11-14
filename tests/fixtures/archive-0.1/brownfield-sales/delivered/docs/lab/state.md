---
type: state
schema_version: 1
lab_version: 0.1.0-dev
project: salesbook
mode: brownfield
tier: lite
profiles: [processing-pipeline, automation]
phase: 7-delivery
phase_status: done
open_gates: []
next_action: "none — project delivered"
last_updated: 2026-10-17
---

# Lab state — salesbook

<!-- Machine state lives in the front-matter. This body holds only the append-only gate log. -->

## Gate log

| Gate | Date | Decision | Artifacts (id@version) | Owner's words |
|---|---|---|---|---|
| GATE-0 | 2026-10-17 | approved | intake@1.0#122f0914, onboarding@1.0#d83e0acb, brief@1.0#05598b1d | "GATE-0: 1 — Approve." |
| GATE-1 | 2026-10-17 | skipped | — | "GATE-0: 1 — Approve." |
| GATE-2 | 2026-10-17 | skipped | — | "GATE-0: 1 — Approve." |
| GATE-3 | 2026-10-17 | approved | design@1.0#9468340b, ADR-0001@1.0#50cc2132, ADR-0002@1.0#6583521f, ADR-0003@1.0#54dcd6c6 | "1. Approve." |
| GATE-4 | 2026-10-17 | approved | WI-001@1.0#945b2ae3 | "2. Approve WI-001." |
| GATE-4 | 2026-10-17 | approved | WI-003@1.0#356efbba | "3. Approve WI-003." |
| GATE-4 | 2026-10-17 | approved | quality@1.0#0b173fb7, backlog@1.0#7f2b9ac6, WI-002@1.0#1e28338a, WI-004@1.0#3ca98095 | "1. Approve." |
| GATE-5 | 2026-10-17 | approved | conventions@1.0#f716b363 | "1. Approve." |
| ACCEPT | 2026-10-17 | accepted | WI-001@1.0 | "1. Accept — 25 tests green, the cents match, and the .pyc check failing is only because of my cleanup commit." |
| ACCEPT | 2026-10-17 | accepted | WI-002@1.0 | "1. Accept — the units and amounts match my sample, and unknown rows are kept apart." |
| CR-001 | 2026-10-17 | reopened | brief@2.0, design@2.0, backlog@2.0, WI-003@2.0 | "1. Apply." |
| CR-001 | 2026-10-17 | approved | WI-005@1.0#7ae29108 | "1. Approve WI-005." |
| CR-001 | 2026-10-17 | approved | WI-003@2.0#baf49f95 | "2. Approve WI-003 2.0." |
| CR-001 | 2026-10-17 | approved | CR-001@1.0#d3969d3e, brief@2.0#5b9f3a94, design@2.0#a3641be4, backlog@2.0#5429f441 | "3. Approve CR-001." |
| ACCEPT | 2026-10-17 | accepted | WI-005@1.0 | "1. Accept." |
| ACCEPT | 2026-10-17 | accepted | WI-003@2.0 | "1. Accept — the KDP lines with the refunded and royalty columns look right, and my Etsy/Shopify output is unchanged." |
| ACCEPT | 2026-10-17 | accepted | WI-004@1.0 | "1. Accept — I ran it on the KDP folder myself and got the 4 lines; without a rates.csv it refuses with a clear message." |
| GATE-7 | 2026-10-17 | approved | release-0.4.0@1.0#f59207fa | "1. Release." |
| RETRO-1 | 2026-10-17 | approved | retro-1@1.0#2ce2ed25 | "1. A — Approve." |
