---
type: state
schema_version: 1
lab_version: {{lab_version}}
project: {{project-slug}}
mode: {{greenfield|brownfield}}
tier: {{lite|standard|full}}
profiles: [{{profile}}]
phase: 0-intake
phase_status: in-progress
open_gates: []
next_action: "{{command — reason}}"
last_updated: {{YYYY-MM-DD}}
---

# Lab state — {{project name}}

<!-- Machine state lives in the front-matter. This body holds only the append-only gate log. -->

## Gate log

| Gate | Date | Decision | Artifacts (id@version) | Owner's words |
|---|---|---|---|---|
