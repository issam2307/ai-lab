---
id: WI-037-readiness-1
type: review
subject: WI-037
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0005@1.0, brief@1.0, design@1.0, quality@0.1, WI-037#420a7d2b]
date: 2026-10-17
---

# readiness review — WI-037

## Verdict
FAIL — `finalize` consumes run records whose schema, location and LoRA fields are delivered later (WI-038) and not linked; the executor would invent how W2a rebuilds W1's values.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 / AC-4 | `finalize D-0001-c03` reads a run record, but the item does not link design § run-record, say where the record lives (`candidates/` or `keep/`), or depend on WI-038 or the schema; LoRA strength is not a design record field. Rebuilding W2a from field patches or from the stored W1 graph is an unrecorded behaviour choice. | `/ai-lab:plan` |
| 2 | major | AC-4 | W2a's carried values (prompt, seed, sampler, steps, cfg, LoRAs) omit scheduler, negative, width/height and LoRA strength; the test can pass while W2a differs from the kept candidate. | `/ai-lab:plan` |
| 3 | minor | S5 | Cross-item contracts left open: workflow file names behind `--workflow w1` (WI-039); `stage2-open.txt` format; `next-id.txt` initial value and increment timing; seed generation and range; `/history` timeout and error path; refusing a graph without a titled node. | `/ai-lab:plan` |
| 4 | minor | S5 | `queue.py` shadows stdlib `queue` under script-style invocation (WI-032 #2). | `/ai-lab:plan` |

Invented decisions: run-record path and fields read by `finalize`; source of W2a's values and LoRA strength; workflow file names; `stage2-open.txt` format; ID counter semantics; seed generation.

## Owner decision
—
