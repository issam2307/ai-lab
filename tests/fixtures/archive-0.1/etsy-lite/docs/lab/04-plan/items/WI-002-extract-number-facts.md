---
id: WI-002
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, brief, design, ADR-0003, quality, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-013, R-002]
kind: new
execution: todo
risk_flags: []
files: [drafter/numbers.py, drafter/etsy_rules.py, drafter/inputs.py, tests/test_numbers.py, tests/fixtures/folders/]
size: M
---

# WI-002: Extract the number facts from notes.txt and the PDF text

## Goal
The shared definitions of "number" and "fact number" exist. The Input reader's `FolderInput` carries a `Facts` record in its new `facts` field, and the owner has confirmed the extracted facts of the 3 pilot notes.txt files (A-014).

## Context
- [design § Checker](../../03-design/design.md#checker): the **Number rule** paragraph gives the exact definitions. Take its examples as test cases.
  - *Number*: a digit run with an optional decimal part, `,` → `.`, trailing decimal zeros dropped. Numbers inside words count too: `A5` → 5.
  - *Fact number*: a number, or each number of a `W x H` / `W × H` pair, followed by a `FACT_UNITS` keyword. An optional space or hyphen may sit between them, and case is ignored. `in` counts only after a pair.
- [design § Input reader](../../03-design/design.md#input-reader): the four facts and their scope. `pdf_numbers` comes only from the PDF text actually sent, with nothing past the truncation point. `pdf_pages` is the total page count of all PDFs.
- [design § Checker](../../03-design/design.md#checker): `FACT_UNITS` lives in `etsy_rules.py`. The units are `page`/`pages` → pages · `inch`/`inches`/`"` → inch · `cm` → cm · `mm` → mm · `in` → inch, only after a pair.
- [design § Design assumptions to measure](../../03-design/design.md#design-assumptions-to-measure): A-014. Print the extracted `notes_facts` for the 3 pilot notes.txt files, and the owner confirms they match. If they do not, the owner rewrites the line or adds a keyword to `FACT_UNITS` (a constant edit).
- The pilot folders are the 3 tag-pilot products, with paths recorded under Q-029 ([backlog § Planning decisions](../backlog.md#planning-decisions)). DoR R4 ([quality § Definition of Ready](../quality.md#definition-of-ready)) makes them available before WI-001 starts.
- WI-001 delivers `drafter/inputs.py` (`FolderInput`, `read_folder`, [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types)), the `python3 -m drafter.inputs` entry and the `make_pdf` helper in `tests/conftest.py`. This item adds the field `facts: Facts` to `FolderInput` (filled by `read_folder`) and the `notes_facts` print to the entry. It keeps every other `FolderInput` field, and uses the helper unchanged.

### Pair readings the design does not decide
Where the design is silent, this item takes the reading that keeps more facts:
- **No spaces around the `x`**: `148x210mm` is a pair. Spaces around `x`/`×` are optional, and so is the space before the unit. Result: mm {148, 210}.
- **Uppercase `X`**: `148X210 mm` is a pair. The design's "ignoring case" is read as covering the `x` too. Result: mm {148, 210}.
- **The same unit after each number**: `8.5 in x 11 in` is a pair carrying its unit on both sides. Result: inch {8.5, 11}. This holds only when both units are the same keyword. A lone `in` after a single number is still not a fact, so `3 in 1` gives no fact.

## Facts type
`drafter/numbers.py` defines `Facts`, a frozen dataclass that the Checker (WI-008, WI-009) receives as `facts`:
- `notes_text: str`: the notes.txt text, used by the brand rule in WI-009.
- `notes_numbers: frozenset[str]`
- `notes_facts: dict[str, frozenset[str]]`, keyed by kind: `pages`, `inch`, `cm`, `mm`.
- `pdf_numbers: frozenset[str]`
- `pdf_pages: int`

Every number is held in its canonical string form: `,` → `.`, then trailing decimal zeros are dropped, then a bare trailing `.` is dropped. For example `8,50` → `8.5`, `8.0` → `8`, `120` → `120`. Equal values therefore compare equal as strings.

## Acceptance criteria
### AC-1: numbers are extracted and normalised
- Given the strings `12`, `8.5`, `8,5`, `8.50`, `A5`, `size 148x210`
- When the number extraction runs
- Then it yields `12`, `8.5`, `8.5`, `8.5`, `5`, `148` and `210`, and `8.50` compares equal to `8.5`
- Verify: `python3 -m pytest tests/test_numbers.py -q -k number` passes

### AC-2: fact numbers are typed by unit
- Given `120 pages`, `120-page`, `8.5 x 11 in`, `8.5 × 11"`, `A5 148 x 210 mm`, `21 cm`, `3 in 1`, `148x210mm`, `148X210 mm`, `8.5 in x 11 in`
- When fact extraction runs
- Then it yields:
  - pages 120 for both `120 pages` and `120-page`;
  - inch {8.5, 11} for both `8.5 x 11 in` and `8.5 × 11"`;
  - mm {148, 210} for `A5 148 x 210 mm`;
  - cm 21;
  - **no** fact for `3 in 1`;
  - mm {148, 210} for both `148x210mm` and `148X210 mm`;
  - inch {8.5, 11} for `8.5 in x 11 in`.
- Verify: `python3 -m pytest tests/test_numbers.py -q -k fact` passes

### AC-3: the Input reader hands on the facts, and nothing past the cut
- Given the fixture folder `tests/fixtures/folders/sample/` copied to `tmp_path`, with notes stating "120 pages" and "8.5 x 11 in". A 3-page PDF is added with `make_pdf`: page 1 holds "31", and page 3 alone holds the sentinel "987654". The cap lets pages 1–2 through and cuts before page 3.
- When `read_folder` reads it
- Then the returned `FolderInput.facts` has:
  - `notes_numbers` holding every notes number;
  - `notes_facts` equal to `{"pages": {"120"}, "inch": {"8.5", "11"}}`;
  - `"31"` in `pdf_numbers` and `"987654"` **not** in `pdf_numbers`;
  - `pdf_pages` equal to 3;
  - `notes_text` equal to the notes text.
- Verify: `python3 -m pytest tests/test_numbers.py -q -k reader` passes

### AC-4: the owner confirms the pilot facts (A-014)
- Given the 3 tag-pilot folders recorded under Q-029 (DoR R4), the same as WI-001 AC-4
- When `python3 -m drafter.inputs <folder>` runs on each
- Then it also prints `notes_facts` by kind, and the owner confirms they match the facts stated in each notes.txt. Any mismatch is recorded with the owner's chosen remedy: rewrite the line, or add a keyword to `FACT_UNITS`.
- Verify: the outputs and the owner's confirmation are recorded in the evidence file

## Files / components
- `drafter/numbers.py`: number and fact-number extraction, and the `Facts` type. The Checker shares them (WI-009).
- `drafter/etsy_rules.py`: created with `FACT_UNITS` only. WI-008 adds the Etsy limits.
- `drafter/inputs.py`: `FolderInput` gains `facts: Facts`, which `read_folder` fills. The measurement entry prints `notes_facts`.
- `tests/test_numbers.py`: the tests of AC-1 to AC-3.
- `tests/fixtures/folders/`: adds `sample/notes.txt`, a short product note stating "120 pages" and "8.5 x 11 in". It is also the sample folder for the WI-010 dry run.

## Run behavior
- Trigger: none of its own. This is part of step 2 of the draft run ([design § Draft run](../../03-design/design.md#draft-run)).
- Idempotency: pure functions on text, with no side effects.
- Failure: no new failure path. Text that cannot be parsed yields no numbers and never raises an error.
- Rate limits: none.
- Dry run: covered by `drafter draft <folder> --dry-run` once WI-010 wires it. Here the check is pytest.

## Out of scope
- Applying the number rule to a draft (contradiction and not-found flags): WI-009.
- The Etsy limits in `etsy_rules.py`: WI-008, which needs the owner's C-09 reading (DoR R2).
- Any unit beyond the design's `FACT_UNITS` list, unless the owner adds it under AC-4.

## Verification
1. `python3 -m pytest tests/test_numbers.py tests/test_inputs.py -q`: all tests pass, including the WI-001 tests.
2. `python3 -m drafter.inputs <pilot folder>` on each of the 3 pilot folders: `notes_facts` is printed and the owner's confirmation is recorded.
