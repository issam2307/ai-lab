---
id: WI-001
type: work-item
status: approved
version: 1.0
depends_on: [brief, design, ADR-0003, quality, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-002, R-007, NFR-003]
kind: new
execution: todo
risk_flags: []
files: [pyproject.toml, drafter/__init__.py, drafter/common.py, drafter/inputs.py, tests/test_inputs.py, tests/conftest.py]
size: M
---

# WI-001: Read the product folder input and measure the pilot PDFs

## Goal
The project exists as an installable Python package with its shared types. The Input reader turns a product folder into notes.txt text plus capped PDF text, with the page count and the input notices. The characters extracted from the 3 pilot folders are measured (A-010).

## Context
- [quality § Definition of Ready](../quality.md#definition-of-ready): **R1** and **R4** must both be met before this item starts. R1: the C-10 Writing Assistant trial result is recorded (Q-027). A result of 9 min or less stops the build. R4: the owner has recorded the paths of the 3 tag-pilot folders (Q-029). Both are recorded in [backlog § Planning decisions](../backlog.md#planning-decisions).
- [design § Input reader](../../03-design/design.md#input-reader): the notes.txt rules (file name matched case-insensitively, UTF-8 with a BOM tolerated, a decode error names the file), the PDF reading order, the cap at a page boundary and the two notices. Fact extraction is WI-002, not this item.
- [ADR-0003 § Decision](../../decisions/ADR-0003-pdf-text-input.md#decision): pypdf, page by page. Several PDFs are read in name order and count against **one** cap. Also the A-010 cap rule.
- [design § Design assumptions to measure](../../03-design/design.md#design-assumptions-to-measure): A-010. This item measures the PDF characters of each pilot folder. The provisional cap is 60,000.
- [design § Checker](../../03-design/design.md#checker): the flag shape is field, severity (`BLOCKING` or `NOTICE`) and message. The input notices go to the draft's FLAGS block but belong to no listing field. They use the field value `input` (see [Shared types](#shared-types) and the Supersedes line in [backlog § Planning decisions](../backlog.md#planning-decisions)).
- [design § Components](../../03-design/design.md#components): exit codes are 1 = stopped (input, guard, config) and 2 = provider error. The steps raise the two errors and the CLI maps them to exit codes (WI-004).
- [design § Operability](../../03-design/design.md#operability): Python ≥ 3.10. `pip install -e .` pulls `anthropic` and `pypdf`. pytest is for development.

## Shared types
This item creates `drafter/common.py`. Every later item uses these definitions and does not redefine them:
- `Flag`: a frozen dataclass with `field: str`, `severity: str` and `message: str`.
  - `field` is one of `title`, `tags`, `description`, `input`. `input` is used only for the Input reader's NOTICE flags.
  - `severity` is `BLOCKING` or `NOTICE`.
- `Draft`: a frozen dataclass with these fields:
  - `title: str`
  - `tags: tuple[str, ...]`
  - `sections: tuple[tuple[str, str], ...]`: (heading, content) pairs in the model's order
  - `description: str = ""`: empty until the Assembler (WI-007) fills it
  
  Steps return a new `Draft` (`dataclasses.replace`) and never mutate one.
- `StoppedError(message)`: the CLI maps it to exit 1.
- `ProviderError(message, input_tokens=0, output_tokens=0, request_id="")`: the CLI maps it to exit 2. The usage fields carry what a failed reply reported (WI-006).

`drafter/inputs.py` (not `common.py`) defines the reader's result, which WI-002, WI-006, WI-010 and WI-015 use under this name:
- `FolderInput`: a frozen dataclass with `notes_text: str`, `pdf_text: str` (the text sent, after the cap), `pdf_pages: int` (all PDFs), `pages_sent: int` and `notices: tuple[Flag, ...]` (the `input` NOTICE flags). WI-002 adds one field, `facts: Facts`.
- `read_folder(folder: Path, cap: int = 60000) -> FolderInput`.

### Reading rules (planner decisions)
- **PDF match**: every top-level file whose name ends in `.pdf`, case ignored (`.PDF` counts). Name order is `sorted(..., key=lambda p: (p.name.casefold(), p.name))`.
- **Page join**: page texts are joined with `"\n\n"`, also across PDFs. The separators count toward the cap, so the cap and every "characters" figure measure exactly the `pdf_text` that is sent (`len(pdf_text)`).
- **Unreadable PDF**: a PDF that pypdf cannot open or read (corrupt, or encrypted and not readable with an empty password) raises `StoppedError` "cannot read PDF <file name>: <exception class name>", before any API call. It is never skipped silently, and the user never sees a traceback (NFR-005).

## Acceptance criteria
### AC-1: notes.txt is read or the run stops naming it
- Given temporary folders holding `notes.txt`, `NOTES.TXT`, a UTF-8 file with a BOM, a file that is not valid UTF-8, and no notes file at all
- When the Input reader reads each folder
- Then:
  - the first three return their text (BOM removed);
  - the invalid file raises `StoppedError` naming the file;
  - the missing file raises `StoppedError` with "notes.txt not found in <folder>".
- Verify: `python3 -m pytest tests/test_inputs.py -q -k notes` passes

### AC-2: PDF text is capped at a page boundary with a notice
- Given a temporary folder with two text PDFs (made by the `make_pdf` helper) whose combined text is longer than a small test cap
- When the Input reader reads it with that cap
- Then:
  - the PDFs are read in name order;
  - pages are added until the next page would pass the cap;
  - the total page count of all PDFs is returned as N;
  - one `Flag("input", "NOTICE", "PDF text truncated at page n of N")` is returned. n is the **last page sent** and N is the total page count, both counted over all PDFs in name order against one cap (ADR-0003). If page 1 alone would pass the cap, n is 0.
- Verify: `python3 -m pytest tests/test_inputs.py -q -k cap` passes. The test asserts the exact n and N.

### AC-3: no PDF text means notes-only with a notice
- Given a folder with notes.txt and no PDF, and a folder with a PDF that has no extractable text (made by `make_pdf` with an empty page)
- When the Input reader reads each
- Then both return empty PDF text and `Flag("input", "NOTICE", "No PDF text — drafted from notes.txt only")`. Nothing is raised.
- Verify: `python3 -m pytest tests/test_inputs.py -q -k nopdf` passes

### AC-4: the pilot PDFs are measured (A-010)
- Given the 3 tag-pilot folders whose paths are recorded under Q-029 (DoR R4, [backlog § Planning decisions](../backlog.md#planning-decisions))
- When `python3 -m drafter.inputs <folder> [--cap N]` runs on each (default cap 60,000)
- Then the entry prints, for each PDF and for the folder total:
  - pages;
  - characters extracted with no cap;
  - characters sent at the cap;
  - "truncated at page n of N" or "not truncated".
  
  The evidence records the three outputs and the cap that the A-010 rule proposes: the **largest folder total of characters with no cap**, rounded up to a multiple of 10,000. A value that is already a multiple of 10,000 stays as it is.
- Verify: the three outputs are pasted into the evidence file with the proposed cap. The pilot (WI-013) confirms the cost condition of the rule later.

### AC-5: an unreadable PDF stops the run naming the file
- Given:
  - a folder with notes.txt and only a valid PDF `a.PDF` (upper-case extension);
  - a folder with notes.txt, `a.PDF` and a file `b.pdf` holding bytes that are not a PDF;
  - a folder with a PDF encrypted with a non-empty password (made with `make_pdf(..., password=...)`).
- When the Input reader reads each
- Then the first folder returns `a.PDF`'s text with `pdf_pages` > 0. The second raises `StoppedError` "cannot read PDF b.pdf: <exception class name>", and the third raises the same message for its file. No traceback reaches the user.
- Verify: `python3 -m pytest tests/test_inputs.py -q -k unreadable` passes

## Files / components
- `pyproject.toml`: package `drafter`, Python ≥ 3.10, dependencies `anthropic` and `pypdf`. The dev extra is `pytest` and `fpdf2` (fpdf2 makes the test PDFs). No console script yet (WI-004 adds it).
- `drafter/__init__.py`: package marker.
- `drafter/common.py`: the [Shared types](#shared-types).
- `drafter/inputs.py`: `FolderInput` and `read_folder` (the Input reader, [Shared types](#shared-types) and [Reading rules](#reading-rules-planner-decisions)). It also holds the `python3 -m drafter.inputs <folder> [--cap N]` measurement entry.
- `tests/test_inputs.py`: the tests of AC-1 to AC-3 and AC-5. Fixture folders are built in `tmp_path`.
- `tests/conftest.py`: the `make_pdf(path, pages: list[str], password: str | None = None)` helper. It writes one text page per string with `fpdf2` core fonts, and an empty string gives a page with no text. A `password` encrypts the file with `set_encryption(owner_password=password, user_password=password)`. Both passwords are set so that pypdf cannot open the file with an empty password. No binary PDF is committed. WI-002 and WI-010 reuse this helper.

## Run behavior
- Trigger: none of its own. This is step 2 of the draft run ([design § Draft run](../../03-design/design.md#draft-run)), wired in WI-010. The measurement entry is a developer aid, run by hand.
- Idempotency: read only. This step never writes to the product folder.
- Failure: a missing or undecodable notes.txt, or an unreadable PDF, raises `StoppedError` (exit 1 once wired) before any API call, draft or log row (R-007, NFR-005). No retry.
- Rate limits: none (local files).
- Dry run: covered by `drafter draft <folder> --dry-run` once WI-010 wires the pipeline. Here the check is pytest.

## Out of scope
- Number and fact extraction (`notes_numbers`, `notes_facts`, `pdf_numbers`): WI-002.
- Reading `pdf_char_cap` from config: WI-004 provides the config. This item takes the cap as a parameter (default 60,000).
- Setting the final cap: WI-013, once the cost per draft is measured.
- OCR, images, or sending the PDF itself (ADR-0003 option C needs a change request).

## Verification
1. `pip install -e ".[dev]"` succeeds in a fresh venv.
2. `python3 -m pytest tests/test_inputs.py -q`: all tests pass.
3. `python3 -m drafter.inputs <pilot folder>` on each of the 3 pilot folders: outputs recorded with the proposed cap.
4. The two D9 searches of [quality § Definition of Done](../quality.md#definition-of-done) (HTTP-library imports and `etsy.com`, over `drafter/`): no match.
