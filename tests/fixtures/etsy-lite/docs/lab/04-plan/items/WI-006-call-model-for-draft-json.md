---
id: WI-006
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, WI-002, WI-003, WI-004, WI-015, brief, design, ADR-0001, ADR-0002, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-001, NFR-005, NFR-003, NFR-004]
kind: new
execution: todo
risk_flags: [money, external-party]
files: [drafter/model_client.py, tests/test_model_client.py, tests/fixtures/model/]
size: M
---

# WI-006: Call the model for the draft JSON

## Goal
The real client sends the WI-015 prompt and schema in exactly one streamed Messages API call. It returns a `Draft` with usage and request ID, or raises `ProviderError` with a fixed message. The fake client serves dry runs and tests with no network. The prompt building was split off to WI-015 in the revise pass.

## Context
- [design § Prompt builder and model client](../../03-design/design.md#prompt-builder-and-model-client): the request settings.
  - The call is `client.messages.stream(...)` followed by `get_final_message()`.
  - `max_retries` is 2, and the timeout applies per attempt.
  - `output_config.format` carries the JSON schema in the shape the cited [structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) page gives.
  - Not used: prefill, citations, the Files API, `fallbacks` and prompt caching.
  - Response handling: a `refusal` or `max_tokens` stop, or JSON that does not parse, goes to the provider-error path. The run keeps `usage` and `_request_id`.
- [backlog § Planning decisions](../backlog.md#planning-decisions): the inference row on effort. When the config key `effort` is set, it is sent as `output_config.effort`. When it is absent, no effort key is sent and the model default applies (`medium` on Opus 5.5, [effort](https://platform.claude.com/docs/en/build-with-claude/effort)).
- [design § Integrations](../../03-design/design.md#integrations): the Anthropic row, "Failure handling" column.
  - The SDK retries connection errors, 408, 409, 429 and ≥ 500 twice. After that the run exits 2 with "provider error".
  - A tier spend cap (429 `enforced_spend_limit_reached`) or the owner limit (400 "You have reached your specified API usage limits") gives "provider spend limit reached".
  - 401 gives "API key invalid".
  - A refusal, `max_tokens` or bad JSON exits 2.
- [design § Dry-run mode](../../03-design/design.md#dry-run-mode): the fake client returns fixture JSON from `tests/fixtures/`, with no network, no key and no cost. Tests inject failing fakes the same way.
- [design § Security](../../03-design/design.md#security): the only outbound host is the Anthropic API, through the SDK. The key never appears in messages. `ANTHROPIC_LOG` stays off.
- [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types): `Draft` and `ProviderError` (with `input_tokens`, `output_tokens` and `request_id`).
- WI-015 provides `system_prompt`, `user_message` and `schema`. WI-003 provides the style text and the headings. WI-004 provides the config: `model`, `max_tokens`, `timeout_s` and `effort`.

### Interface and rules (planner decisions)
- **Interface**: both clients expose `draft(inputs: FolderInput, style) -> ModelResult` (`FolderInput`: [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types)), where `ModelResult` = (`draft: Draft`, `input_tokens: int`, `output_tokens: int`, `request_id: str`).
  - `RealClient(config, sdk_client)` takes the SDK client, so tests can pass a stub.
  - `make_sdk_client(config, api_key)` builds `anthropic.Anthropic(api_key=…, max_retries=2, timeout=config.timeout_s)`.
- **Request keys**: the `messages.stream(...)` call gets exactly these keyword arguments and no other:
  - `model`;
  - `max_tokens`;
  - `system`;
  - `messages` (one user message);
  - `output_config` (`format`, plus `effort` when set).
  
  No `thinking`, `temperature`, `tools`, `metadata`, `stop_sequences` or `extra_*` key is sent, so the model's own default applies to thinking. A-011 measures the live token use either way.
- **Reply text**: the text blocks of the final message, concatenated. Thinking blocks are ignored.
- **Valid draft JSON**:
  - `title` is a string;
  - `tags` is a list of strings;
  - `sections` is a list of objects, each with a string `heading` and a string `content`.
  
  Anything else (a missing key, a wrong type, a section without `content`) is "not valid draft JSON". A `heading` value outside the template is left to the Assembler (WI-007), which flags it.
- **Request ID**: `getattr(final_message, "_request_id", None) or ""`. The SDK documents `_request_id` on object responses ([Python SDK § Request IDs](https://platform.claude.com/docs/en/api/sdks/python#request-ids)) but says nothing about a streamed final message. A missing value is therefore recorded as "" and never fails the run. The stub tests cover both the present and the absent case, and WI-013 AC-1 records which one the live rows show.
- **Spend-limit match rule**: an `anthropic.APIStatusError` counts as the spend limit when both conditions hold:
  - its `status_code` is 429 or 400;
  - `enforced_spend_limit_reached` or `You have reached your specified API usage limits` appears in `error.message` or in `str(error.body)`.
  
  Matching either place keeps the rule independent of where the SDK puts the text (design § Integrations).
- **Messages**: each message is built from fixed text and the status code only, never from `str(error)`, so nothing from the request can leak.

| Case | Message |
|---|---|
| `APITimeoutError` (checked before its parent class) | `provider error (timeout)` |
| `APIConnectionError` | `provider error (connection failed)` |
| 401 | `API key invalid` |
| spend limit (rule above) | `provider spend limit reached` |
| any other `APIStatusError` | `provider error (HTTP <status>)` |
| `stop_reason` `refusal` | `provider error: the model refused the request` |
| `stop_reason` `max_tokens` | `provider error: reply cut at max_tokens` |
| text that does not parse as JSON, or is not valid draft JSON (rule above) | `provider error: reply is not valid draft JSON` |

- **Usage on failure**: a failed reply (refusal, `max_tokens`, bad JSON) puts its usage and request ID on the `ProviderError`. SDK exceptions carry 0, 0 and "".
- **Fake client**: `FakeClient(fixture_path)` reads `tests/fixtures/model/draft.json`, which holds `title`, 13 `tags` and one `content` string. It builds `sections` with one `(heading, content)` pair per heading of the **loaded** style, so the headings come from the template and are never fixed in the fixture. It returns usage 0 / 0 and request ID "".
  - A dry run uses the real configured `style_file`, as WI-010 loads it.
  - On an owner folder, the fixture's numbers may raise number flags. That is expected for a `-dryrun` draft.

## Acceptance criteria
### AC-1: one streamed call with the schema, and effort only when set
- Given a stub SDK client that records its calls, and a config without `effort`, then with `effort = "low"`
- When the real client runs
- Then:
  - exactly one `messages.stream` call is made, and its keyword-argument names equal the request-keys set above. `model` and `max_tokens` come from config, `system` = `system_prompt(...)` and the user message = `user_message(...)`;
  - without `effort`, `output_config` holds only `format`, with the `schema(headings)` of WI-015 and no `effort` key;
  - with `effort`, `output_config` holds both `format` and `effort` = `"low"`;
  - no prefill, citations or `cache_control` appear anywhere in the request;
  - `make_sdk_client` passes `max_retries=2` and `timeout=timeout_s`.
- Verify: `python3 -m pytest tests/test_model_client.py -q -k request` passes

### AC-2: a good reply returns the Draft, usage and request ID
- Given a stub final message with `stop_reason` `end_turn`, a thinking block, then a text block holding valid JSON, usage 31,000 / 8,000 and a request ID
- When the real client returns
- Then the `ModelResult` holds a `Draft` with the JSON `title`, the `tags` as a tuple, the `sections` as (heading, content) pairs and an empty `description`, plus 31,000, 8,000 and the request ID. The same stub without a `_request_id` attribute gives request ID "" and no error.
- Verify: `python3 -m pytest tests/test_model_client.py -q -k success` passes

### AC-3: SDK errors map to the fixed messages, including the spend limit
- Given stubs raising each of these:
  - `APIConnectionError`;
  - `APITimeoutError`;
  - a 500;
  - a 401;
  - a 429 with `enforced_spend_limit_reached` only in `error.message`, and another with it only in `body`;
  - a 400 with "You have reached your specified API usage limits" only in `error.message`, and another with it only in `body`;
  - a 429 and a 400 without either substring.
- When the real client runs
- Then each raises `ProviderError` with the message in the table. The four spend-limit stubs all give `provider spend limit reached`, and the last two give `provider error (HTTP 429)` and `provider error (HTTP 400)`. With a dummy key built at run time, no message contains it.
- Verify: `python3 -m pytest tests/test_model_client.py -q -k sdkerror` passes. The tests may build SDK error objects with `httpx2.Response`: the SDK sends requests through `httpx2`, not `httpx` ([Python SDK § Configuring the HTTP client](https://platform.claude.com/docs/en/api/sdks/python#configuring-the-http-client)). The D9 searches run over `drafter/` only ([quality § Definition of Done](../quality.md#definition-of-done)).

### AC-4: bad replies are provider errors that keep their usage
- Given stub final messages with `stop_reason` `refusal`, with `stop_reason` `max_tokens`, with text that is not JSON, with JSON missing `tags`, and with a section that has no `content`, each carrying usage 1,000 / 500 and a request ID
- When the real client runs
- Then each raises `ProviderError` with its message from the table, and with `input_tokens` 1,000, `output_tokens` 500 and the request ID attached
- Verify: `python3 -m pytest tests/test_model_client.py -q -k badreply` passes

### AC-5: the fake client serves dry runs with no network
- Given a test fixture that monkeypatches `socket.socket` so that creating any socket raises, with `ANTHROPIC_API_KEY` unset, and the fixture style file loaded by WI-003
- When `FakeClient` is asked for a draft, and when a failing fake built for each AC-3/AC-4 message is used
- Then:
  - the fake returns a `Draft` whose section headings equal the loaded template's headings, in order, with usage 0 / 0 and request ID "";
  - a second style with different headings gives those headings instead;
  - each failing fake raises its `ProviderError`;
  - no socket is created.
- Verify: `python3 -m pytest tests/test_model_client.py -q -k fake` passes

## Files / components
- `drafter/model_client.py`: `RealClient`, `make_sdk_client`, `FakeClient`, the failing-fake helper, `ModelResult` and the error mapping.
- `tests/test_model_client.py`: the tests of AC-1 to AC-5, with stub SDK clients and the socket block.
- `tests/fixtures/model/`: `draft.json` with `title`, 13 tags and one `content`. The text uses only numbers that appear in `tests/fixtures/folders/sample/notes.txt` (WI-002), and holds no AI wording and no brand name.

## Run behavior
- Trigger: none of its own. This is step 5 of the draft run ([design § Draft run](../../03-design/design.md#draft-run)).
- Idempotency: no application-level retry and no repair call. The SDK makes at most 3 attempts ([design § Idempotency and retries](../../03-design/design.md#idempotency-and-retries)). An attempt that times out after the server did the work may still be billed, and the monthly reconciliation catches it.
- Failure: every failure raises `ProviderError` (exit 2), and no draft is written. WI-010 writes the row with outcome `provider-error`.
- Rate limits: one request per run, far below the Start-tier limits (design § Integrations).
- Dry run: the fake client. No network, no key and no cost.

## Out of scope
- Any live call. This item makes no real request. The first live calls are in WI-013 (DoR R3).
- The prompt text and the schema: WI-015.
- Assembly and checks of the reply: WI-007, WI-008 and WI-009.
- Writing the log row: WI-010.
- The Batch API, prompt caching, the Files API and native PDF blocks (ADR-0001, ADR-0003).

## Verification
1. `python3 -m pytest tests/test_model_client.py tests/test_prompt.py -q`: all tests pass with `ANTHROPIC_API_KEY` unset.
2. The two D9 searches of [quality § Definition of Done](../quality.md#definition-of-done) (HTTP-library imports and `etsy.com`, over `drafter/`): no match (NFR-001).
3. `git grep -n "sk-ant-"`: empty (D12, NFR-004).

## Rollback
Code-only change. This item makes no live call. To undo it, revert its commit (no release tag exists yet). If a later live run shows wrong spend behavior, revoke the key in the Console ([design § Kill switch and alerting](../../03-design/design.md#kill-switch-and-alerting)). The Console spend limit caps any loss. Time to undo: minutes.
