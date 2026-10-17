---
id: WI-003
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, brief, design, ADR-0002]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-003, R-004]
kind: new
execution: todo
risk_flags: []
files: [drafter/style.py, tests/test_style.py, tests/fixtures/style/]
size: S
---

# WI-003: Load the style file and its template headings

## Goal
The Style loader returns the whole style file text, which is sent to the model on every run, and the ordered list of template headings. It stops the run with a named problem when the file, its encoding, its markers or its headings are wrong.

## Context
- [design § Style loader](../../03-design/design.md#style-loader):
  - the marker lines are `=== TEMPLATE ===` and `=== END TEMPLATE ===`, and heading lines start with `# `;
  - text under a heading is guidance for the model and is not copied;
  - text outside the block is example text;
  - the whole file goes into every run;
  - missing markers, no headings or duplicate headings → exit 1 naming the problem.
- [design § Input reader](../../03-design/design.md#input-reader): the notes.txt reading rule, which this item applies to the style file as well. The file is read as UTF-8 with a BOM tolerated, and a decode error stops the run naming the file.
- [ADR-0002 § Decision](../../decisions/ADR-0002-draft-output-contract.md#decision): the heading list feeds the JSON schema enum (WI-015), the Assembler order (WI-007) and the dry-run fake client (WI-006).
- [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types): `StoppedError` (exit 1).

Line rules (planner decision, applying the design rule to real files):
- Each line is compared after `rstrip()`. Trailing spaces, tabs and `\r` are ignored, and leading whitespace is kept. So `=== TEMPLATE ===  ` is a marker, and `  # Intro` is not a heading.
- A heading's text is the line after `# `, stripped. Duplicates are exact matches after that strip.
- A second `=== TEMPLATE ===` line is an error. An `=== END TEMPLATE ===` with no start marker before it counts as a missing start marker.

## Acceptance criteria
### AC-1: a valid style file yields text and ordered headings
- Given a fixture style file with example listings, then a template block holding three `# ` headings with guidance text under each, with trailing spaces on one marker line and one heading line
- When the Style loader reads it
- Then it returns the full file text unchanged and the three headings in file order, without the `# ` prefix, without trailing whitespace and without the guidance text
- Verify: `python3 -m pytest tests/test_style.py -q -k valid` passes

### AC-2: a malformed template stops the run with the named problem
- Given fixture files with these problems:
  - no `=== TEMPLATE ===` line;
  - no `=== END TEMPLATE ===` line;
  - a template block with no `# ` heading;
  - a block with the same heading twice;
  - two `=== TEMPLATE ===` blocks.
- When the Style loader reads each
- Then each raises `StoppedError` with a message that names the file path and the problem: "missing start marker", "missing end marker", "no headings", "duplicate heading \"<name>\"" or "more than one template block"
- Verify: `python3 -m pytest tests/test_style.py -q -k malformed` passes

### AC-3: a missing or undecodable file stops the run naming it
- Given a path with no file, a valid style file saved as UTF-8 with a BOM, and a file that is not valid UTF-8 (cp1252 bytes such as `0x96`)
- When the Style loader reads each
- Then:
  - the missing path raises `StoppedError` "style file not found: <path>";
  - the BOM file loads like AC-1, and the BOM does not appear in the returned text or in the first heading;
  - the cp1252 file raises `StoppedError` "style file is not valid UTF-8: <path>".
- Verify: `python3 -m pytest tests/test_style.py -q -k file` passes

## Files / components
- `drafter/style.py`: the Style loader. It returns the full text and the headings as a tuple.
- `tests/test_style.py`: the tests of AC-1 to AC-3. The BOM and cp1252 files are written in `tmp_path` by the tests.
- `tests/fixtures/style/`: one valid file and the five malformed files of AC-2. The valid file is also the style file for the test config of the dry runs (WI-006, WI-010). A dry run on the owner's machine uses the real configured `style_file`.

## Run behavior
- Trigger: none of its own. This is step 3 of the draft run ([design § Draft run](../../03-design/design.md#draft-run)).
- Idempotency: read only.
- Failure: `StoppedError` before any API call, with no draft and no log row.
- Rate limits: none.
- Dry run: covered by `drafter draft <folder> --dry-run` once WI-010 wires it. Here the check is pytest.

## Out of scope
- Editing the owner's real style file. That is the owner's one-time Q-023 edit (DoR R3).
- Reading `style_file` from config: WI-004 does that, and this item takes a path.
- Building the schema or the description: WI-015 and WI-007.
- Any encoding other than UTF-8. A cp1252 file is an error, and the owner re-saves it as UTF-8.

## Verification
1. `python3 -m pytest tests/test_style.py -q`: all tests pass.
