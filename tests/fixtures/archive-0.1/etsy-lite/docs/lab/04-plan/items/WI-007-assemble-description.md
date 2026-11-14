---
id: WI-007
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, WI-003, brief, design, ADR-0002]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-004]
kind: new
execution: todo
risk_flags: []
files: [drafter/assembler.py, tests/test_assembler.py]
size: S
---

# WI-007: Assemble the description in template order

## Goal
The Assembler turns the model's section list into a description that holds every template heading in template order. It flags missing and duplicate sections.

## Context
- [design § Assembler](../../03-design/design.md#assembler): for each heading in template order, the description holds the heading line without `# `, the trimmed content, then a blank line. An absent or blank section gives the heading plus `[MISSING SECTION]`, and a BLOCKING flag on the description. A duplicate section keeps the first, with a notice.
- [ADR-0002 § Decision](../../decisions/ADR-0002-draft-output-contract.md#decision): the tool fixes the layout, and the model writes only the section content (R-004).
- [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types): `Draft` (with `sections` as (heading, content) pairs, and `description`) and `Flag`. WI-003 provides the ordered heading tuple.

Planner decisions:
- **Signature**: `assemble(draft: Draft, headings) -> tuple[Draft, list[Flag]]`. It returns `dataclasses.replace(draft, description=…)`.
- **Ending**: there is **no trailing blank line** after the last section. Sections are separated by one blank line, lines are joined with `\n`, and the description ends with the last content line and no final newline.
- **Flag messages**:
  - one BLOCKING flag `missing section: <h1>, <h2>` on `description`, listing every missing or blank heading in template order;
  - one NOTICE `duplicate section, first kept: <h>` on `description` per duplicated heading.

## Acceptance criteria
### AC-1: sections are laid out in template order
- Given headings A, B, C, and model sections in the order C, A, B with surrounding whitespace in the content
- When the Assembler runs
- Then the description is exactly `"A\n<A content>\n\nB\n<B content>\n\nC\n<C content>"`, with the contents trimmed, no trailing blank line and no flag
- Verify: `python3 -m pytest tests/test_assembler.py -q -k order` passes

### AC-2: a missing or blank section is marked and blocks
- Given model sections where B is absent and C has blank content
- When the Assembler runs
- Then B and C each appear as the heading followed by a `[MISSING SECTION]` line, and one BLOCKING flag on `description` reads `missing section: B, C`
- Verify: `python3 -m pytest tests/test_assembler.py -q -k missing` passes

### AC-3: a duplicate section keeps the first
- Given model sections holding A twice with different content
- When the Assembler runs
- Then the first A content is used, and a NOTICE flag on `description` reads `duplicate section, first kept: A`
- Verify: `python3 -m pytest tests/test_assembler.py -q -k duplicate` passes

## Files / components
- `drafter/assembler.py`: the Assembler.
- `tests/test_assembler.py`: the tests of AC-1 to AC-3.

## Run behavior
- Trigger: none of its own. This is the first half of step 6 of the draft run ([design § Draft run](../../03-design/design.md#draft-run)).
- Idempotency: pure function.
- Failure: never raises on model content. Problems become flags.
- Rate limits: none.
- Dry run: covered by `drafter draft <folder> --dry-run` once WI-010 wires it. Here the check is pytest.

## Out of scope
- Etsy format and content checks: WI-008 and WI-009.
- Copying the template's guidance text into the description. The design keeps guidance for the model only.

## Verification
1. `python3 -m pytest tests/test_assembler.py -q`: all tests pass.
