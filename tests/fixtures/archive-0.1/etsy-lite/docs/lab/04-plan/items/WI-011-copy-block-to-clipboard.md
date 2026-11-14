---
id: WI-011
type: work-item
status: approved
version: 1.0
depends_on: [WI-010, WI-014, brief, design, quality, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-006]
kind: modify
execution: todo
risk_flags: []
files: [drafter/clipboard.py, drafter/cli.py, tests/test_clipboard.py]
size: S
---

# WI-011: Copy one block of the newest draft to the Windows clipboard

## Goal
`drafter copy <folder> title|tags|description` puts one block of the newest **live** draft on the Windows clipboard through `clip.exe`. It asks before copying a field that carries a blocking flag, and it keeps non-ASCII text intact (A-012). Dry-run drafts are never copied.

## Context
- [design § Clipboard copy](../../03-design/design.md#clipboard-copy): the command takes the newest draft in the folder, takes the block and pipes it to `clip.exe`. A BLOCKING flag on that field is printed, and the tool asks "Copy anyway? [y/N]". Non-ASCII text (•, —, é) must survive.
- [backlog § Planning decisions](../backlog.md#planning-decisions): the **Supersedes line on design § Clipboard copy**. `copy` and `show` ignore `-dryrun` drafts, so fixture text can never reach the Etsy clipboard.
- [design § Copy](../../03-design/design.md#copy): the flow and the confirmation "Copied tags (13)".
- [design § Integrations](../../03-design/design.md#integrations): the `clip.exe` row. On failure, print the error; the text is still in the draft file.
- [design § Design assumptions to measure](../../03-design/design.md#design-assumptions-to-measure): A-012. If `clip.exe` garbles non-ASCII text, use the recorded workaround, PowerShell `Set-Clipboard` reading the text as UTF-8.
- [WI-014 § Draft file format](WI-014-write-draft-file.md#draft-file-format): the file-name pattern and `parse_draft`, used as they are. Blocks carry no trailing newline.
- [quality § Definition of Ready](../quality.md#definition-of-ready): R2, recorded in [backlog § Planning decisions](../backlog.md#planning-decisions). The owner's reading says how the Etsy form treats a comma-separated tag paste. `copy tags` copies the comma-separated TAGS line as R-006 asks. If the reading says the form does not split a comma paste, report it as a change request. Do not change the copied format here.

### Rules (planner decisions)
- **Eligible files**: names matching `draft-(\d{8})-(\d{6})(-(\d+))?\.txt`. Names with `-dryrun` and every other name are ignored.
- **Newest**: the largest (timestamp, clash number) pair, where no suffix counts as 1. A plain name sort is never used, because it puts `-10` before `-2`.
- **`newest_draft(folder)`** lives in `drafter/clipboard.py` so that WI-012 can reuse it. With no eligible file it raises `StoppedError` "no draft found in <folder>".
- **Text sent**: the block with any trailing newline stripped, as UTF-8 bytes on the stdin of `clip.exe`.
- **Confirmations**: `Copied title (<n> characters)`, `Copied tags (<n>)` and `Copied description (<n> characters)`.
- **Clipboard failure** (a non-zero return or `OSError`): exit 1 with "clipboard copy failed: <reason>; the text is in <draft path>".
- **Field argument**: anything other than `title`, `tags` or `description` is a usage error and exits 1.
- **Config**: `copy` loads no config and needs no key.

## Acceptance criteria
### AC-1: the requested block of the newest live draft is copied
- Given a folder holding `draft-20261017-140000.txt`, `draft-20261017-140000-2.txt`, `draft-20261017-140000-10.txt`, an older `draft-20261016-090000.txt` and a newer `draft-20261018-080000-dryrun.txt`
- When `drafter copy <folder> tags` runs with the clipboard subprocess stubbed
- Then:
  - the TAGS block of `…-140000-10.txt` is passed to the stub with no trailing newline;
  - "Copied tags (13)" is printed;
  - `title` and `description` copy their blocks from the same file, with their confirmations.
- Verify: `python3 -m pytest tests/test_clipboard.py -q -k newest` passes

### AC-2: a blocked field asks first
- Given a draft whose FLAGS block holds a BLOCKING flag on `tags` and a NOTICE on `description`
- When `drafter copy <folder> tags` runs with the answer empty, then with `y`; and `drafter copy <folder> description` runs
- Then:
  - the flag line is printed and "Copy anyway? [y/N]" is asked;
  - the empty answer copies nothing and exits 0;
  - `y` copies the block;
  - `description` copies without asking.
- Verify: `python3 -m pytest tests/test_clipboard.py -q -k confirm` passes

### AC-3: no draft, an invalid field and a clipboard failure each exit 1 cleanly
- Given each of these:
  - a folder with no `draft-*.txt`;
  - a folder holding only `-dryrun` drafts;
  - the field argument `price`;
  - a clipboard stub that returns non-zero;
  - a clipboard stub that raises `OSError`.
- When `drafter copy` runs
- Then:
  - the first two exit 1 with "no draft found in <folder>";
  - `price` exits 1 as a usage error;
  - each clipboard failure exits 1 with "clipboard copy failed: …; the text is in <draft path>";
  - no file changes in any case.
- Verify: `python3 -m pytest tests/test_clipboard.py -q -k failure` passes

### AC-4: non-ASCII text survives the copy (A-012)
- Given a draft (written by a live run, or renamed from the WI-010 dry run without `-dryrun`) whose description holds •, —, é and an emoji
- When the owner runs `drafter copy <folder> description` on the Windows machine, and pastes into Notepad and into the Etsy listing form without saving the listing
- Then all four characters appear unchanged. If they do not, switch the clipboard call to the design's PowerShell `Set-Clipboard` UTF-8 workaround and repeat the test.
- Verify: the owner's screenshot or note is recorded in the evidence

## Files / components
- `drafter/clipboard.py`: `newest_draft`, block selection, the confirmation prompt and the clipboard subprocess.
- `drafter/cli.py`: adds the `copy` command.
- `tests/test_clipboard.py`: the tests of AC-1 to AC-3, with the subprocess and the prompt stubbed.

## Behavior
- Current: the CLI has only `draft`.
- Expected: it also has `copy <folder> title|tags|description`.
- Unchanged: `drafter draft` behavior and exit codes (the WI-004 and WI-010 tests still pass), and `drafter/writer.py`. This item makes no change to it.

## Run behavior
- Trigger: the owner types `drafter copy <folder> <field>`.
- Idempotency: reads the draft only. Copying twice puts the same text on the clipboard.
- Failure:
  - no live draft → exit 1;
  - invalid field → exit 1;
  - clipboard error → exit 1 with a message that names the draft path.
  
  Nothing is written in any case.
- Rate limits: none.
- Dry run: not applicable, because the command has no paid or external side effect. Tests stub the subprocess.

## Out of scope
- Pasting into Etsy or saving a listing (C-03, NFR-001).
- `drafter show`: WI-012.
- Choosing an older draft or a dry-run draft.

## Verification
1. `python3 -m pytest -q`: the whole suite passes.
2. The manual A-012 test on the owner's machine, with its result recorded.
