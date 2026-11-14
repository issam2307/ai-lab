---
id: WI-010
type: work-item
status: approved
version: 1.0
depends_on: [WI-002, WI-003, WI-004, WI-005, WI-006, WI-007, WI-009, WI-014, brief, design, quality, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-001, R-006, R-007, R-008, R-009, R-011, NFR-005, NFR-004]
kind: new
execution: todo
risk_flags: [money, external-party]
files: [drafter/pipeline.py, drafter/cli.py, tests/test_pipeline.py, tests/test_cli_config.py]
size: M
---

# WI-010: Run the full draft pipeline

## Goal
`drafter draft <folder> [--dry-run]` runs the seven steps end to end. It writes a new draft file (through WI-014) only when every step has succeeded, and appends one log row. It then prints the three blocks with their flags and the month total. The file writing and rendering moved to WI-014 in the revise pass.

## Context
- [design § Draft run](../../03-design/design.md#draft-run): the seven steps in order. If a step before 7 fails, nothing is written, except a log row for a provider error. A failed draft write in step 7 adds a `write-error` row (Q-034, Supersedes line in [backlog § Planning decisions](../backlog.md#planning-decisions)).
- [design § Draft writer and run log](../../03-design/design.md#draft-writer-and-run-log): the `runs.csv` columns, and the terminal output: the three blocks, each BLOCKING flag directly above its field, then "AI cost this month: €x.xx of €15".
- [WI-014 § Draft file format](WI-014-write-draft-file.md#draft-file-format): the file name, the header and FLAGS line format, and `render`. This item calls them and changes none of them.
- [WI-005](WI-005-log-cost-and-guard-spend.md#number-and-file-rules-planner-decisions-money): opening the log with the `data_dir` check, the guard, the Decimal cost, the append and the `€` display format, including the month-total line.
- [WI-006](WI-006-call-model-for-draft-json.md#interface-and-rules-planner-decisions): `RealClient`/`make_sdk_client` for real runs, `FakeClient` for `--dry-run`, and the `ProviderError` messages and usage.
- [WI-008 § Check signature](WI-008-check-etsy-format-rules.md#check-signature): `check(draft, facts, Rules(brands=tuple(config.brands)))`.
- [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types): `Draft`, `Flag` (field `input` for input notices), `StoppedError` and `ProviderError`.
- [design § Idempotency and retries](../../03-design/design.md#idempotency-and-retries): the only side effects, the fact that a re-run gives a new file, and that the provider-error row may record a billed attempt.
- [design § Dry-run mode](../../03-design/design.md#dry-run-mode): the full pipeline with the fake client, row outcome `dry-run`, cost 0, and the `-dryrun` file suffix.
- [quality § Definition of Done](../quality.md#definition-of-done): D5, D6, D7, D9, D12 and D13 apply to this item.

### Wiring (planner decisions)
- **Step order**:
  1. config and key (WI-004), then open the run log (`data_dir` check, WI-005);
  2. inputs and facts (WI-001, WI-002);
  3. style (WI-003);
  4. the guard (skipped on `--dry-run`);
  5. the model call (`RealClient`, or `FakeClient` with the loaded style on `--dry-run`);
  6. `assemble` and then `check`;
  7. write the draft (WI-014), append the row, print `render(...)`, then the month-total line computed after the append.
- **Flags** are collected in this order: the `input` notices, then the Assembler flags, then the Checker flags.
- **Row values**:
  - `timestamp_utc`: the run's UTC time.
  - `folder`: the absolute folder path.
  - `draft_file`: the file name only.
  - `model`: from config.
  - `input_tokens`, `output_tokens`, `cost_usd`, `cost_eur`: from `ModelResult`, or 0 on a dry run.
  - `outcome`: `ok` or `dry-run` (see below for `provider-error` and `write-error`).
  - `blocking_flags`: the count of BLOCKING flags.
  - `request_id`: from `ModelResult`, or "".
- **Provider-error row**:
  - `draft_file` is empty and `blocking_flags` is 0;
  - the tokens come from the `ProviderError`, or 0;
  - the cost is computed from those tokens;
  - `outcome` is `provider-error` and `request_id` comes from the error, or "".
- **Write-error row** (Q-034, owner answer, with a Supersedes line in [backlog § Planning decisions](../backlog.md#planning-decisions)): when the model call succeeded but WI-014's write raises `StoppedError` "cannot write draft in <folder>: <reason>" in step 7, the pipeline still appends one row and then exits 1 with that message. The row has:
  - `draft_file` empty;
  - the tokens and cost from `ModelResult` (0 on a dry run);
  - `outcome` `write-error`;
  - `blocking_flags` the count of BLOCKING flags;
  - `request_id` from `ModelResult`.
  
  The €15 guard therefore counts every billed call (WI-005 sums every row). Whatever the error, no draft and no `.part` file is left (WI-014 AC-2). Before the month-total line, `render(...)` of the draft is printed to stdout so the paid text is not lost.
- **Log-append failure** (Q-036, owner answer, [backlog § Planning decisions](../backlog.md#planning-decisions)): appending a row of any outcome can raise `OSError` or a `StoppedError` from WI-005, for example while `runs.csv` is open in Excel or locked by OneDrive sync. When it does, the run exits 1. A draft already written stays. No month total is printed. stderr gets these lines:
  ```
  runs.csv could not be written (<reason>). This run cost €<x.xx> and is NOT in the log. Add this line by hand:
  <the row, exactly as the csv module writes it, no header>
  ```
  `<x.xx>` uses WI-005's display format, and the row is the one that would have been appended. There is no retry. The guard is correct again once the owner pastes the line.
- **Month-total line**: it is printed to stdout after every run that appended a row: `ok` and `dry-run` (exit 0), `provider-error` (exit 2) and `write-error` (exit 1). It comes after the error message, which goes to stderr. Stop paths that add no row print no month total.
- **Dry-run fixture path**: `--dry-run` builds `FakeClient(Path(drafter.__file__).resolve().parent.parent / "tests/fixtures/model/draft.json")`. This path does not depend on the current directory, so it works from a product folder under `/mnt/c/` with the editable install of the design ([design § Operability](../../03-design/design.md#operability)). If the file is missing, the run raises `StoppedError` "dry-run fixture not found: <path>" (exit 1) before any write.

## Acceptance criteria
### AC-1: a dry run produces a draft end to end
- Given `tests/fixtures/folders/sample/` copied to `tmp_path` with a PDF made by `make_pdf`, a test config whose `style_file` is the WI-003 fixture and whose `data_dir` is an existing temp dir, and no API key
- When `drafter draft <folder> --dry-run` runs, with the current directory set to `tmp_path` (outside the repo)
- Then:
  - it exits 0;
  - exactly one `draft-YYYYMMDD-HHMMSS-dryrun.txt` exists, and it parses with `parse_draft`;
  - its section headings are the fixture template's;
  - `runs.csv` gains one row with outcome `dry-run`, cost `0.000000` and the file name in `draft_file`;
  - the terminal shows `render(...)` followed by `AI cost this month: €0.00 of €15`.
- Verify: `python3 -m pytest tests/test_pipeline.py -q -k dryrun` passes. Also run the command by hand; attach its output and the `runs.csv` row to the evidence (D6).

### AC-2: drafts are never overwritten and a re-run adds a new file
- Given a folder that already holds a draft, and a clock fixed so that two dry runs get the same timestamp
- When the two dry runs run
- Then:
  - the existing draft is byte-identical;
  - the new drafts are `…-dryrun.txt` and `…-dryrun-2.txt`;
  - each run adds exactly one log row;
  - no `.part` file remains.
- Verify: `python3 -m pytest tests/test_pipeline.py -q -k rerun` passes (D5)

### AC-3: stop paths exit 1 and leave nothing behind
- Given each of these:
  - notes.txt missing;
  - a malformed style file;
  - `data_dir` missing;
  - a month total at the guard (a non-dry run with a dummy key, and a fake client that fails the test if it is called).
- When `drafter draft` runs on each
- Then each exits 1 with its WI-001 / WI-003 / WI-005 message. No API call is made, and no draft, `.part` file or log row is written. `data_dir` is not created.
- A folder with no PDF completes instead. It shows `NOTICE input: No PDF text — drafted from notes.txt only` in the terminal FLAGS block and in the file.
- Verify: `python3 -m pytest tests/test_pipeline.py -q -k stop` passes (R-007, R-011, D7)

### AC-4: provider errors exit 2, and a failed write exits 1, each with a log row and no draft
- Given failing fake clients for:
  - a connection error;
  - a 500;
  - the spend limit;
  - a refusal, `max_tokens` and bad JSON, each carrying usage 1,000 / 500 and a request ID.
  
  The folder already holds an older draft.
- When `drafter draft` runs with each
- Then:
  - each exits 2 with the WI-006 message on stderr;
  - no new draft and no `.part` file is written, and the older draft is byte-identical;
  - one row is added with outcome `provider-error`, an empty `draft_file` and `blocking_flags` 0;
  - the SDK-error rows have tokens 0 and cost `0.000000`;
  - the three reply-error rows have 1,000 / 500, the matching cost and the request ID;
  - stdout ends with the month-total line.
- And given a fake client returning a good reply with usage 1,000 / 500 (a non-dry run with a dummy key), and WI-014's write patched to raise `StoppedError` "cannot write draft in <folder>: disk full":
  - the run exits 1 with that message on stderr;
  - no new draft and no `.part` file exist, and the older draft is byte-identical;
  - one row is added with outcome `write-error`, an empty `draft_file`, 1,000 / 500 tokens and the matching cost;
  - stdout holds `render(...)` of the draft, then ends with the month-total line, which includes that cost.
- And given a good fake reply with usage 1,000 / 500 (non-dry run, dummy key) and WI-005's append patched to raise `PermissionError`, then the same with a failing fake (500):
  - each run exits 1;
  - stderr holds "runs.csv could not be written (" and "is NOT in the log. Add this line by hand:", followed by a line that `csv.reader` parses into the 11 columns, with outcome `ok` (respectively `provider-error`) and the matching cost;
  - `runs.csv` is unchanged, and no month-total line is printed;
  - in the first run the new draft file exists and parses with `parse_draft`.
- Verify: `python3 -m pytest tests/test_pipeline.py -q -k "provider or writeerror or appendfail"` passes (NFR-005, D7, D13)

### AC-5: flags print in place, and the key never shows on any path
- Given:
  - a fake reply that yields a BLOCKING flag on `tags` and a NOTICE on `description`;
  - a PDF over a small `pdf_char_cap`, which yields `NOTICE input: PDF text truncated at page n of N`;
  - `ANTHROPIC_API_KEY` set to a dummy `sk-ant-` value that the test builds at run time.
- When a run completes, and then a run with a failing fake (500) runs
- Then:
  - the BLOCKING line is directly above `===== TAGS =====`;
  - FLAGS lists the BLOCKING flag, the description NOTICE and the input NOTICE;
  - the row's `blocking_flags` is 1;
  - the dummy key appears in no stdout, stderr, draft file or `runs.csv` row of **either** run.
- Verify: `python3 -m pytest tests/test_pipeline.py -q -k output` passes. `git grep -n "sk-ant-"` stays empty because the test builds the dummy value at run time (D12).

## Files / components
- `drafter/pipeline.py`: the seven steps in order, client choice, flag collection, row values and printing.
- `drafter/cli.py`: `draft` calls the pipeline. This replaces the "pipeline not wired yet" stop from WI-004.
- `tests/test_pipeline.py`: the tests of AC-1 to AC-5. They copy the WI-002 sample folder to `tmp_path` and use `make_pdf` from `tests/conftest.py` unchanged.
- `tests/test_cli_config.py`: removes only the WI-004 test of the "pipeline not wired yet" stop. No other test changes.

## Behavior
- Current: `drafter draft` stops after the config and key checks with "pipeline not wired yet" (exit 1, WI-004).
- Expected: it runs the pipeline as above.
- Unchanged: the config validation, key check, usage-error handling and exit-code mapping of WI-004 (its tests still pass, except the "not wired yet" test, which this item removes), and every module of WI-001 to WI-009 and WI-014.

## Run behavior
- Trigger: the owner types `drafter draft <folder>`. Nothing is scheduled.
- Idempotency:
  - each run writes a new timestamped draft file, and older drafts stay untouched;
  - one log row is added per completed, provider-failed or write-failed run;
  - there is no application retry, only the SDK retries (at most 3 attempts).
- Failure:
  - a stop exits 1 and writes nothing;
  - a provider error exits 2 and writes only the log row;
  - a failed draft write exits 1 and writes only the `write-error` row;
  - a failed `runs.csv` append exits 1 and prints the row for the owner to paste (Q-036);
  - Ctrl-C leaves no draft, because the rename happens last.
- Rate limits: one request per run.
- Dry run: `drafter draft <folder> --dry-run` uses the fake client, with no key and no cost. It writes a `-dryrun` file and a `dry-run` row.

## Out of scope
- Live runs on real folders: WI-013 (DoR R3).
- `copy` and `show`: WI-011 and WI-012.
- Any second model call to repair a draft (design § Overview).
- Changing the draft-file format: WI-014 owns it.

## Verification
1. `python3 -m pytest -q`: the whole suite passes.
2. Run `drafter draft tests/fixtures/folders/sample --dry-run` by hand, with a config pointing at the fixture style file and an existing `data_dir`. Attach the output and the `runs.csv` row (D6).
3. The two D9 searches of [quality § Definition of Done](../quality.md#definition-of-done) (HTTP-library imports and `etsy.com`, over `drafter/`): no match. Add an import review note.
4. `git grep -n "sk-ant-"`: empty (D12).

## Rollback
This item wires the paid path but makes no live call itself. To undo it, revert its commit (no release tag exists yet). Drafts already written are separate files that the owner may keep or delete. `runs.csv` rows stay, because the file is append-only and the rows are needed for reconciliation. If a live run misbehaves later, revoke the key or rely on the Console spend limit ([design § Kill switch and alerting](../../03-design/design.md#kill-switch-and-alerting)). Time to undo: minutes.
