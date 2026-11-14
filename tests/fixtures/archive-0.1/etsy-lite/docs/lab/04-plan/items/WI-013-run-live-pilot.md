---
id: WI-013
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, WI-002, WI-010, brief, design, ADR-0001, ADR-0003, quality, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [NFR-003, NFR-006, R-001, R-002, R-003]
kind: modify
execution: todo
risk_flags: [money, external-party]
files: [config.example.toml]
size: S
---

# WI-013: Run the live pilot on the 3 pilot folders and set the PDF cap

## Goal
Real drafts exist for the 3 pilot folders. Their measured tokens, cost, time and PDF characters, plus the owner's counts of description edits and false number flags, settle these points:
- NFR-003, NFR-006, A-010, A-011, A-013;
- the M-04 baseline (RISK-006, RISK-007).

`pdf_char_cap` is set by the A-010 rule, and NFR-006 is timed at the final cap.

## Context
- [quality § Definition of Ready](../quality.md#definition-of-ready): **R3** before the first live call. `ANTHROPIC_API_KEY` is set, `eur_per_usd` is in config, the Console spend limit is at `20 / eur_per_usd` USD, and the style file carries the `=== TEMPLATE ===` markers and `# ` headings. **R4**: the 3 pilot folders are the tag-pilot products whose paths are recorded under **Q-029** in [backlog § Planning decisions](../backlog.md#planning-decisions).
- [design § Verification strategy](../../03-design/design.md#verification-strategy): the live-pilot row says what to record per folder.
- [design § Design assumptions to measure](../../03-design/design.md#design-assumptions-to-measure): A-010 (the cap rule), A-011 (the token budget, ≤ ≈ 31K in and ≤ ≈ 8K out), A-013 (time) and A-014 (false flags), and what to do if each is false.
- [brief § Quality bar](../../02-definition/brief.md#quality-bar): NFR-003 (≤ €20/month at ~10 listings and at 2× volume) and NFR-006 (≤ 2 min for the largest pilot folder **by pages**).
- [brief § Risks](../../02-definition/brief.md#risks): RISK-007. If M-04 > 2, re-baseline through a change request.
- [ADR-0001 § Consequences](../../decisions/ADR-0001-model-and-provider.md#consequences): if NFR-006 misses, lower `effort` first, then consider Sonnet. Both are owner decisions.
- The WI-001 and WI-002 evidence:
  - each folder's total PDF characters with no cap, and its pages;
  - the proposed cap;
  - the confirmed `notes_facts`.
  
  `python3 -m drafter.inputs <folder> --cap N` (WI-001 AC-4) measures the characters sent at any cap.

### Terms (planner decisions)
- **Largest for the cap rule**: the folder with the largest total PDF characters with no cap (WI-001 AC-4).
- **Largest for NFR-006**: the folder with the most PDF pages, as the brief says.
- **Cost per draft**: the **highest** `cost_eur` among the live rows that count.
- **Rows that count**: the three first runs, or after a cap raise, the re-runs at the new cap in place of the runs they repeat.
- **Timing**: every live run is started under `time`.

## Acceptance criteria
### AC-1: each pilot folder gets a real draft with no secret in it
- Given DoR R3 met, and the 3 pilot folders recorded under Q-029 (DoR R4), each first checked with a dry run
- When `time drafter draft <folder>` runs once on each
- Then:
  - each exits 0 with a new `draft-*.txt` in the folder;
  - each adds one `runs.csv` row with outcome `ok`, tokens, `cost_usd` and `cost_eur`;
  - the evidence states whether `request_id` is filled or empty in the live rows. An empty value is recorded, not a failure ([WI-006 § Interface and rules](WI-006-call-model-for-draft-json.md#interface-and-rules-planner-decisions));
  - the key appears in none of the new files.
- Verify: attach the three terminal outputs and the three rows to the evidence. Also attach the output of `grep -n "sk-ant-" <the three new draft files> <data_dir>/runs.csv`, which must print nothing (exit status 1), and of `git grep -n "sk-ant-"`, which must be empty (D12).

### AC-2: cost fits NFR-003, and tokens are compared with A-011
- Given the rows that count
- When the pilot table is filled
- Then:
  - the highest `cost_eur` per draft × 20 ≤ €20 (NFR-003, D11);
  - each row's tokens are compared with A-011 (≈ 31K in / ≈ 8K out);
  - a miss is recorded with the A-011 "if false" response and is not fixed here.
- Verify: the pilot table in the evidence holds the tokens, the cost per draft and the × 10 and × 20 monthly projections

### AC-3: the PDF cap is set by the ADR-0003 rule, at most one re-run per folder
- Given the proposed cap P from WI-001 AC-4 (the largest folder total, rounded up to a multiple of 10,000) and the highest cost per draft from AC-2
- When the [ADR-0003 § Decision](../../decisions/ADR-0003-pdf-text-input.md#decision) cap rule is applied as approved (Q-035: the cap may go **down** as well as up; it is set to P whenever the cost condition holds):
- Then exactly one of these paths is followed. "Both configs" means `config.example.toml` and the owner's config:
  - **Cost too high**: if the highest cost × 20 ≥ €15, `pdf_char_cap` stays at 60,000 and truncation is accepted.
  - **P = 60,000**: nothing changes.
  - **Lower (P < 60,000)**: `pdf_char_cap` becomes P in both configs. No re-run is needed. Every pilot folder total is ≤ P, so the text sent, the tokens and the time measured at 60,000 are the same at P.
  - **Raise (P > 60,000)**: `pdf_char_cap` becomes P in both configs. Every pilot folder that was truncated at 60,000 is re-run once under `time` at P. If the highest re-run cost × 20 ≥ €15, `pdf_char_cap` is restored to 60,000 in both configs.
  
  Truncated yes/no is recorded per folder at the final cap (RISK-006).
- Verify: the evidence holds `grep pdf_char_cap config.example.toml`, the re-run rows if any, and the per-folder truncation line

### AC-4: one draft takes ≤ 2 min at the final cap (NFR-006, A-013)
- Given the largest pilot folder by pages
- When its timing at the final cap is read: the AC-3 re-run if that folder was re-run at a raised cap that stayed, otherwise its AC-1 run (which is also its timing at a lowered cap)
- Then the `time` wall-clock is ≤ 2 min. A miss is recorded and raised to the owner as the ADR-0001 choice (lower `effort`, then Sonnet), and is not decided here.
- Verify: the `time` output in the evidence, with the cap it ran at (D14)

### AC-5: measured values and the owner's counts are recorded
- Given the pilot drafts at the final cap
- When the pilot table is completed
- Then:
  - **Measured** per folder: the characters of PDF text sent, from `python3 -m drafter.inputs <folder> --cap <final cap>`, and truncated yes/no.
  - **Owner counts** per draft, from reviewing it as a real listing: the description edit spots (M-04) and the BLOCKING number flags that were false (A-014).
  - If the median of description edits > 2, a change request is proposed per RISK-007. It is not made here.
- Verify: the measured values and the owner's counts are in the pilot table in the evidence

## Files / components
- `config.example.toml`: `pdf_char_cap` as set by AC-3, and `pricing_checked` updated if the pricing page was re-checked.

## Behavior
- Current: `pdf_char_cap` is the provisional 60,000, and the drafter has only run with the fake client.
- Expected: the cap follows the A-010 rule, and live cost, tokens and times are measured.
- Unchanged: every other config default, and the whole test suite (`python3 -m pytest -q`) still passes.

## Run behavior
- Trigger: the owner types `drafter draft <folder>` on the owner's machine, or the executor does with the owner present.
- Idempotency:
  - each run adds one new draft and one log row;
  - re-runs are logged and paid again, which is intended;
  - at most 6 live runs (3, plus 1 re-run per truncated folder).
- Failure: a provider error exits 2 with a log row. Stop and report, with no retry loop. Spend is capped by the €15 guard and the Console limit.
- Rate limits: one request per run, far below the tier limits.
- Dry run: `drafter draft <folder> --dry-run` runs on each pilot folder first, to confirm the config, the style-file markers and the inputs before paying (D6). Number flags on the fixture text are expected.

## Out of scope
- Changing the model, `effort`, the prompt or the rules in response to the results. These are owner decisions or change requests.
- The monthly reconciliation with the Console bill (the first month, M-05).
- Publishing any pilot draft to Etsy.

## Verification
1. `drafter draft <folder> --dry-run` on each of the 3 pilot folders: exit 0.
2. `time drafter draft <folder>` on each of the 3 pilot folders (live), plus the AC-3 re-runs if any.
3. The `grep -n "sk-ant-"` check on the new drafts and `runs.csv` prints nothing, and `git grep -n "sk-ant-"` is empty.
4. The pilot table in the evidence is complete: tokens, cost, time, PDF characters sent, truncated, edits, false flags. The cap is applied.
5. `python3 -m pytest -q`: the whole suite passes.

## Rollback
- **Live spend** cannot be undone. It is bounded to at most 6 drafts (≈ $0.28 each typical and $0.44 ceiling, ADR-0001) and capped by the €15 guard and the Console spend limit.
- **Pilot drafts** are new files in the pilot folders, and the owner keeps or deletes them.
- **`runs.csv` rows** stay, because the file is append-only and the rows are needed for reconciliation.
- **The cap change** (up or down) is undone by restoring `pdf_char_cap = 60000` in both configs.
- **Mid-pilot problems**: press Ctrl-C (no draft is written) or revoke the key in the Console.

Time to undo: minutes.
