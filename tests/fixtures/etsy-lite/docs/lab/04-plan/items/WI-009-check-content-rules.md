---
id: WI-009
type: work-item
status: approved
version: 1.0
depends_on: [WI-002, WI-008, brief, design, ADR-0003]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-010, R-012, R-013, NFR-001]
kind: new
execution: todo
risk_flags: []
files: [drafter/checker.py, drafter/etsy_rules.py, tests/test_checker_content.py]
size: M
---

# WI-009: Flag AI disclosures, brand names and unsupported numbers

## Goal
`check` also raises BLOCKING flags for:
- any AI-use claim;
- any configured brand not listed in notes.txt;
- any number that contradicts notes.txt or appears in neither source (Q-025 option c).

The signature and the WI-008 tests stay unchanged.

## Context
- [design § Checker](../../03-design/design.md#checker): the rule rows give the patterns and scope, and none of these rules has an auto-fix.
  - "AI disclosure": the exact patterns.
  - "Brand names": config `brands`, whole word, ignoring case, allowed when notes.txt lists the brand.
  - "Numbers".
  
  The **Number rule** paragraph gives the three ordered steps (contradicts notes.txt → passes → not found), the two messages, and why step 2 is permissive.
- [ADR-0003 § Consequences](../../decisions/ADR-0003-pdf-text-input.md#consequences): PDF numbers are facts unless they contradict notes.txt.
- [brief § Quality bar](../../02-definition/brief.md#quality-bar): NFR-001 requires tests for R-010, R-012 and R-013.
- [design § Verification strategy](../../03-design/design.md#verification-strategy): the rows for R-010/R-012 and for R-013 give the exact test cases.
- [WI-008 § Check signature](WI-008-check-etsy-format-rules.md#check-signature) defines `check(draft, facts, rules)`, `Rules` and the flag granularity. The other inputs are:
  - **notes text**: `facts.notes_text`, from [WI-002 § Facts type](WI-002-extract-number-facts.md#facts-type);
  - **brands**: `rules.brands`;
  - **number extraction**: `drafter/numbers.py`, from WI-002;
  - **types**: `Draft` and `Flag`, from [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types).

### Rules (planner decisions)
- **Order**: the content rules run after WI-008's auto-fixes, on the fixed title, tags and description. Tags are checked one by one, and their flags go on `tags`.
- **AI patterns**:
  - They are constants in `etsy_rules.py` as `AI_PATTERNS`, because the design keeps all constants there.
  - Every pattern is matched **case-insensitively** and as whole words: `\bAI\b`, `\bartificial intelligence\b`, `\b(ChatGPT|Claude|GPT)\b` and `\b(generated|created|made|written) (with|by|using) AI\b`.
  - This includes `\bAI\b`, so a lowercase tag such as "ai planner" and the title-case "Ai" are flagged. That is the intent of R-010: no AI claim in any case.
- **Brands**:
  - Each `rules.brands` entry is matched as a whole word, ignoring case, in the field text.
  - It is allowed when `facts.notes_text` contains it as a whole word, ignoring case.
- **Flag granularity**: one flag per rule per field. For the number rule, the contradiction check gives one flag per fact kind per field, because the notes value differs by kind. The not-found check gives one flag per field.
- **Messages**: offending values are listed in order of appearance, without duplicates.
  - AI: `AI-use wording: <match>, <match>`, listing the matched text as written.
  - Brand: `brand not listed in notes.txt: <brand>, <brand>`, using the config spelling.
  - Contradiction: `contradicts notes.txt (notes: <values> <unit>): <offending values>`.
    - `<values>` are the `notes_facts[kind]` values sorted numerically and joined with ", ".
    - `<unit>` is `pages`, `in`, `cm` or `mm`.
    - Examples: `contradicts notes.txt (notes: 120 pages): 122` and `contradicts notes.txt (notes: 8.5, 11 in): 12`.
  - Not found: `number not found in notes.txt or the PDF text: <values>`.
- **Number classification**: a draft number counts as a fact number of kind *k* when WI-002's fact extraction, run on the field text, types it as *k*.

## Acceptance criteria
### AC-1: AI-use claims block, in any case
- Given drafts containing each of these: "AI", "ai planner" (a lowercase tag), "Ai" (title case), "artificial intelligence", "Artificial Intelligence", "ChatGPT", "claude", "GPT", "made with AI", "Written By AI". Then a draft containing "maintain", "paint" and "said", and one whose title has both "AI" and "ChatGPT".
- When `check` runs
- Then:
  - each of the first ten gets one BLOCKING flag on the field that holds it;
  - the "maintain"/"paint"/"said" draft gets none, because only whole words match;
  - the title with both words gets exactly one flag, `AI-use wording: AI, ChatGPT`.
- Verify: `python3 -m pytest tests/test_checker_content.py -q -k disclosure` passes

### AC-2: brand names block unless notes.txt lists them
- Given `Rules(brands=("GoodNotes", "Notability"))` and a description with "goodnotes", first with notes text that does not contain it, then with notes text containing "GoodNotes"
- When `check` runs
- Then the first gets the BLOCKING `brand not listed in notes.txt: GoodNotes` on `description`, and the second gets none
- Verify: `python3 -m pytest tests/test_checker_content.py -q -k brand` passes

### AC-3: a number that contradicts notes.txt blocks, even if the PDF has it
- Given notes "120 pages" with PDF text containing 122 and a title with "122 pages". Then notes "8.5 x 11 in" and a description saying "8.5 x 12 in".
- When `check` runs
- Then the title gets `contradicts notes.txt (notes: 120 pages): 122` on `title`, and the description gets `contradicts notes.txt (notes: 8.5, 11 in): 12` on `description`
- Verify: `python3 -m pytest tests/test_checker_content.py -q -k contradict` passes

### AC-4: numbers from either source pass, others block
- Given:
  - a number present only in `pdf_numbers`;
  - a number in neither source;
  - a "100 pages" claim with `pdf_pages` 100 and no page count in notes.txt;
  - "3 in 1" in a tag.
- When `check` runs
- Then:
  - the first, third and fourth pass;
  - the second gets `number not found in notes.txt or the PDF text: <n>` on its field;
  - numbers are checked in title, tags and description, and the first matching step wins.
  
  Numbers past the PDF cut never reach `pdf_numbers`. WI-002 AC-3 already tests that, so it is not repeated here.
- Verify: `python3 -m pytest tests/test_checker_content.py -q -k numbers` passes

### AC-5: the format rules run first and the WI-008 tests are untouched
- Given a tag `-AI-` and a 14-tag list whose 14th tag holds "Notability"
- When `check` runs
- Then:
  - the tag is first cleaned to `AI` and then flagged by the AI rule;
  - the 14th tag is dropped by the count rule, so no brand flag is raised for it;
  - `tests/test_checker_format.py` is unchanged and still passes.
- Verify: `python3 -m pytest tests/test_checker_content.py -q -k order` passes, and `git diff --stat -- tests/test_checker_format.py` is empty

## Files / components
- `drafter/checker.py`: adds the three content rules to `check`, after the format rules.
- `drafter/etsy_rules.py`: adds `AI_PATTERNS`.
- `tests/test_checker_content.py`: the tests of AC-1 to AC-5.

## Run behavior
- Trigger: none of its own. This is step 6 of the draft run ([design § Draft run](../../03-design/design.md#draft-run)).
- Idempotency: pure function.
- Failure: never raises on draft content. Findings become BLOCKING flags.
- Rate limits: none.
- Dry run: covered by `drafter draft <folder> --dry-run` once WI-010 wires it. Here the check is pytest.

## Out of scope
- Removing or rewriting flagged text. These rules have no auto-fix, and the owner edits.
- Extending `FACT_UNITS`, `AI_PATTERNS` or the brand list. Those are owner constant or config edits.

## Verification
1. `python3 -m pytest tests/test_checker_content.py tests/test_checker_format.py -q`: all tests pass, and the format tests are unchanged.
2. The evidence cites NFR-001 for R-010, R-012 and R-013 (D8).
