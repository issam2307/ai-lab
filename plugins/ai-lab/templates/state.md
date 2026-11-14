---
type: state
schema_version: 2
lab_version: {{lab_version}}
project: {{project-slug}}
types: [{{type}}]
stage: {{new|ongoing}}
mode: quick
step: 1-shape
step_status: in-progress
next_action: "{{command — reason}}"
last_updated: {{YYYY-MM-DD}}
---

# Lab state — {{project name}}

<!-- Machine state lives in the front-matter. The body holds only the append-only approval log, written by lab_check.py. -->

## Approvals

| Step | Date | Decision | Files (id@version) | Owner's words |
|---|---|---|---|---|
