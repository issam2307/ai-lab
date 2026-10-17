---
id: WI-037
type: work-item
status: draft
version: 0.2
depends_on: [WI-033, WI-034, design, ADR-0005]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-03
traces: [R-003, R-009, R-014, R-010]
kind: new
execution: todo
risk_flags: []
files: [pipeline/tools/wclab/queue.py, pipeline/tools/tests/test_queue.py, pipeline/RUNBOOK.md]
size: M
---

# WI-037: Build wclab queue and finalize

## Goal
`wclab queue` turns a prompt CSV (or a held-out slice) into one W1 queue item per candidate, posted one at a time, each waited for and logged with its console-log position and history entry. `wclab finalize` runs W2a, then W2b twice after `/free`, sequentially, for a kept candidate and records it in `finalize.json`.

## Context
- [design § components](../../03-design/design.md#components) and [§ identifiers](../../03-design/design.md#identifiers) — `queue` / `finalize` own the ID counter; `D-nnnn` per prompt, `D-nnnn-cnn` per candidate.
- [design § W1](../../03-design/design.md#w1-gen-candidate) and [§ W2](../../03-design/design.md#w2-final-a3) — 8 candidates default, `batch_size 1`, overnight = long CSV; W2a = W1's values; W2b loads the W2a PNG from `comfy-in/`.
- [design § determinism rules](../../03-design/design.md#determinism-rules) — rule 2 (log segment from "got prompt"), rule 3 (`POST /free {"unload_models": true, "free_memory": true}` before each W2b).
- [design § W3 character-set](../../03-design/design.md#w3-character-set) — Stage 2 purposes refused until `publishers/stage2-open.txt` is complete.
- [design § evaluation](../../03-design/design.md#evaluation) — held-out rows 10n−9…10n, never used in tuning.
- [design § run record](../../03-design/design.md#run-record) — `finalize` reads `keep` and `workflow.w1.graph` from the kept record (written by WI-038, curated by WI-062).
- [WI-033](WI-033-wclab-doctor-env-lock.md) — `check_drift()`, `check_registered()`. [WI-034](WI-034-training-manifest.md) — manifest `trigger`, `lora_file`.
- [backlog § planner conventions](../backlog.md#planner-conventions) — sequential posting (Q-060), log file choice, `finalize.json`, trigger word; A-017, A-018.
- Planner decisions:
  - **Usage:** `queue <csv> [--candidates N] [--workflow w1|w3] [--purpose shop|character-bootstrap|publisher-set] [--lora <name>] [--timeout S]` and `queue --heldout TA-nn` (rows 10n−9…10n of `pipeline/eval/heldout_prompts.csv`, their seeds, 1 candidate each, LoRA `style-vN`, N = nn). `--workflow wN` → `pipeline/workflows/wN.api.json`. CSV `prompt,negative[,seed]`; with `seed`, candidate k gets seed + k − 1; else `random.SystemRandom().randrange(2**32)`. Rows equal to a held-out prompt (case and whitespace ignored) are refused outside `--heldout`.
  - **Trigger:** positive = `<trigger>, <prompt>`; trigger from the manifest in `<DATA>/models/loras/` whose `lora_file` is the LoRA in use (`--lora`, else `local.toml` `style_lora`).
  - **Titles patched** (`_meta.title`): `positive`, `negative`, `sampler` (seed), `save` (prefix), `style-lora` / `char-lora` (lora name), `hires-sampler` (seed), `load`. A graph missing a needed title, or whose `latent` has `batch_size` ≠ 1, is refused. Top-level `"wf_version"` is stripped before posting.
  - **IDs:** `<DATA>/designs/next-id.txt` (missing → 1), written via temp + rename before a row's first post.
  - **Sequential post (Q-060):** before each post, `log_file` = the latest-named `<DATA>/logs/comfyui/YYYY-MM-DD.log` (the running instance's launch day, kept even across midnight) and `log_offset` = its size; post; poll `/history/<prompt_id>` every 2 s; save the entry; only then post the next. Error status, `--timeout` (default 1800 s) or no server → stop with `Recovery:`; finished items stay recorded.
  - **`queue.json`** (`designs/D-nnnn/`, rewritten via temp + rename after each item): `design, purpose, character, heldout, workflow {file, sha256, wf_version}, items[{candidate, seed, posted_graph, prompt_id, log_file, log_offset, history}]`.
  - **`finalize D-nnnn-cnn`:** reads `designs/D-nnnn/keep/D-nnnn-cnn.run.json`; refuses `keep` ≠ keep or a record with a `w3` workflow (W2 for W3 waits for the Q-054 change request). W2a: for every W1 title except `save`, copy that node's literal inputs from the recorded W1 graph; `hires-sampler` seed = W1 seed. Order: W2a post+wait → copy its output (name from history) to `comfy-in/D-nnnn-cnn_w2a.png` → `/free` → W2b post+wait → `/free` → W2b repeat post+wait. Prefixes `…_w2a`, `…_w2b`, `…_w2b-repeat`. `keep/D-nnnn-cnn.finalize.json`: per run the `queue.json` item fields, the `/free` times, and `a3_wall_s` (W2a post → repeat done). A re-run overwrites an incomplete one.

## Acceptance criteria
### AC-1: One item per candidate, posted one at a time
- Given a fixture W1 graph, a 2-row CSV, a fake server and a fake log file
- When `queue --candidates 8` runs
- Then 16 posts arrive with prefixes `D-0001-c01…c08`, `D-0002-c01…c08`, distinct seeds, `batch_size` 1, `<trigger>, ` prepended, no `wf_version`; post k+1 only after history k; each item has `log_file`, `log_offset`, `history`; bad `batch_size` and a missing title are refused
- Verify: `pipeline\tools\wclab.bat test test_queue`

### AC-2: Register preflight (R-009)
- Given an unregistered model file, a graph naming a file with no register row, or lock drift
- When `queue` or `finalize` runs
- Then nothing is posted and a `Recovery:` line is printed
- Verify: `pipeline\tools\wclab.bat test test_queue`

### AC-3: Stage 2 gate and held-out discipline
- Given `stage2-open.txt` missing or lacking a line (`KC-03 pass: <date>`, `KC-01 pass: <date>`, one `KC-01 confirmation: <file>` per publisher, file present under `publishers/`); a CSV row equal to a held-out prompt; and `queue --heldout TA-02`
- When `queue` runs
- Then Stage 2 purposes and the held-out row are refused (`--purpose shop` unaffected); `--heldout TA-02` posts rows 11–20 with their seeds, 1 candidate each, `style-v2`, `heldout: TA-02`
- Verify: `pipeline\tools\wclab.bat test test_queue`

### AC-4: Finalize order and values
- Given a fixture kept record (and one with `keep` ≠ keep, one with `w3`)
- When `finalize D-0001-c03` runs against the fake server
- Then the calls run in the order above; W2a's W1-titled nodes equal the recorded W1 graph (prompt with trigger, negative, seed, sampler, scheduler, steps, cfg, width, height, LoRA name and strength, tile values); `finalize.json` holds all three runs and `a3_wall_s`; the other two records are refused
- Verify: `pipeline\tools\wclab.bat test test_queue`

### AC-5: Failure paths and confirmed assumptions
- Given a history error status, a timeout and an unreachable server
- When `queue` and `finalize` run
- Then each stops with `Recovery:`, completed items stay in `queue.json`; and the evidence quotes the pinned tag's lines behind A-017 and A-018
- Verify: `pipeline\tools\wclab.bat test test_queue`; quoted source lines in the evidence

## Files / components
- `pipeline/tools/wclab/queue.py` — `queue`, `finalize`, shared `post_and_wait()` (reused by `regen`)
- `pipeline/tools/tests/test_queue.py` — AC-1…AC-5 with a stdlib `http.server` fake
- `pipeline/RUNBOOK.md` — "Queue" (no UI use while a queue runs), "Finalize"

## Behavior
<!-- optional -->

## Run specification
Entry points `wclab queue`, `wclab finalize`. Embedded Python, stdlib only, no GPU. Pass = all tests pass. Real runs in WI-039 / WI-040.

## Out of scope
- Run records (WI-038); curation (WI-062); the graphs (WI-039, WI-040); `--character` (WI-050).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9). 2. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
