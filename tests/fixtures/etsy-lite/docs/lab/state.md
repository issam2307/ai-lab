---
type: state
schema_version: 1
lab_version: 0.1.0-dev
project: papernest-listing-drafter
mode: greenfield
tier: lite
profiles: [automation]
phase: 5-enablement
phase_status: in-progress
open_gates: []
next_action: "/ai-lab:generate-team — generate the execution team and conventions"
last_updated: 2026-10-17
---

# Lab state — PaperNest Listing Drafter

<!-- Machine state lives in the front-matter. This body holds only the append-only gate log. -->

## Gate log

| Gate | Date | Decision | Artifacts (id@version) | Owner's words |
|---|---|---|---|---|
| GATE-0 | 2026-10-16 | approved | intake@1.0 | "Approve. Looks right, go ahead." |
| GATE-1 | 2026-10-16 | go-with-conditions | discovery@1.0 | "a) Go with conditions. Agreed — I run the tests first." |
| GATE-2 | 2026-10-16 | approved | brief@1.0 | "a) Approve. Approved, including the KC-03 change. Design: a) Run design." |
| GATE-3 | 2026-10-17 | approved | design@1.0, ADR-0001@1.0, ADR-0002@1.0, ADR-0003@1.0 | "a) Approve. The design matches what I want — local script, no Etsy calls, Claude API." |
| GATE-4 | 2026-10-17 | approved | WI-004@1.0 | "4. a) Approve." |
| GATE-4 | 2026-10-17 | approved | WI-005@1.0 | "5. a) Approve — I'll confirm the OneDrive backup before it starts." |
| GATE-4 | 2026-10-17 | approved | WI-006@1.0 | "6. a) Approve." |
| GATE-4 | 2026-10-17 | approved | WI-010@1.0 | "7. a) Approve." |
| GATE-4 | 2026-10-17 | approved | WI-013@1.0 | "8. a) Approve — the spend is capped at 6 drafts." |
| GATE-4 | 2026-10-17 | approved-with-changes | quality@1.0, backlog@1.0, WI-001@1.0, WI-002@1.0, WI-003@1.0, WI-007@1.0, WI-008@1.0, WI-009@1.0, WI-011@1.0, WI-012@1.0, WI-014@1.0, WI-015@1.0 | "1. a) Continue. 2. a) Approve with changes. 3. a) Exit 1 and print the row for me to paste by hand." |
