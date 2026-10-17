# Status rules

| Transition | Who | When |
|---|---|---|
| (new) → `draft` | any skill or producing agent | on creation |
| `draft` → `in-review` | the phase skill, with `lab_check.py open-gate` | it refuses artifacts with placeholders or `[NEEDS CLARIFICATION]` |
| `in-review` → `approved` | the phase skill, with `lab_check.py gate`, **only** on the owner's explicit approval answer | the same command appends the gate-log row with `id@version` and the owner's words; version becomes `1.0` (first approval) |
| work item `draft`/`in-review` → `approved` | `plan` (inside GATE-4) or `check-readiness`, with `lab_check.py gate` or `approve-items`, on the owner's explicit answer | refused unless the item's latest readiness record is PASS or CONCERNS with a current `basis`; an item with `risk_flags` is approved alone, in its own gate-log row |
| `in-review` → `draft` | the phase skill | owner rejects or asks for changes |
| `approved` → `draft` (reopened) | `change-request` only, with `lab_check.py reopen --cr CR-nnn` | MAJOR version bump; gate-log row `reopened` with the owner's words; re-approved at the CR gate |
| any → `superseded` | `change-request` (approved artifacts, with `lab_check.py set … --cr CR-nnn`); the planner in revise mode for a **draft** item it replaces | replacement exists; file is kept, never deleted |

Hard rules:
- Agents write `draft` only. A reviewer agent writes nothing.
- No skill infers approval from silence, from "looks good" about something else, or from an earlier approval. The approval question names the exact artifacts and versions.
- Work-item `execution`: `todo` → `in-progress` (`lab_check.py start-item`, which runs the JIT check and records `base_commit`) → `delivered` (`review-acceptance`, when it starts) → `accepted` or `rejected` (`lab_check.py accept-item`, on the owner's answer; `accepted` also needs an evidence record and an ACCEPT acceptance record). `rejected` → `in-progress` again through `start-item` for the rework. `lab_check.py set` refuses `execution=in-progress|accepted|rejected`. Executor agents never change `execution`.
- An item may enter `in-progress` only if `status: approved` and every `depends_on` item is `accepted` and `lab_check.py jit <WI>` prints `READY` (readiness still current: no linked artifact changed MAJOR version since the review).
