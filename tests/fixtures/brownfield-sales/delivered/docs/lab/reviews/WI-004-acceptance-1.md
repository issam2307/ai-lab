---
id: WI-004-acceptance-1
type: review
subject: WI-004
kind: acceptance
verdict: ACCEPT
reviewer: ai-lab:acceptance-reviewer
basis: []
date: 2026-10-17
---

# acceptance review — WI-004

## Verdict
ACCEPT. AC-1 to AC-5 are MET, each by a test in `tests/test_cli.py`, with passing runs and CLI output recorded in evidence WI-004-1. Every applicable DoD line is MET. The change stays inside the item's `files`. No blocker.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | WI-004 § Behavior ("`skipped` still ignored"); `tests/test_cli.py` | No regression check runs a folder holding an unrecognised CSV through `main`. None of `tests/data`, `tests/data_kdp` or the case folders has a skipped file. The code shows `skipped` is unused (`__main__.py:26`), but no recorded run shows it | optional test: a temp folder with the two `tests/data` files plus an unrecognised `.csv`, asserting `(0, GOLDEN_030 + "\n", "")` |
| 2 | minor | quality.md D16; item commit | The D16 evidence covers the working tree only (`git ls-files '*.pyc'` empty, 0 untracked `.pyc`). The item is not committed yet, so "no `.pyc` committed with the item" is not proven. The literal D16 command's defect is already in deferred.md:17 | at commit: `git show --name-only HEAD -- '*.pyc'` must print nothing |

Not a finding: `python3 -m unittest tests.test_cli` fails with ImportError. The conventions allow only `discover -s tests` from the repo root (`conventions.md:19,42`), and the test follows their shared-constant pattern.

## Per criterion
| Criterion | Result | Evidence |
|---|---|---|
| AC-1 | MET | `test_kdp_month_end_to_end_twice` (`test_cli.py:55-59`) runs twice and asserts `(0, KDP_SEPT + "\n", "")` for both. `KDP_SEPT` equals WI-003 AC-3's 4 lines. Verification 2 runs identical, stderr empty |
| AC-2 | MET | `test_cli.py:64-68` asserts exit 1, exact stderr `missing rate for GBP in 2026-09 (rates.csv)\n`, empty stdout. Recorded CLI run is the same |
| AC-3 | MET | In-month case (`:73-80`): exit 1, empty stdout, one stderr line naming `KENP Read`, `kdp-royalties-2026-09.csv`, `line 4`. Out-of-month case (`:83-87`): exit 0 and exact stdout `EUR_ONLY_SEPT` |
| AC-4 | MET | `:100-106` uses a temp folder holding only a `rates.csv` with rate `0` on line 2: exit 1, empty stdout, one stderr line containing `line 2` |
| AC-5 | MET | `:111-113` asserts `tests/data` has no `rates.csv`, then `(0, GOLDEN_030 + "\n", "")`. The 4 `test_salesbook` tests ok; `git diff --stat tests/test_salesbook.py` empty |
| D1 | MET | AC-1 to AC-5 |
| D2 | MET | Verification 1–4 run and recorded; 51 tests OK |
| D3 | MET | changed files equal `files` (lab files apart) |
| D4 | MET | no new out-of-scope finding from the executor; D16 issue already at deferred.md:17 |
| D5 | MET | Python 3.14.4, test command and fixture paths recorded. Fixtures are untracked until the item commit |
| D6 | MET | AC-1 asserts TOTAL 13 / 76.47 / 31.16 (M-01) |
| D7 | MET | sample stdout pasted in evidence |
| D8 | MET | stdlib only (`pathlib`, `contextlib`, `io`, `tempfile`, `unittest`); no manifest |
| D9 | MET | two CLI runs identical (`a == b` True); AC-1 test asserts the same |
| D10 | MET | no file written; outputs are `print` to stdout or stderr only |
| D11 | MET | missing rate, unknown row and malformed rates each tested: exit 1, stderr only, empty stdout |
| D12 | N/A | no network call |
| D13 | N/A | conversion unchanged; half-up test (`tests/test_rates.py:33`) passed in the 51-test run |
| D14 | MET | `discover -s tests` OK; `git diff --stat v0.3.0 -- tests/test_salesbook.py` empty |
| D15 | MET | AC-5 golden test over `tests/data` |
| D16 | MET (caveat) | `git ls-files '*.pyc'` empty, 0 untracked `.pyc`. The literal command shows only the 5a4ea5d deletions (deferred.md:17). Re-check at commit (finding 2) |

## Deferred candidates
- A malformed `--month` value (e.g. `2026-9x`) still ends in a traceback: `month.split("-")` in `convert` and `__main__.py:38` has no argparse check. This behaviour predates the item, and C-02 keeps the argument format.

## Owner decision
Accepted (2026-10-17): "1. Accept — I ran it on the KDP folder myself and got the 4 lines; without a rates.csv it refuses with a clear message."
