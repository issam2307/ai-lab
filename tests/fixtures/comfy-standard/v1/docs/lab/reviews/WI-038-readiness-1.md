---
id: WI-038-readiness-1
type: review
subject: WI-038
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0004@1.0, ADR-0005@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-038#0e85b8e4]
date: 2026-10-17
---

# readiness review — WI-038

## Verdict
FAIL — `record` cannot reliably link a run to its console-log segment, its duration or (for W2) its posted graph; nothing linked decides these, and each changes which outputs get records.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | Determinism rule 2 cuts the log from one "got prompt" line to the next, but ComfyUI writes "got prompt" when `/prompt` receives a post (`server.py`; re-check at the pinned tag); `queue` posts all N at once, so W1 segments do not match runs and an OOM line lands on the wrong candidate or none. Also unstated which `<date>.log` is read (named for ComfyUI's start day; overnight runs cross midnight). | `/ai-lab:change-request` (determinism rule 2, e.g. segments end at "Prompt executed in", matched by execution order from `/history`), then `/ai-lab:plan` |
| 2 | major | S5 | `duration_s` "from ComfyUI's history entry": not said that `record` queries `/history/<prompt_id>` live, which timestamps, or what happens when history is gone (in-memory, lost on restart); one `duration_s` while W2 has three runs. | `/ai-lab:plan` |
| 3 | major | S5 | `queue.json` (WI-037) holds only W1 posts; nothing records the graphs and `prompt_id`s `finalize` posts for W2a, W2b and the repeat, so "embedded prompt = the queued one" cannot be checked for W2. | `/ai-lab:plan` (WI-037 + WI-038, e.g. `finalize.json`) |
| 4 | major | S5 | W2 "hashes" undefined; WI-041 and WI-042 compare decoded pixels the same way — one rule needed (mode, size, `tobytes()` after RGB?). | `/ai-lab:plan` |
| 5 | major | S5 | WI-037 not linked in Context but needed for `queue.json` fields and save prefixes (`…_w2b-repeat`); ComfyUI's `_00001_` counter: name cleaning to `final/D-0001-c07_w2a.png` and which file wins after a re-run (`_00002_`) undecided. | `/ai-lab:plan` |
| 6 | major | S1 | Four concerns at the 5-AC limit (W1 record, W2 update, schema check, interactive `curate`): heavy for 2 h. | `/ai-lab:plan`: move `curate` (AC-5) to its own item |
| 7 | minor | AC-2 | Refusal cases omit "unregistered file in the models folder" (operability: `record` repeats `doctor`'s check); no pointer to WI-033's check or hash cache. | `/ai-lab:plan` |
| 8 | minor | S5 | Undecided: `curate` re-run on a marked design; where the PNG goes when a resemblance "yes" turns a keep into a reject; `record D-nnnn` with unfinished queue items (skip or refuse). | `/ai-lab:plan` |

Invented decisions: log-segment matching and log file choice; `duration_s` source and absence; storage of W2 posted graphs; pixel-hash definition; output names and counter suffix; curate re-run and resemblance-reject behaviour; partial-queue handling.

## Owner decision
—
