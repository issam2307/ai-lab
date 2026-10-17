---
id: WI-008
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, WI-002, brief, design, ADR-0002, quality, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-005, NFR-002]
kind: new
execution: todo
risk_flags: []
files: [drafter/etsy_rules.py, drafter/checker.py, tests/test_checker_format.py]
size: M
---

# WI-008: Check and fix the draft against Etsy's format rules

## Goal
`check(draft, facts, rules) -> (draft, flags)` exists and enforces Etsy's tag and title limits from `etsy_rules.py`. Safe auto-fixes are applied, and every remaining violation is a BLOCKING flag on its field. This item also defines the `rules` argument that WI-009 and WI-010 use.

## Context
- [quality § Definition of Ready](../quality.md#definition-of-ready): **R2**. Before this item starts, the owner's re-reading of the two cited Etsy Help pages is recorded with its date in [backlog § Planning decisions](../backlog.md#planning-decisions) (Q-028; the Supersedes line for C-09 is in the same section). The reading covers:
  - 13 tags and tag ≤ 20 characters;
  - the allowed characters, including non-ASCII letters;
  - title ≤ 140 and any extra title rule;
  - how the form treats a bad tag, 12 tags or a comma paste.
  
  Implement the recorded values. If the reading contradicts a limit stated in R-005, stop and report it as a change request. Do not change the requirement here.
- **Re-size at R2 time**: if the reading adds more than one extra title rule, or changes a tag rule, re-estimate this item before it starts. If it would pass size M or 5 ACs, split it (the next free WI ID) before work begins.
- [design § Checker](../../03-design/design.md#checker): the rule-table rows for tag characters, tag count, tag length and title, with their auto-fix and BLOCKING columns. "Letters" means `str.isalpha` until C-09 confirms how Etsy treats non-ASCII letters. All constants live in `etsy_rules.py`.
- [brief § Requirements](../../02-definition/brief.md#requirements) gives the R-005 limits, and [brief § Quality bar](../../02-definition/brief.md#quality-bar) gives the NFR-002 test list.
- [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types): `Draft` and `Flag`. [WI-002 § Facts type](WI-002-extract-number-facts.md#facts-type): `Facts`. WI-002 also creates `etsy_rules.py` with `FACT_UNITS`.

## Check signature
This item defines the shared contract. WI-009 extends `check` without changing it, and WI-010 calls it.
- `Rules`, a frozen dataclass in `drafter/etsy_rules.py`:
  - `tag_count: int = TAG_COUNT` (13)
  - `tag_max_len: int = TAG_MAX_LEN` (20)
  - `title_max_len: int = TITLE_MAX_LEN` (140)
  - `brands: tuple[str, ...] = ()`. This field exists from this item on. WI-009 reads it, and WI-010 fills it from config `brands`.
  
  The defaults are the module constants, with the R2 reading date and the two Help-page URLs in a comment. An extra title rule recorded at R2 becomes one more constant and one more field.
- `check(draft: Draft, facts: Facts, rules: Rules) -> tuple[Draft, list[Flag]]` in `drafter/checker.py`. It is a pure function and returns `dataclasses.replace(draft, title=…, tags=…)`. This item ignores `facts` and `rules.brands`. The format auto-fixes run **first**, and WI-009's content rules run on the auto-fixed draft.
- **Title length** is counted in Python code points (`len(title)`) until the R2 reading says Etsy counts otherwise.
- **Flag granularity**: one flag per rule per field. The messages are:
  - `<n> tags, kept the first 13` (NOTICE, `tags`);
  - `13 tags required, found <n>` (BLOCKING, `tags`);
  - `tags over 20 characters: "<tag>", "<tag>"` (BLOCKING, `tags`);
  - `title is <n> characters, limit 140` (BLOCKING, `title`).
  
  Each number in a message comes from `rules`.

## Acceptance criteria
### AC-1: tag characters are cleaned
- Given the tags `planner, weekly`, `-budget`, `mom's  planner'`, `Planner` next to `planner`, and `!!!`
- When `check` runs
- Then:
  - other characters are removed, commas included;
  - a leading or trailing `'`/`-` is stripped;
  - spaces are collapsed;
  - the empty tag and the case-insensitive duplicate are dropped;
  - `'` and `-` inside a tag are kept.
- Verify: `python3 -m pytest tests/test_checker_format.py -q -k chars` passes

### AC-2: tag count is exactly 13 or blocks
- Given 14 valid tags, then 12 valid tags, then 13 tags that become 12 after AC-1 cleaning
- When `check` runs
- Then 14 tags keep the first 13, with the NOTICE `14 tags, kept the first 13` on `tags`. 12 tags (both cases) give the BLOCKING `13 tags required, found 12` on `tags`.
- Verify: `python3 -m pytest tests/test_checker_format.py -q -k count` passes

### AC-3: a tag over 20 characters blocks and is not cut
- Given 13 tags, one of them 21 characters long
- When `check` runs
- Then the tag is unchanged, and one BLOCKING flag on `tags` names it
- Verify: `python3 -m pytest tests/test_checker_format.py -q -k length` passes

### AC-4: the title is collapsed and blocks over 140
- Given a title with doubled spaces and newlines, a 140-code-point title holding `é`, and a 141-code-point title
- When `check` runs
- Then:
  - whitespace is collapsed;
  - the 140-code-point title passes;
  - the 141-code-point title is not truncated and gets `title is 141 characters, limit 140` on `title`;
  - each extra title rule recorded by the R2 reading is a BLOCKING check with its own test;
  - running `check` on its own output returns the same draft and the same BLOCKING flags (the 14-tag NOTICE does not repeat).
- Verify: `python3 -m pytest tests/test_checker_format.py -q -k title` passes

### AC-5: the NFR-002 test list passes
- Given these cases: 12 tags, 14 tags, a 21-char tag, a leading hyphen, a comma inside a tag, a duplicate tag and a 141-char title
- When the format test module runs
- Then each case has a named test and all pass (D10)
- Verify: `python3 -m pytest tests/test_checker_format.py -q -v` lists the seven cases as passed

## Files / components
- `drafter/etsy_rules.py`: adds the Etsy limits from the R2 reading (with the reading date and the two Help-page URLs in a comment) and the `Rules` dataclass.
- `drafter/checker.py`: `check` with the four format rules.
- `tests/test_checker_format.py`: the tests of AC-1 to AC-5. They build `Rules()` and any `Facts`.

## Run behavior
- Trigger: none of its own. This is the second half of step 6 of the draft run ([design § Draft run](../../03-design/design.md#draft-run)).
- Idempotency: pure function. Running `check` on its own output gives the same draft and the same BLOCKING flags.
- Failure: never raises on draft content. Violations become flags.
- Rate limits: none.
- Dry run: covered by `drafter draft <folder> --dry-run` once WI-010 wires it. Here the check is pytest.

## Out of scope
- The AI-disclosure, brand and number rules: WI-009.
- Calling or scraping Etsy (NFR-001), and any rule that is not in the design table or the R2 reading.

## Verification
1. `python3 -m pytest tests/test_checker_format.py -q`: all tests pass.
2. The evidence cites NFR-002 and the R2 reading date (D8).
