---
id: WI-004
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, brief, design, ADR-0001, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-001, R-011, NFR-003, NFR-004]
kind: new
execution: todo
risk_flags: [money]
files: [pyproject.toml, .gitignore, config.example.toml, drafter/config.py, drafter/cli.py, tests/test_cli_config.py]
size: M
---

# WI-004: Load the config and start the `drafter draft` command

## Goal
`drafter draft <folder> [--dry-run]` exists as a console command. It loads the config and validates it strictly enough that a bad value cannot silently disable the cost guard. It checks the API key and maps the two stop errors to exit codes 1 and 2. Secrets stay out of the repository.

## Context
- [design § CLI](../../03-design/design.md#cli): the command syntax, the config path `~/.config/papernest-drafter/config.toml`, the list of keys and their defaults, and the exact key-missing message "ANTHROPIC_API_KEY not set".
- [design § Components](../../03-design/design.md#components): exit codes are 0 ok · 1 stopped (input, guard, config) · 2 provider error.
- [backlog § Planning decisions](../backlog.md#planning-decisions): the inference row settles two points.
  - Usage errors exit 1, so that 2 stays reserved for provider errors.
  - `effort` is optional, and absent means the model default.
- [design § Security](../../03-design/design.md#security): NFR-004. The key comes only from `ANTHROPIC_API_KEY`. It is never read from config, never printed and never logged. The section also lists the `.gitignore` entries.
- [design § Integrations](../../03-design/design.md#integrations): the prices that seed the example are Opus 5.5 $4 in / $20 out per MTok, with the pricing page URL, checked 2026-10-17 ([ADR-0001](../../decisions/ADR-0001-model-and-provider.md#decision)).
- [design § Cost guard](../../03-design/design.md#cost-guard) and [design § Kill switch and alerting](../../03-design/design.md#kill-switch-and-alerting): `eur_per_usd` and `guard_eur` drive the R-011 guard. A zero or negative value would make every cost €0 or turn the guard off. That is why this item carries `money`.
- [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types): `StoppedError` and `ProviderError`.

### Config keys (planner decision from design § CLI)
- **Required**: the run stops when any of these is missing. They are the cost and price keys, the paths, and the lists the checks rely on.
  - `model`
  - `price_in_usd_mtok`
  - `price_out_usd_mtok`
  - `pricing_url`
  - `pricing_checked`
  - `eur_per_usd`
  - `style_file`
  - `data_dir`
  - `brands` (may be the empty list `[]`, but must be present, because the R-012 rule reads it)
- **With a default**:
  - `max_tokens` = 16000
  - `timeout_s` = 120
  - `guard_eur` = 15
  - `pdf_char_cap` = 60000
  - `effort`: absent by default, which means no effort is sent and the model default applies
- **Validation**: each failure raises `StoppedError` naming the key and the file. Booleans never count as numbers.
  - `eur_per_usd` must be a number > 0.
  - `guard_eur` must be a number > 0.
  - `price_in_usd_mtok` and `price_out_usd_mtok` must be numbers ≥ 0.
  - `pdf_char_cap` and `max_tokens` must be integers > 0.
  - `timeout_s` must be a number > 0.
  - `model`, `pricing_url`, `style_file` and `data_dir` must be non-empty strings.
  - `pricing_checked` must be a TOML date or a non-empty string.
  - `brands` must be a list of strings.
  - `effort`, if present, must be a non-empty string. Its value is passed on unchecked, because the API decides which values are valid.
  - An **unknown key** is an error, so that a typo such as `guard_euro` cannot silently leave the default in force.
- **Messages**:
  - `config not found: <path>`
  - `config: cannot parse <path>: <parser message>`
  - `config: missing key "<key>" (<path>)`
  - `config: "<key>" must be <rule> (<path>)`
  - `config: unknown key "<key>" (<path>)`
- **TOML parser**: `tomllib` on Python ≥ 3.11. On 3.10 it is the `tomli` dependency, declared as `tomli; python_version < "3.11"`. The design floor stays Python 3.10.

## Acceptance criteria
### AC-1: config is loaded with required keys and defaults
- Given `config.example.toml` copied to a temporary `HOME` with `eur_per_usd` filled in, and these variants:
  - the file missing;
  - a file that does not parse;
  - each required key removed in turn;
  - every defaulted key removed;
  - an unknown key added.
- When the config loader runs on each
- Then:
  - the valid file loads every key;
  - the defaulted keys take 16000, 120, 15 and 60000, and `effort` is `None`;
  - the missing file, the parse error, each missing required key and the unknown key each raise `StoppedError` with the message above, naming the path or the key.
- Verify: `python3 -m pytest tests/test_cli_config.py -q -k config` passes

### AC-2: values that would weaken the guard are refused (money)
- Given valid configs changed one value at a time:
  - `eur_per_usd` 0, -1, `"0.9"` (a string) and `true`;
  - `guard_eur` 0 and -5;
  - `price_in_usd_mtok` -1 and `"4"`;
  - `pdf_char_cap` 0 and 1.5;
  - `max_tokens` 0;
  - `timeout_s` 0;
  - `brands` `"GoodNotes"` (not a list);
  - `effort` `""`.
- When the config loader runs on each
- Then each raises `StoppedError` "config: \"<key>\" must be <rule> (<path>)" naming that key, and `eur_per_usd` 0.9 with `guard_eur` 12.5 loads
- Verify: `python3 -m pytest tests/test_cli_config.py -q -k validate` passes

### AC-3: the API key is required for real runs only and never exposed
- Given `ANTHROPIC_API_KEY` unset
- When `drafter draft <folder>` runs, and then `drafter draft <folder> --dry-run`
- Then:
  - the first exits 1 printing "ANTHROPIC_API_KEY not set";
  - the second passes the key check.
  - With the key set to a dummy value that the test builds at run time, no stdout, stderr or exception text of the CLI contains it.
- Verify: `python3 -m pytest tests/test_cli_config.py -q -k key` passes

### AC-4: stop errors and usage errors map to exit codes, and the temporary stop is explicit
- Given:
  - a step that raises `StoppedError`;
  - a step that raises `ProviderError`;
  - usage errors: an unknown command, a missing folder argument and an unknown option;
  - a valid config with a dry run.
- When the CLI handles each
- Then:
  - `StoppedError` exits 1 and `ProviderError` exits 2, each with its message on stderr.
  - The usage errors exit 1. The argparse default of 2 is overridden (Planning decisions inference row).
  - Until WI-010 wires the pipeline, a run that passes the checks prints "drafter draft: pipeline not wired yet" on stderr and exits 1.
- Verify: `python3 -m pytest tests/test_cli_config.py -q -k exit` passes

### AC-5: secrets and local data stay out of git (NFR-004)
- Given the repository after this item
- When the checks run
- Then:
  - `.gitignore` lists `.env`, `*.csv`, `draft-*.txt` and `config.toml`;
  - `config.example.toml` holds no key;
  - `git grep -n "sk-ant-"` returns nothing.
- Verify: `git grep -n "sk-ant-"` is empty, and `grep -E "^(\.env|\*\.csv|draft-\*\.txt|config\.toml)$" .gitignore` prints four lines

## Files / components
- `pyproject.toml`: adds the `drafter` console script → `drafter.cli:main`, and the dependency `tomli; python_version < "3.11"`.
- `.gitignore`: the four NFR-004 entries, plus the usual Python build and venv entries.
- `config.example.toml`: every key with its default. `eur_per_usd` is present but commented as "fill in from the card statement". The example also has:
  - `brands = ["GoodNotes", "Notability"]`;
  - `effort` as a comment only;
  - `pricing_checked = 2026-10-17`.
- `drafter/config.py`: loads and validates the config as above.
- `drafter/cli.py`: argument parsing for `draft` (usage errors exit 1), the key check, exit-code mapping and the temporary "not wired yet" stop.
- `tests/test_cli_config.py`: the tests of AC-1 to AC-4.

## Run behavior
- Trigger: the owner types `drafter draft <folder> [--dry-run]` ([design § Draft run](../../03-design/design.md#draft-run) step 1).
- Idempotency: reads config and environment only.
- Failure: a config or key problem exits 1 before any other step, with no API call, no draft and no log row.
- Rate limits: none.
- Dry run: `drafter draft <folder> --dry-run` loads and validates the config the same way and skips only the key check. Until WI-010, it then stops with "pipeline not wired yet" (exit 1).

## Out of scope
- Running the pipeline steps: WI-010.
- The `copy` and `show` commands: WI-011 and WI-012.
- Entering the owner's real `eur_per_usd`, key or Console limit. These are owner steps (DoR R3).
- Checking that `style_file` and `data_dir` exist. WI-003 and WI-005 check them when they are used.

## Verification
1. `pip install -e ".[dev]"` succeeds, and `drafter --help` lists `draft`.
2. `python3 -m pytest tests/test_cli_config.py -q`: all tests pass.
3. `git grep -n "sk-ant-"` is empty, and the `.gitignore` check passes as in AC-5.

## Rollback
Code-only change. No live call and no data written. To undo it, revert the item's commit (no release tag exists yet). The owner's `~/.config/papernest-drafter/config.toml` is never written by the tool and stays as it is. If a validation gap is found after merge, the Console spend limit (`20 / eur_per_usd` USD, [design § Kill switch and alerting](../../03-design/design.md#kill-switch-and-alerting)) still hard-stops spend independently. Time to undo: minutes.
