# Status rules

| Transition | Who | When |
|---|---|---|
| (new) → `draft` | any skill or producing agent | on creation |
| `draft` → `in-review` | the phase skill | at gate time, after `lab_check.py check` passes for the artifact (no placeholders, no `[NEEDS CLARIFICATION]`) |
| `in-review` → `approved` | the phase skill, **only** on the owner's explicit approval answer at the gate | same step appends the gate-log row with `id@version` and the owner's words; version becomes `1.0` (first approval) |
| `in-review` → `draft` | the phase skill | owner rejects or asks for changes |
| `approved` → `in-review` | `change-request` only | MAJOR version bump; the reason is the CR ID |
| any → `superseded` | `change-request` only | replacement exists; file is kept, never deleted |

Hard rules:
- Agents write `draft` only. A reviewer agent writes nothing.
- No skill infers approval from silence, from "looks good" about something else, or from an earlier approval. The approval question names the exact artifacts and versions.
- Work-item `execution`: `todo` → `in-progress` (deliver skill, after JIT readiness PASS) → `delivered` (executor) → `accepted` (review-acceptance, on owner acceptance) or `rejected` (→ back to `in-progress` after fix). Only the owner's answer moves an item to `accepted`.
- An item may enter `in-progress` only if `status: approved` and every `depends_on` item is `accepted`.
