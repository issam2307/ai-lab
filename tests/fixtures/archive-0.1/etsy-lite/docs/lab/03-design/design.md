---
id: design
type: design
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-10-17
---

# Solution design — PaperNest Listing Drafter

<!-- Every section answers "what must an executor know that the code will not tell them". Reference R/NFR IDs; structural choices get an ADR. Headings are link targets for work items: keep them stable. -->

## Overview
<!-- One paragraph + one diagram (Mermaid) of components/steps and external parties. -->
`drafter` is a single-user Python CLI that the owner runs on demand in WSL (C-05). A run handles one product folder under `/mnt/c/` (Q-022). It reads `notes.txt` and the extracted text of the folder's PDFs (R-002, ADR-0003) plus the stored style file (R-003), and makes **one** call to the Anthropic Messages API with `claude-opus-5-5` (Q-018, Q-026, ADR-0001). The reply is JSON: a title, tags, and one content block per template heading (ADR-0002). The tool then does the rest locally:
- assembles the description in template order (R-004);
- checks and fixes the draft against Etsy's format rules and the content rules (R-005, R-010, R-012, R-013);
- saves a draft file in the folder (R-009) and logs tokens and cost (R-008);
- prints three blocks (R-006). A second command copies one block to the Windows clipboard (Q-020).

It deliberately does **not**: call Etsy (NFR-001), read images, use keyword data (C-06), keep data anywhere but local files, run on a schedule, or make a second model call to repair a draft.

```mermaid
flowchart LR
  O[Owner] -->|drafter draft FOLDER| CLI
  CFG[(config.toml)] --> CLI
  CLI --> IR[Input reader] --> PB[Prompt builder]
  SF[(Style file)] --> SL[Style loader] --> PB
  LOG[(runs.csv)] --> G{Cost guard}
  PB --> G -->|month total below 15 EUR| MC[Model client]
  MC <-->|HTTPS, one request| API[Anthropic Messages API]
  MC -->|JSON| AS[Assembler] --> CH[Checker] --> W[Draft writer and run log]
  IR -->|facts| CH
  W --> DF[(draft-*.txt in product folder)]
  W --> LOG
  W -->|3 blocks + flags| O
  O -->|drafter copy FOLDER tags| CP[Clipboard copy] -->|clip.exe| CB[Windows clipboard]
```

## Components
| Component / step | Responsibility | Implements | Owned data |
|---|---|---|---|
| CLI | Commands `draft`, `copy`, `show`; `--dry-run`; loads config; exit codes 0 ok · 1 stopped (input, guard, config) · 2 provider error | R-001, R-006, R-007 | — |
| Input reader | Reads notes.txt and PDF text with a cap; reports page count and truncation; extracts the number facts | R-002, R-007, R-013, RISK-006 | — (read only) |
| Style loader | Splits the style file into the template headings and the example text | R-003, R-004 | — (read only) |
| Cost guard | Refuses the run when the month's logged cost has reached €15 | R-011, NFR-003 | — |
| Prompt builder and model client | Builds the prompt and the JSON schema, makes one API call, returns the JSON and usage | R-001, R-010, R-012, R-013, NFR-005 | — |
| Assembler | Builds the description from the template order and the section contents | R-004 | — |
| Checker | Auto-fixes what is safe and raises blocking flags for the rest | R-005, R-010, R-012, R-013, NFR-002 | `etsy_rules.py` constants |
| Draft writer and run log | Writes the draft file without overwriting, appends a log row, prints the blocks | R-006, R-008, R-009, NFR-005 | draft files, `runs.csv` |
| Clipboard copy | Copies one block of the newest draft to the Windows clipboard | R-006 | — |

Build estimate (C-08), for the planner: ≈ 18–23 h in total. That covers CLI and config, the input reader, the model client, the assembler, the checker, the writer and log, copy, the tests with dry-run, and the 3-folder pilot. The Q-025 number rule (fact extraction by unit keyword, the contradiction check, its tests) adds ≈ 1–2 h to the earlier 17–21 h. It still fits C-08's 16–24 h, with about 1 h of margin at the top. If the build reaches 24 h, C-08 applies: `show` (the R-009 part) drops first. The draft file itself stays, because `copy` reads it. The number rule does not drop: it is R-013, a must.

