---
id: CR-001
type: change
status: approved
version: 1.0
depends_on: []
last_updated: 2026-11-14
---

# CR-001: Six hours a week and a working pipeline within six weeks

## Change
Owner's reply in Plan (2026-11-14): "One correction: I have about 6 hours a week in the evenings, and I want a working pipeline within 6 weeks."
The brief assumed about 5 hours a week (C-05, A-012) and set no deadline. The owner's time becomes 6 hours a week (C-05) and a new constraint sets a working pipeline by 2026-12-26 (C-07), about 36 hours of owner time including the owner's own tasks. "Working pipeline" is taken as the end-to-end path for one piece: style model trained, candidates generated, enlarged, finished and exported to print sizes, with backup (A-061).

## Impact
| File or ID | What happens | Action (edit / supersede / none — why) |
|---|---|---|
| brief C-05 | 5 h/week becomes 6 h/week, owner's words | edit |
| brief C-07 | New deadline constraint: working pipeline by 2026-12-26 | edit (added) |
| brief Not now | Character models (R-003, must) and remake/prune move after the working pipeline; the style check stays in (O-035) | edit (line added) |
| plan Item order, Coverage, Not in this version | Items re-fitted to 36 h within 6 weeks, owner tasks included; cut items listed with hours saved | edit (plan is still draft in this step) |
| G-01, S-01, S-02 dates | Unchanged: they measure results after the pipeline works | none — later than the new deadline |

## Cost
Planner refit: 12 items, 49 h of items plus about 6 h of owner tasks = 55 h, against 36 h by 2026-12-26 — about 19 h over. By 2026-12-26: PC checked, memory fit proven, safety check, safe writes, training set, a trained style model and its backup (items 1–7, about 32 h). The full working pipeline lands about 2027-01-19. Moved to "Not in this version": WI-009 style check (4 h), WI-012 character model (5 h), WI-013 remake and prune (6 h) — 15 h of items and about 2 h of owner tasks. New risk: the owner's stop rule (S-01) needs the style check, which is now outside this version.
Owner accepted (reply "ok"): keep the pipeline whole (O-034) and put the style check back after the first generated set (O-035). Final: 13 items, 53 h of items + 7.5 h of owner tasks = 60.5 h; by 2026-12-26 a checked PC and a trained, backed-up style model; first style score about 2027-01-05; full working pipeline about 2027-01-26. Not in this version: WI-012 character model (5 h), WI-013 remake and prune (6 h).
