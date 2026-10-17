---
id: WI-014
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, brief, design, ADR-0002, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-006, R-009, NFR-005]
kind: new
execution: todo
risk_flags: []
files: [drafter/writer.py, tests/test_writer.py]
size: S
---

# WI-014: Write the draft file and render the blocks

## Goal
`drafter/writer.py` owns the draft-file format:
- it names a new draft file without ever replacing one;
- it writes the file through a `.part` file and a rename;
- it parses a draft file back;
- it renders the three blocks and the flags for the terminal.

WI-010, WI-011 and WI-012 use this contract. This item was split off WI-010 in the revise pass.

## Context
- [design § Draft writer and run log](../../03-design/design.md#draft-writer-and-run-log): the file name and the file layout.
  - The name is `<folder>/draft-YYYYMMDD-HHMMSS.txt`, in local time. A clash adds `-2`, `-3`, and a dry run adds `-dryrun`. The file is written as a `.part` and then renamed, and an existing file is never replaced (NFR-005).
  - The layout is a header (date, model, tokens, cost), then `===== TITLE =====`, `===== TAGS =====` (comma-separated), `===== DESCRIPTION =====` and `===== FLAGS =====`.
  - In the terminal, each BLOCKING flag is printed directly above its field.
- [design § Input reader](../../03-design/design.md#input-reader): the truncation and no-PDF notices go into the FLAGS block.
- [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types): `Draft`, and `Flag` with the field value `input` for input notices. The Supersedes line in [backlog § Planning decisions](../backlog.md#planning-decisions) records that field value.
- [WI-007](WI-007-assemble-description.md#context): the description has no trailing blank line.

## Draft file format
This is the contract. WI-010 writes through it, and WI-011 and WI-012 read through `parse_draft`. Each line is shown below; `<…>` is a value.

```
date: <YYYY-MM-DD HH:MM:SS local>
run: <live|dry-run>
model: <model>
tokens: <input> in / <output> out
cost: $<cost_usd, 6 places> / €<cost_eur, 6 places>
===== TITLE =====
<title>
===== TAGS =====
<tag>, <tag>, …
===== DESCRIPTION =====
<description lines, blank lines kept>
===== FLAGS =====
<SEVERITY> <field>: <message>
```

The rules of the format are:
- **Encoding**: UTF-8 with no BOM and `\n` line endings. The file ends with exactly one `\n`.
- **Blocks**: a block is every line between its marker and the next marker (or the end of file), joined with `\n`, with no trailing newline. The marker lines are matched exactly, in this order.
- **TAGS**: the tags joined with `", "`. The Checker removes commas inside tags, so splitting on `", "` is safe.
- **FLAGS**: one line per flag, `BLOCKING tags: 13 tags required, found 12` or `NOTICE input: PDF text truncated at page 3 of 40`, in the order the pipeline collected them. When there is no flag, the block has no lines.
- **Name**: `draft-YYYYMMDD-HHMMSS[-dryrun][-N].txt`, where N ≥ 2 is the clash suffix. The clash suffix always comes **after** `-dryrun` (`…-dryrun-2.txt`). The `.part` file is `<final name>.part`, so it never matches `draft-*.txt`.
- **`parse_draft(path)`** reads the file as UTF-8 and returns `(header: dict[str, str], draft: Draft, flags: list[Flag])`. The `Draft` has `title`, `tags` (a tuple), `description`, and empty `sections`. A file that does not follow the format raises `StoppedError` "not a drafter draft file: <path>".
- **`render(draft, flags)`** gives the terminal text:
  - for each of TITLE, TAGS and DESCRIPTION: that field's BLOCKING flag lines, then the marker, then the block;
  - then `===== FLAGS =====` with **all** flags (BLOCKING and NOTICE, including `input` notices) in the file's line format.
  
  The month-total line is not part of `render`; WI-010 prints it.

## Acceptance criteria
### AC-1: names never clash and dry runs are marked
- Given an injected clock fixed at 2026-10-17 14:03:22 local, and a folder that already holds `draft-20261017-140322.txt` and `draft-20261017-140322-dryrun.txt`
- When a live draft and then a dry-run draft are written
- Then:
  - they are named `draft-20261017-140322-2.txt` and `draft-20261017-140322-dryrun-2.txt`;
  - a third live write at the same second gives `-3`;
  - every existing file is byte-identical.
- Verify: `python3 -m pytest tests/test_writer.py -q -k name` passes

### AC-2: the file appears only complete, through `.part` and rename
- Given a normal write, then a write whose content step raises midway (an injected failure after the `.part` is opened)
- When each runs
- Then:
  - the normal write leaves the final file and no `.part`;
  - the failed write leaves neither a `.part` nor a final file, and re-raises as `StoppedError` "cannot write draft in <folder>: <reason>";
  - older drafts are byte-identical;
  - the rename target never exists before the rename.
- Verify: `python3 -m pytest tests/test_writer.py -q -k part` passes

### AC-3: the layout is exact and parses back
- Given a draft with a non-ASCII title (`é`, `—`), 13 tags, a three-section description, a BLOCKING flag on `tags`, a NOTICE on `description` and a NOTICE on `input`, written as a live run with 31,000 / 8,000 tokens, $0.284 and €0.2556
- When the file is written and then read with `parse_draft`
- Then:
  - the file text equals a golden string with `cost: $0.284000 / €0.255600` and the FLAGS lines `BLOCKING tags: …`, `NOTICE description: …` and `NOTICE input: …`;
  - `parse_draft` returns the same title, tags, description and three flags;
  - a draft with no flag has an empty FLAGS block and parses to `[]`;
  - a truncated file raises "not a drafter draft file".
- Verify: `python3 -m pytest tests/test_writer.py -q -k layout` passes

### AC-4: the terminal shows BLOCKING flags above their field and all flags at the end
- Given the AC-3 draft
- When `render` runs
- Then:
  - `BLOCKING tags: …` is the line directly above `===== TAGS =====`;
  - no flag line is above TITLE or DESCRIPTION;
  - the final `===== FLAGS =====` lists all three flags in file format.
- Verify: `python3 -m pytest tests/test_writer.py -q -k render` passes

## Files / components
- `drafter/writer.py`: naming, the `.part` write and rename, `parse_draft` and `render`.
- `tests/test_writer.py`: the tests of AC-1 to AC-4. Folders live in `tmp_path`, and the clock is injected.

## Run behavior
- Trigger: none of its own. This is step 7 of the draft run ([design § Draft run](../../03-design/design.md#draft-run)). WI-010 wires it.
- Idempotency: every write creates a new file. Nothing existing is ever replaced or changed.
- Failure: a write error raises `StoppedError`, leaving no `.part` and no final file.
- Rate limits: none.
- Dry run: the `-dryrun` name. Here the check is pytest.

## Out of scope
- Running the pipeline, the log row and the month-total line: WI-010 (and WI-005 for the format).
- Choosing the newest draft: WI-011.

## Verification
1. `python3 -m pytest tests/test_writer.py -q`: all tests pass.