### CLI
- `drafter draft <folder> [--dry-run]` · `drafter copy <folder> title|tags|description` · `drafter show <folder>` (R-009, could).
- Config file `~/.config/papernest-drafter/config.toml` holds no secrets. Keys: `model` (`claude-opus-5-5`, Q-026), `effort` (absent = API default), `max_tokens` (16000), `timeout_s` (120), `price_in_usd_mtok`, `price_out_usd_mtok`, `pricing_url`, `pricing_checked` (date), `eur_per_usd` (euros per 1 USD, from the card statement, Q-024), `guard_eur` (15), `pdf_char_cap` (60000, A-010), `style_file`, `data_dir`, `brands` (list).
- If `ANTHROPIC_API_KEY` is missing and the run is not a dry run: exit 1 with "ANTHROPIC_API_KEY not set".

### Input reader
- `notes.txt` (file name matched case-insensitively) missing → exit 1 with "notes.txt not found in <folder>". No API call, no draft, no log row (R-007). The file is read as UTF-8 with a BOM tolerated; a decode error stops the run and names the file.
- PDFs: every `*.pdf` at the top level of the folder, in name order, read page by page with pypdf (ADR-0003). Pages are added until the next page would pass `pdf_char_cap`. The tool then prints "PDF text truncated at page n of N", and that notice goes into the draft's FLAGS block.
- No PDF, or a PDF with no extractable text → the run continues from notes.txt only and prints "No PDF text — drafted from notes.txt only" (R-007).
- Facts handed on to the [Checker](#checker) (R-013, Q-025; "number" and "fact number" are defined there, in shared code): `notes_numbers` (every number in notes.txt) · `notes_facts` (its fact numbers by kind: pages, inch, cm, mm) · `pdf_numbers` (every number in the PDF text actually sent; numbers past the truncation point are not facts, since the model never saw them) · `pdf_pages` (total page count of all PDFs, read from the files; it counts as a pages fact only when notes.txt states no page count, otherwise notes.txt wins).

### Style loader
- Reads `style_file` (Q-021). The template sits between the lines `=== TEMPLATE ===` and `=== END TEMPLATE ===`, and each heading line starts with `# ` (Q-023). Text under a heading is guidance for the model, not copied. Everything outside the template block is example text, sent as is.
- Markers missing, no headings, or duplicate headings → exit 1 naming the problem. The whole file goes into every run: nothing is re-entered per listing (R-003, M-07).

### Cost guard
- Sums `cost_eur` over the `runs.csv` rows of the current **UTC** calendar month. This matches the provider's monthly reset at 00:00 UTC on the 1st ([rate limits](https://platform.claude.com/docs/en/api/rate-limits)).
- At or above `guard_eur` → exit 1 with "AI cost this month €x.xx has reached the €15 guard — no run" (R-011). The check runs before any API call. Dry runs skip it.

### Prompt builder and model client
- **System prompt:** the fixed instructions in `prompt.py`, then the style file. Instructions: use only product facts from notes.txt or the PDF text, and where they disagree notes.txt wins (R-013, Q-025); no third-party brand or app names unless notes.txt lists them (R-012); no mention of AI use (R-010); exactly 13 tags under Etsy's rules and a title of at most 140 characters; one content block per heading, in the shop voice of the examples.
- **User message:** notes.txt, the PDF page count, the PDF text (labelled, with any truncation notice), and the heading list.
- **Request:**
  - `model` from config (ADR-0001), `max_tokens` 16000, `output_config.format` = JSON schema ([structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs));
  - sent with `client.messages.stream(...)` and `get_final_message()`, because the SDK rejects non-streaming requests it expects to run long ([Python SDK](https://platform.claude.com/docs/en/api/sdks/python));
  - `max_retries` 2 (the SDK default), `timeout` 120 s per attempt.
- **Not used:** prefill (incompatible with JSON outputs); citations (400 together with `output_config.format`); the Files API (longer retention, see [Data](#data)); the `fallbacks` refusal parameter (benign content; a refusal goes to the provider-error path); prompt caching — the default TTL is 5 minutes, runs are minutes to days apart, and a cache write costs $5/MTok against $4 base on Opus 5.5, so there would be no hits ([prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [pricing](https://platform.claude.com/docs/en/about-claude/pricing)).
- **Response handling:** `stop_reason` of `refusal` or `max_tokens`, or JSON that does not parse → provider-error path. The tool keeps `usage.input_tokens`, `usage.output_tokens` and `_request_id` for the log.

```json
{"type":"object","additionalProperties":false,"required":["title","tags","sections"],
 "properties":{"title":{"type":"string"},"tags":{"type":"array","items":{"type":"string"}},
  "sections":{"type":"array","items":{"type":"object","additionalProperties":false,
   "required":["heading","content"],
   "properties":{"heading":{"type":"string","enum":["<template headings>"]},"content":{"type":"string"}}}}}}
```
Schemas cannot express `maxLength` or array limits beyond `minItems` 0/1, so every count and length rule lives in the Checker.

### Assembler
- Description = for each template heading, in template order: the heading line (without `# `), the section content trimmed, then a blank line (R-004).
- A heading that is absent, or has blank content → the heading plus a `[MISSING SECTION]` line, and a blocking flag on the description. A duplicate heading → the first one is kept, with a notice.

### Checker
A pure function `check(draft, facts, rules) -> (draft, flags)`. A flag is a field (title, tags or description), a severity (`BLOCKING` or `NOTICE`) and a message. All constants live in one file, `etsy_rules.py`: the Etsy limits (C-09: hard-coded, re-verified at plan, refreshed by the owner) and `FACT_UNITS`.

| Rule | Auto-fix | Left over → BLOCKING on the field |
|---|---|---|
| Tag characters (R-005): letters, digits, spaces; `'` and `-` only inside a tag | Remove other characters (commas included), strip a leading or trailing `'`/`-`, collapse spaces, drop empty tags and case-insensitive duplicates | — |
| Tag count = 13 (R-005) | More than 13 → keep the first 13 (notice) | Fewer than 13 |
| Tag length ≤ 20 (R-005) | none (a cut tag is a different keyword) | Any tag over 20 |
| Title ≤ 140 (R-005) | Collapse whitespace | Over 140 (no truncation). Extra title rules are added at plan (C-09) |
| AI disclosure (R-010): `\bAI\b`, "artificial intelligence", ChatGPT/Claude/GPT, "(generated\|created\|made\|written) (with\|by\|using) AI" | none | Any match |
| Brand names (R-012): config `brands` (seed: GoodNotes, Notability), whole word, ignoring case | none | Any match not in notes.txt |
| Numbers (R-013, Q-025): see below | none | Contradicts notes.txt, or found in neither source |

Letters means Unicode letters (`str.isalpha`) until C-09 confirms whether Etsy accepts non-ASCII letters.

**Number rule (R-013, Q-025).**
- *Number:* a digit run with an optional decimal part (`12`, `8.5`, `8,5`), also inside words (`A5` → 5). Compared after `,` → `.` and dropping trailing decimal zeros (`8.50` = `8.5`).
- *Fact number:* a number, or each number of a `W x H` / `W × H` pair, followed directly (optional space or hyphen, ignoring case) by a unit keyword in `FACT_UNITS`: `page`/`pages` → pages · `inch`/`inches`/`"` → inch · `cm` → cm · `mm` → mm · `in` → inch, **only after a pair** (so "3 in 1" is not a size). So `120 pages`, `120-page`, `8.5 x 11 in` and `A5 148 x 210 mm` all yield facts.
- For each number in the title, tags and description, first match wins:
  1. **Contradicts notes.txt** → BLOCKING "contradicts notes.txt (notes: 120 pages)": the number is a fact number of kind *k*, `notes_facts[k]` is not empty, and the value is not in `notes_facts[k]`. Appearing in the PDF text does not clear it.
  2. **Passes:** the value is in `notes_numbers` or `pdf_numbers`, or it is a pages fact equal to `pdf_pages` while notes.txt states no page count.
  3. **Otherwise** → BLOCKING "number not found in notes.txt or the PDF text".
- Consequence: a planner PDF holds many numbers (dates, 1–31), so rule 2 is permissive by the owner's choice. Rule 1 is what protects the facts notes.txt states, which is why A-014 matters.

### Draft writer and run log
- The draft is written only after every step has succeeded. The writer creates `<folder>/draft-YYYYMMDD-HHMMSS.txt` (local time; `-2`, `-3` on a name clash; `-dryrun` for dry runs) by writing a `.part` file and renaming it. It never replaces an existing file (NFR-005).
- File layout: a header (date, model, tokens, cost), then `===== TITLE =====`, `===== TAGS =====` (comma-separated), `===== DESCRIPTION =====`, `===== FLAGS =====`.
- `runs.csv` in `data_dir` is append-only. Columns: `timestamp_utc, folder, draft_file, model, input_tokens, output_tokens, cost_usd, cost_eur, outcome (ok|dry-run|provider-error), blocking_flags, request_id`.
  - `cost_usd = input_tokens × price_in + output_tokens × price_out` (per MTok); `cost_eur = cost_usd × eur_per_usd` (R-008).
- Terminal output: the three blocks, each blocking flag printed directly above its field, then "AI cost this month: €x.xx of €15".

### Clipboard copy
- `drafter copy <folder> <field>` reads the newest `draft-*.txt` in the folder, takes the block, and pipes it to `clip.exe` (Q-020).
- If that field carries a blocking flag, the tool prints it and asks "Copy anyway? [y/N]".
- Non-ASCII text (•, —, é) must survive the copy (A-012).

### Dry-run mode
`--dry-run` runs the full pipeline with a fake model client that returns a fixture JSON from `tests/fixtures/`. There is no network call, no key and no cost. The log row gets outcome `dry-run` and cost 0, and the draft name gets the `-dryrun` suffix. Tests inject failing fake clients in the same way.

## Data
<!-- Entities/assets, key fields, ownership, retention, personal-data flags. -->
| Asset | Location | Written by | Retention | Personal data |
|---|---|---|---|---|
| Product folder (notes.txt, PDFs, mockups) | `/mnt/c/...` (Q-022) | Owner. The drafter only reads it and adds draft files | Owner's | none (own products) |
| Style file | Windows folder, path in config | Owner | Owner's | none |
| Draft files | Product folder | Drafter, never overwritten | Until the owner deletes them | none |
| Run log `runs.csv` | `data_dir` on the Windows side (e.g. `/mnt/c/Users/<owner>/PaperNest/drafter-data/`) so the owner's backup covers it (NFR-007) | Drafter, append-only | Kept, for the monthly reconciliation | none |
| Config | `~/.config/papernest-drafter/config.toml` | Owner | — | none, no secrets |
| API key | `ANTHROPIC_API_KEY` environment variable | Owner | — | secret (NFR-004) |
| Copies held by the provider | Anthropic | Anthropic | "Delete inputs and outputs on our backend within 30 days", with exceptions: a longer-retention service under your control (Files API, not used), an agreement such as ZDR, Usage Policy enforcement, or the law ([privacy center, updated 2026-07-01](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data)) | The owner's product IP (RISK-005) |

**Provider terms (RISK-005 condition, NFR-007).** Training: "Anthropic may not train models on Customer Content from Services", and Customer Content covers Inputs and Outputs. Outputs: the customer owns its Outputs ([Commercial Terms, effective 2025-06-17](https://www.anthropic.com/legal/commercial-terms)). The RISK-005 acceptance condition is met on these cited terms.

## Integrations
| External party | Purpose | Interface | Limits / terms | Failure handling |
|---|---|---|---|---|
| Anthropic Messages API | Writes the draft content (R-001) | HTTPS through the `anthropic` Python SDK (Python ≥ 3.10); one request per run; model `claude-opus-5-5` in config (ADR-0001) | **Prices** (USD/MTok, input/output): Opus 5.5 $4/$20 · Sonnet 5.5 $2/$10 · Haiku 5.5 $0.10/$0.50 for prompts ≤ 100K tokens ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)). **Rate limits:** Start tier Opus 5.5 1,000 RPM / 2,000,000 ITPM / 400,000 OTPM. New organisations may start in an Evaluation tier with lower, unpublished limits; one request per run sits far below either ([rate limits](https://platform.claude.com/docs/en/api/rate-limits)). **Spend:** a tier cap (Start $500/month) plus an owner-set limit on the Console Billing page, set to `20 / eur_per_usd` USD (Q-024), which gives NFR-003 its hard limit (same page). **Terms:** see [Data](#data) | The SDK retries connection errors, 408, 409, 429 and ≥ 500 twice with backoff. After that: exit 2 "provider error", no draft, a log row with outcome `provider-error`. Tier spend cap (429 `enforced_spend_limit_reached`) or owner limit (400 "You have reached your specified API usage limits") → exit 2 "provider spend limit reached". 401 → "API key invalid". Refusal, `max_tokens`, or bad JSON → exit 2 |
| Windows clipboard (`clip.exe`) | Pasting blocks (R-006) | Subprocess call from WSL | Non-ASCII handling is unverified (A-012) | Print the error; the text is still in the draft file |

No Etsy integration: zero calls to Etsy, no publishing (NFR-001, C-03).

## Process flow
### Draft run
Trigger: the owner types `drafter draft <folder>`. Nothing is scheduled.
1. Load the config and check that the key is present (CLI).
2. Read notes.txt; stop if it is absent (R-007). Read the PDF text up to the cap; extract the number facts.
3. Load the style file and the template headings.
4. Cost guard: refuse when the month total is ≥ €15 (R-011).
5. One API call with the JSON schema.
6. Assemble the description, then check and fix the whole draft.
7. Write the draft file, append the log row, print the blocks, the flags and the month total.

If any step before 7 fails, nothing is written. The only exception is a log row for a provider error, which may have been billed.

### Copy
`drafter copy <folder> tags` → newest draft → block → blocking-flag confirmation → `clip.exe` → "Copied tags (13)".

## Idempotency and retries
- The only side effects are one paid API call, one **new** draft file and one log row. No external state changes.
- A re-run on the same folder gives a new timestamped draft and leaves older drafts untouched (NFR-005). Its cost is logged again, which is intended.
- Retries are the SDK's only: at most 2, with exponential backoff. There is no retry loop in the application and no repair call, so a run makes at most 3 attempts. An attempt that times out after the server did the work may still be billed, and the monthly reconciliation catches it.
- No partial draft: the file is renamed into place only after the checker has finished.

## Human approval points
- Every draft: the owner reviews it and pastes it into Etsy by hand. The tool never publishes (C-03).
- Blocking flags are printed above their field, and `copy` on a flagged field asks for confirmation.
- Model, prices, `eur_per_usd`, guard, brand list, Etsy rule constants and `FACT_UNITS`: the owner edits them; the tool never changes them itself.

## Kill switch and alerting
- Ctrl-C stops a run, and no draft is written.
- Cost kill switch, two layers: the R-011 guard at €15 on the logged estimate, and the provider spend limit on the Console Billing page at `20 / eur_per_usd` USD (Q-024), which hard-stops requests.
- Full stop: revoke the API key in the Console.
- No alerting, because nothing is scheduled. Errors print in the terminal. The monthly check is under [Operability](#operability).

## Security
- **NFR-004 (API key).** The key comes only from `ANTHROPIC_API_KEY`, set in the owner's shell profile or a `chmod 600` file it sources, outside the repo. It is never read from config and never written to drafts, logs or error messages. `.gitignore` covers `.env`, `*.csv`, `draft-*.txt` and `config.toml`. Leave `ANTHROPIC_LOG` (SDK debug logging) off for real runs.
- **NFR-001 (outbound traffic).** The only outbound host is the Anthropic API, through the SDK. No other HTTP library is imported, and no live currency rate is fetched (Q-024).
- **Data sent to the provider:** the style file, notes.txt and the PDF text only. No images and no customer data.

## Verification strategy
<!-- How each NFR and kind of requirement will be proven: test levels, tools, environments, evidence produced. -->
"WSL" rows are pytest runs with no network.

| Target | How | Environment | Evidence |
|---|---|---|---|
| R-005, NFR-002 | Checker unit tests: 12 and 14 tags, a 21-char tag, a leading hyphen, a comma inside a tag, a duplicate tag, a 141-char title | WSL | test report |
| R-004 | Assembler unit tests: heading missing, content empty, duplicate heading, order kept | WSL | test report |
| R-010, R-012 | Checker unit tests: an AI phrase flagged; a brand absent from notes.txt flagged, present in it allowed | WSL | test report |
| R-013, NFR-001 (Q-025) | Checker unit tests: a number in the PDF text only → passes; a number in neither → BLOCKING; "122 pages" when notes.txt says "120 pages" and 122 is in the PDF text → BLOCKING (contradiction); `8.5 x 12 in` against notes `8.5 x 11 in` → BLOCKING; `pdf_pages` with no page count in notes.txt → passes; "3 in 1" not read as a size | WSL | test report |
| R-008, R-011 | Unit tests with a fixture `runs.csv`: €14.99 runs, €15.00 refuses, the UTC month boundary, the cost formula | WSL | test report |
| R-007, NFR-005 | Dry-run tests: notes.txt missing; no PDF; fake client raising a connection error, a 500, a refusal, `max_tokens`, bad JSON → no new draft, existing draft byte-identical, exit 2, log row; a re-run gives a second file | WSL | test report + run log |
| R-001–R-003, R-006, R-009 | Dry run end to end on a fixture folder, then a live run on the 3 pilot folders | Owner's machine | draft files + run log |
| NFR-003, NFR-006, RISK-006, RISK-007, A-014 | Live pilot on the 3 pilot folders. Record per folder: input and output tokens, cost, wall-clock time, PDF characters extracted, truncated yes/no, description edits (M-04), false number flags | Owner's machine | pilot table in evidence |
| NFR-001, NFR-004 | `git grep -n "sk-ant-"` returns nothing; check .gitignore; inspect `runs.csv` and the drafts; code review of imports and outbound calls, grep for `etsy` and HTTP libraries | repo | command output + review note |
| NFR-007 | The owner confirms at plan that the backup covers `data_dir` and the product folders; provider terms cited in [Data](#data) | — | plan note |
| R-006 copy (A-012) | Manual test: copy a fixture block holding •, —, é and an emoji; paste into Notepad and the Etsy form | Owner's machine | screenshot or note |
| M-05 | Each month: the `runs.csv` month total against the Console billing page | Console | reconciliation line in the review log |

### Design assumptions to measure
| ID | Assumption | Test / rule | If false |
|---|---|---|---|
| A-010 | A provisional PDF text cap of 60,000 characters (≈ 24K tokens at the ≈ 2.5 characters per token given in the [models overview](https://platform.claude.com/docs/en/about-claude/models/overview)) holds the useful text of the largest pilot PDF | First work item: measure the characters extracted from each pilot PDF. Rule: cap = the largest pilot value rounded up to the next 10,000, as long as the measured cost per draft × 20 stays under €15. Otherwise keep 60,000 and accept truncation with its notice | Truncation hides facts → RISK-007 path (CR) |
| A-011 | A draft uses ≤ ≈ 31K input tokens (style file ≈ 5K, instructions ≈ 1.5K, notes ≈ 0.5K, PDF text at the cap) and ≤ ≈ 8K output tokens including adaptive thinking | Pilot token counts from `usage`; first monthly reconciliation against the bill | Re-price ADR-0001; the guard still caps the spend |
| A-012 | `clip.exe` keeps non-ASCII text when fed from WSL. Secondary reports say it decodes piped input with the system code page ([zenn.dev](https://zenn.dev/odetarou/articles/claude-code-copy-wsl2-garbled-fix?locale=en), [claudeissues #26564](https://claudeissues.com/issue/26564-bug-copy-command-mangles-utf-8-unicode-characters-in-wsl)) | Manual copy test (above) | Use the reported workaround: PowerShell `Set-Clipboard` reading the text as UTF-8 |
| A-013 | One draft takes ≤ 2 min with `claude-opus-5-5` at the default effort (NFR-006) | Time the 3 pilot folders | Lower `effort`, or switch the model (owner, ADR-0001) |
| A-014 | notes.txt states its numeric product facts (page count, sizes) as a number or `W x H` pair followed by a `FACT_UNITS` keyword, so the contradiction rule (Q-025) sees them | First work item: print the extracted `notes_facts` for the 3 pilot notes.txt files; the owner confirms they match. Pilot: count false number flags | The owner rewrites the line in that form, or adds the keyword to `FACT_UNITS` (constant edit) |

## Operability
- **Install (WSL):** Python ≥ 3.10 and a venv; `pip install -e .`, which pulls `anthropic` and `pypdf` (pytest for development); copy `config.example.toml` to `~/.config/papernest-drafter/config.toml`; set `ANTHROPIC_API_KEY`.
- **One-time owner steps:**
  - Enter `eur_per_usd` from the latest card statement, then set the Console spend limit to `20 / eur_per_usd` USD (Q-024).
  - Add the `=== TEMPLATE ===` / `=== END TEMPLATE ===` markers and `# ` headings to the style file (Q-023).
  - Confirm the backup covers `data_dir` (NFR-007).
- **Monthly:**
  - Reconcile `runs.csv` with Console billing (NFR-003, M-05). Update `eur_per_usd` from the card statement and re-set the Console limit to `20 / eur_per_usd` USD if the rate changed (Q-024).
  - Re-check the [pricing page](https://platform.claude.com/docs/en/about-claude/pricing) and update the prices and `pricing_checked` in config.
- **Upgrade and rollback:** tagged git releases; rollback = check out the previous tag. Data files are plain text and unaffected.
- **Model lifecycle:** the retirement of `claude-opus-5-5` is "not sooner than September 22, 2027" ([models overview](https://platform.claude.com/docs/en/about-claude/models/overview)). Switching models is a config edit (RISK-004).

## Decisions
<!-- Index of ADRs with one line each. -->
| ADR | Decision | Status |
|---|---|---|
| [ADR-0001](../decisions/ADR-0001-model-and-provider.md) | Anthropic Messages API (Q-018); model `claude-opus-5-5` (owner, Q-026) | draft |
| [ADR-0002](../decisions/ADR-0002-draft-output-contract.md) | Structured JSON output; the tool assembles the description and checks every rule locally; template markers per Q-023 | draft |
| [ADR-0003](../decisions/ADR-0003-pdf-text-input.md) | PDF input as text extracted with pypdf, capped at a page boundary; PDF numbers count as facts unless they contradict notes.txt (Q-025) | draft |

## Open design questions
<!-- optional -->
Inferred, not asked (2026-10-17): runtime = local CLI in WSL on Windows, run on demand (C-05) · language = Python (C-05) · data store = plain local files: style file, run log, drafts; no database (R-008, R-009, NFR-007) · paid services = one hosted AI API within €20/month, nothing else (C-04, C-06) · operator = the owner alone (brief, Users and actors).

| ID | Question | Answer | Date |
|---|---|---|---|
| Q-018 | Which AI API accounts with billing does the owner already have? | Anthropic API — "I want to use the Claude API." No-training and retention terms still to be cited (RISK-005, NFR-007) | 2026-10-17 |
| Q-019 | Is the text in the product PDFs selectable (text-based) or flattened images? | Yes, all — designed and exported from Canva with live text | 2026-10-17 |
| Q-020 | How should the three blocks be copied into Etsy (R-006)? | Terminal prints the blocks; one command copies a block to the Windows clipboard via `clip.exe` (recommended option) | 2026-10-17 |
| Q-021 | In what format does the style file (examples + description template) exist today? | One plain-text file holding the 3–5 best listings and the template, headings on their own lines | 2026-10-17 |
| Q-022 | Where do the product folders live? | A plain Windows folder, reached from WSL under `/mnt/c/` | 2026-10-17 |
| Q-023 | How does the tool tell template headings apart in the style file (R-004)? | Template between `=== TEMPLATE ===` / `=== END TEMPLATE ===`, each heading starting with `# ` (recommended option). The owner makes the one-time edit: "fine, I'll make the 5-minute edit" | 2026-10-17 |
| Q-024 | Which EUR/USD rate converts the logged cost for the €15 guard? | The owner enters `eur_per_usd` from the latest card statement and updates it at each monthly reconciliation (recommended option). Console spend limit = the dollar value of €20 at that rate (inferred from NFR-003, not contested) | 2026-10-17 |
| Q-025 | Which numbers may a draft contain without a blocking flag (R-013, Checker)? | Option c: numbers found in notes.txt or the extracted PDF text pass; any other number is flagged; a number that contradicts notes.txt (e.g. a different page count) is flagged as blocking. Owner: "A number that contradicts notes.txt must be flagged — that is what R-013 says." | 2026-10-17 |
| Q-026 | Which model (ADR-0001)? | `claude-opus-5-5` (recommended option) | 2026-10-17 |
