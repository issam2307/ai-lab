---
id: WI-015
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, WI-003, WI-008, brief, design, ADR-0002]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-001, R-002, R-003, R-010, R-012, R-013]
kind: new
execution: todo
risk_flags: []
files: [drafter/prompt.py, tests/test_prompt.py]
size: S
---

# WI-015: Build the prompt and the JSON schema

## Goal
`drafter/prompt.py` builds three things from the folder inputs and the loaded style file: the system prompt, the user message, and the JSON schema with the heading enum. The model client (WI-006) sends them unchanged. This item was split off WI-006 in the revise pass to keep WI-006 inside size M.

## Context
- [design § Prompt builder and model client](../../03-design/design.md#prompt-builder-and-model-client):
  - **System prompt**: the fixed instructions in `prompt.py`, then the style file. The instructions are:
    - use only product facts from notes.txt or the PDF text, and where they disagree notes.txt wins (R-013, Q-025);
    - no third-party brand or app names unless notes.txt lists them (R-012);
    - no mention of AI use (R-010);
    - the tag and title limits, worded as in [Limits instruction](#limits-instruction-planner-decision) below;
    - one content block per heading, in the shop voice of the examples.
  - **User message**: notes.txt, the PDF page count, the PDF text (labelled, with any truncation notice) and the heading list.
  - **Schema**: the JSON schema block with `"enum":["<template headings>"]`.
- [ADR-0002 § Consequences](../../decisions/ADR-0002-draft-output-contract.md#consequences): the schema cannot carry length or count limits. The Checker enforces them.
- What this item takes in:
  - WI-001 provides `inputs: FolderInput`, which carries `notes_text`, `pdf_text`, `pdf_pages` and `notices` ([WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types));
  - WI-003 provides the full style text and the heading tuple;
  - WI-008 provides `TAG_COUNT`, `TAG_MAX_LEN` and `TITLE_MAX_LEN` in `drafter/etsy_rules.py` ([WI-008 § Check signature](WI-008-check-etsy-format-rules.md#check-signature)), set from the owner's R2 reading.

### Limits instruction (planner decision)
[ADR-0002 § Consequences](../../decisions/ADR-0002-draft-output-contract.md#consequences) makes `etsy_rules.py` the single authority for the Etsy limits. `prompt.py` therefore imports the three constants and never writes a limit as a literal. The instruction reads: "Give exactly {TAG_COUNT} tags. Each tag is at most {TAG_MAX_LEN} characters and uses only letters, digits, spaces, apostrophes and hyphens (no commas). The title is at most {TITLE_MAX_LEN} characters." The allowed characters are those of the design's tag-character rule ([design § Checker](../../03-design/design.md#checker)). Any extra title rule that WI-008 adds at R2 is enforced by the Checker only, and the prompt does not repeat it.

### User message layout (planner decision)
The parts come in this order, each introduced by its label line:
1. `## notes.txt`, then the notes text.
2. `## PDF page count`, then `pdf_pages`.
3. `## PDF text`. Next comes the message of each `input` NOTICE, one line each: "PDF text truncated at page n of N" or "No PDF text — drafted from notes.txt only". Then the PDF text, or `(none)` when it is empty.
4. `## Template headings`, then one `- <heading>` line per heading, in template order.

## Acceptance criteria
### AC-1: the system prompt carries the five instructions, then the whole style file
- Given the fixture style file (WI-003 `tests/fixtures/style/`)
- When the system prompt is built
- Then:
  - it starts with the fixed instructions and ends with the style file text, byte for byte;
  - the test checks the five instructions above (R-013, R-012, R-010, the limits, one block per heading) by one key phrase each, and the key phrases are listed in the test;
  - the limits sentence holds the values of `TAG_COUNT`, `TAG_MAX_LEN` and `TITLE_MAX_LEN`. `prompt.py` reads them as `etsy_rules.TAG_COUNT` etc. at call time (`from drafter import etsy_rules`, not `from drafter.etsy_rules import …`). With the three constants monkeypatched **on `drafter.etsy_rules`** to 12, 25 and 150, the prompt shows 12, 25 and 150. A copy of the constants kept in `prompt.py` would fail this test.
- Verify: `python3 -m pytest tests/test_prompt.py -q -k system` passes

### AC-2: the user message carries the inputs in the fixed layout
- Given notes text, PDF text with a truncation notice, `pdf_pages` 40 and three headings, and then the no-PDF case
- When the user message is built
- Then:
  - the four labelled parts appear in the order above, with the notice line directly under `## PDF text`;
  - in the no-PDF case, the part shows the no-PDF notice and `(none)`;
  - the headings appear as `- <heading>` lines in template order.
- Verify: `python3 -m pytest tests/test_prompt.py -q -k user` passes

### AC-3: the schema is the design schema with the heading enum
- Given the headings `("Intro", "What's inside", "How to use")`
- When the schema is built
- Then:
  - it equals the design's schema exactly: `additionalProperties` false at both object levels, `required` `title`/`tags`/`sections`, and section `required` `heading`/`content`;
  - `heading.enum` is the three headings in template order;
  - it has no `maxLength`, `maxItems` or `minItems` above 1.
- Verify: `python3 -m pytest tests/test_prompt.py -q -k schema` passes

## Files / components
- `drafter/prompt.py`: the fixed instructions, plus `system_prompt(style_text)`, `user_message(inputs, headings)` and `schema(headings)`. It imports the limits from `drafter/etsy_rules.py` and does not modify that file.
- `tests/test_prompt.py`: the tests of AC-1 to AC-3.

## Run behavior
- Trigger: none of its own. This is part of step 5 of the draft run ([design § Draft run](../../03-design/design.md#draft-run)). WI-006 calls it.
- Idempotency: pure functions.
- Failure: no failure path of its own. The inputs were validated by WI-001 and WI-003.
- Rate limits: none.
- Dry run: the fake client of WI-006 ignores the prompt. Here the check is pytest.

## Out of scope
- Sending the request, the effort setting or the response handling: WI-006.
- Prefill, citations, caching or the Files API (design: not used).
- Tuning the instruction wording on live results. That is an owner decision after the pilot (WI-013).

## Verification
1. `python3 -m pytest tests/test_prompt.py -q`: all tests pass.
