# Status rules

| Transition | Who | How |
|---|---|---|
| (new) → `draft` | any skill or producing agent | on creation |
| `draft` → `approved` | the step's skill, **only** on the owner's reply | `lab_check.py approve` — refuses placeholders and check errors; version becomes `1.0` (or the next MAJOR after a reopen); appends the approval row with the owner's words |
| `approved` → `draft` (reopened) | `/lab:change`, or a step applying a fix to an earlier step's file | `lab_check.py reopen --cr CR-nnn` — MAJOR bump, `reopened` row |
| any → `superseded` | `/lab:change` (approved files, with `--cr`); the planner for a **draft** item it replaces | the file is kept, never deleted |

Hard rules:
- Agents write `draft` only. The challenger and the acceptance checker write nothing.
- Nothing is approved from silence, from an answer about something else, or from an earlier approval. "ok" to the step's closing line is an explicit approval (`interaction.md` §7).
- Item `execution`: `todo` → `in-progress` (`lab_check.py start-item`: approved, every `depends_on` item accepted, no open change touches it; records `base_commit`) → `delivered` (`/lab:build`, before the acceptance check) → `accepted` or `rejected` (`lab_check.py accept-item`, on the owner's reply; `accepted` needs an evidence record). `rejected` → `in-progress` again through `start-item`. Builder agents never change `execution`.
