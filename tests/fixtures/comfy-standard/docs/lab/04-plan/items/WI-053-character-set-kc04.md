---
id: WI-053
type: work-item
status: draft
version: 0.1
depends_on: [WI-040, WI-044, WI-049, WI-052, design, ADR-0007]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-06
traces: [R-012, NFR-008, NFR-006]
kind: new
execution: todo
risk_flags: [external-party]
files: [pipeline/workflows/w3.api.json, pipeline/workflows/w3.ui.json, pipeline/config/local.toml, pipeline/prompts/]
size: M
---

# WI-053: Generate the CH-01 set with W3 and score KC-04 iteration 1

## Goal
W3 generates publisher-set images of CH-01 with the style and character LoRAs. 12 of them have been scored by the owner against the consistency checklist written beforehand, which gives the KC-04 iteration 1 result.

## Context
- [quality § DoR](../quality.md#definition-of-ready) — R2: Stage 2 open (`stage2-open.txt`).
- [design § W3 character-set](../../03-design/design.md#w3-character-set) — step 3: W1 + a second `LoraLoader(char-CH-nn-vN, strength)` after the style LoRA + the same description block, `purpose: publisher-set`; 12 images judged against the checklist.
- [design § evaluation](../../03-design/design.md#evaluation) — M-05: the owner writes `publishers/consistency-checklist.md` before iteration 1; ≥ 10/12 within 2 iterations; if KC-04 fires, the character LoRA is not used.
- [design § determinism rules](../../03-design/design.md#determinism-rules) — same rules as W1; no `VAEDecode`.
- [design § evaluation](../../03-design/design.md#evaluation) — M-08: one regen reference per LoRA combination in use (here style + `char-CH-01-v1`).
- [WI-037](WI-037-wclab-queue-finalize.md) — `--workflow w3`; node titles incl. `char-lora` patched from `local.toml` `char_lora`.
- [backlog § risks accepted in this phase](../backlog.md#risks-accepted-in-this-phase) — RISK-013: KC-04 (2026-11-28) is not met on its date in this plan.
- Planner decisions:
  - Set prompts are 12 rows in `pipeline/prompts/CH-01-set.csv`, queued with `--character CH-01` so that the description block is appended ([WI-050](WI-050-character-bootstrap.md)). The owner keeps one candidate per prompt.
  - Scores go to `<DATA>/publishers/kc04.csv` (`iteration,candidate_id,pass(yes/no),note`).

## Acceptance criteria
### AC-1: Checklist first
- Given `consistency-checklist.md` written by the owner
- When the first W3 item is queued
- Then the checklist's file time is earlier than the first W3 `queue.json`
- Verify: `dir /T:W` of both files in the evidence

### AC-2: W3 graph
- Given `w3.api.json`
- When it is inspected
- Then it is W1's chain plus a `LoraLoader` titled `char-lora` after `style-lora`, `batch_size` 1, `"wf_version": 1`, and no `VAEDecode`/`VAEEncode`; `local.toml` has `char_lora = "char-CH-01-v1"`
- Verify: the `findstr` grep from WI-039 on `w3.api.json`; `type pipeline\config\local.toml` (D11)

### AC-3: Set generated and recorded
- Given `CH-01-set.csv`
- When `wclab queue … --workflow w3 --purpose publisher-set --character CH-01` runs and is recorded and curated
- Then every candidate has a schema-valid record with both LoRA hashes, `purpose: publisher-set`, `character: CH-01`, `duration_s` ≤ 60 and no OOM line; 12 are kept
- Verify: `wclab record --check` per design; durations in the evidence (D5, D10, D12, D19)

### AC-4: Reference for the new LoRA combination
- Given one kept W3 candidate
- When it is set as the style + `char-CH-01-v1` reference and `wclab regen` runs
- Then the diff is 0 and `regen.csv` has the `reference` row
- Verify: the `regen.csv` row (NFR-006)

### AC-5: KC-04 iteration 1 scored
- Given the 12 kept images
- When the owner scores each against the checklist
- Then `kc04.csv` has 12 rows for iteration 1: ≥ 10 passes means KC-04 passes; fewer triggers WI-058
- Verify: `kc04.csv` + links to the 12 images (D6, D7, M-05)

## Files / components
- `pipeline/workflows/w3.api.json`, `pipeline/workflows/w3.ui.json` — new graph
- `pipeline/config/local.toml` — `char_lora`
- `pipeline/prompts/` — `CH-01-set.csv`

## Behavior
<!-- optional -->

## Run specification
Entry point `wclab queue pipeline\prompts\CH-01-set.csv --workflow w3 --purpose publisher-set --character CH-01`. Pinned: SDXL, style LoRA, `char-CH-01-v1` SHA-256, env lock. Seeds recorded. Metric: M-05 ≥ 10/12.

## Out of scope
- A3/publisher masters and the delivery (WI-054). Iteration 2 (WI-058).

## Verification
1. Check DoR R2 and R6.
2. AC-1 → AC-5 in order.
3. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
Set `char_lora = ""` and `git revert` the W3 commit (minutes). Nothing is delivered in this item; the set images stay as records.
