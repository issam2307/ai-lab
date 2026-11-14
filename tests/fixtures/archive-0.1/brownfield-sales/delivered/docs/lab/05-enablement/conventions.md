---
id: conventions
type: conventions
status: approved
version: 1.0
depends_on: [onboarding, design, ADR-0001, ADR-0002, ADR-0003]
last_updated: 2026-10-17
---
<!-- budget: 60 -->

# Conventions — salesbook

<!-- Only what an executor would get wrong by following defaults. No repo tour, nothing derivable from the code. Each rule names what triggers it (a path, a file type, a situation) and its evidence. Pruned at every retrospective. -->

## Commands
| Action | Command |
|---|---|
| Install | none — stdlib only, no manifest, no `tests/__init__.py`; supported Python 3.10+ (Q-018; owner's laptop 3.12, `.pyc` show 3.14) |
| Test | `python3 -m unittest discover -s tests` — from the repo root only (imports rely on cwd); verified 2026-10-17, 4 tests OK |
| Run | `python3 -m salesbook summary --month YYYY-MM <folder>` (verified 2026-10-17) |
| Golden capture | `python3 -m salesbook summary --month 2026-09 tests/data` — working-tree code equals `v0.3.0` |
| `.pyc` check (D16) | `git diff --name-only v0.3.0 HEAD -- '*.pyc'` — prints nothing |

## Rules
| Trigger | Rule | Why / evidence |
|---|---|---|
| Any amount | Integer cents only; parse with `money.to_cents`, print with `money.fmt` (pass it `int` only); new rounding goes in `money.to_eur_cents` with `ROUND_HALF_UP`. Leave `fmt`'s float division alone — the golden output depends on it | `salesbook/money.py:1,14,18`; ADR-0002 |
| Adding a channel | Module in `salesbook/importers/` with `detect(header) -> bool` and `parse(rows) -> list[Sale \| Excluded]`; append it **last** to `IMPORTERS`. Registering `kdp` is WI-003's job, not WI-002's | `importers/__init__.py:1-5`; design § Load |
| Importer `REQUIRED` set | Must not be a subset of another channel's header; first match wins in `IMPORTERS` order | `salesbook/summary.py:15` |
| KDP importer | Read only the `REQUIRED` columns; never read `Author Name` | design § Personal data |
| Changing `Sale` / `Excluded` | `Sale` is frozen and built with 7 positional args: new fields go last with defaults; change values with `dataclasses.replace`, never assignment | `model.py:5`, `importers/etsy.py:20` |
| `Sale.channel` | Lowercase; printed as the column name, columns sort alphabetically | `model.py:7`, `summary.py:39` |
| `Sale.revenue` / `royalty` | Revenue is gross (price × units), not royalty or payout. Both are **native-currency** cents until `convert`; only EUR sales reach `summarize`; royalty never enters revenue, channel cells or TOTAL | `model.py:13`, Q-001, Q-003, ADR-0002 |
| Any change to `render` | Byte-identical output when there is no KDP: TOTAL without royalty is `TOTAL\t\t<units>\t<revenue>`; a missing channel cell prints `0.00` but a missing royalty cell stays **empty**; `render` adds no trailing newline (CLI `print` does) | `summary.py:43,45,46`, `__main__.py:15` |
| Golden assertions | Compare `render(...)` to the golden text without final `\n`; compare CLI stdout to golden + `"\n"` | `summary.py:46`, `__main__.py:15` |
| Row order | Stable sort by `-revenue`; ties keep sorted-glob order — `convert` filters in order, never regroups | `summary.py:11,41` |
| Reading any CSV (incl. `rates.csv`) | `open(..., newline="", encoding="utf-8-sig")`; the header is line 1, so a data row's line is index + 2 | `summary.py:12` |
| `rates.csv` | Dropped by exact name **before** detection; it appears in neither `sales` nor `skipped`; optional unless a non-EUR month needs it | ADR-0001 |
| Unknown KDP rows | Importer yields `Excluded`; the CLI applies Q-007 = fail | ADR-0003, backlog Q-007 |
| CLI (`__main__.py`) | stdout carries only the TSV, from one `print` after all work; diagnostics go to stderr with return 1; catch only `MissingRates` and `load_rates`'s `ValueError` — no broad `except` | `__main__.py:14-16`; design § CLI |
| Test fixtures | Never edit `tests/test_salesbook.py` or `tests/data/`; KDP fixtures live in `tests/data_kdp/` or `tests/data_kdp_cases/` | `tests/test_salesbook.py:7,20-35`; D14 |
| Test paths / shared golden | Build paths with `Path(__file__).parent / …`; tests load as top-level modules, so share the golden text as a constant, never by importing a `TestCase` (discover runs it twice) | `tests/test_salesbook.py:7`; no `tests/__init__.py` |
| Dependencies | Stdlib only; add no third-party package | no manifest; NFR-003 |
| Python syntax and APIs | 3.10+: `X \| None` is fine; no 3.11+ APIs (`tomllib`, `ExceptionGroup`, `typing.Self`, `datetime.UTC`) even though the local interpreter has them | Q-018; ADR-0002 `int \| None` |
| Committing an item | Stage explicit paths — the item's files, its tests and `docs/lab/` — in one commit; never `git add -A` or `commit -a` | Q-017; deliver skill keep block |
| `__version__` | Stays `0.3.0` in every item; bump and tag happen at release | `salesbook/__init__.py:2` |

## Pitfalls observed
| Pitfall | Where | How to avoid |
|---|---|---|
| Tracked `__pycache__/*.pyc` are already modified and `docs/` is untracked | repo root (no `.gitignore`) | Owner's chore commit before WI-001 (`.gitignore` + untrack `.pyc`, Q-016) and one docs commit (Q-017); until then never stage `.pyc` |
| A new fixture in `tests/data/` breaks the channel-set and header assertions | `tests/test_salesbook.py:22-24,33-35` | Separate KDP fixture folders |
| An unmatched CSV silently lands in `skipped` | `summary.py:15-18` | Drop `rates.csv` by name; assert it is in neither list |
| Registering `kdp` without the non-EUR guard sums USD, GBP and EUR cents silently | `summary.py:33,44` | Register and guard in the same item (WI-003) |
| `summarize` returns a `defaultdict`: `t["X"]` creates a row | `summary.py:26` | Test absence with `in` / `.get` |
| `Excluded.day` may be `None`; passing `Excluded` to `summarize`/`convert` crashes | `summary.py:28`; ADR-0003 | Separate `Excluded` in `load` |
| Malformed Etsy/Shopify rows raise `ValueError` | `importers/etsy.py:17-18`; deferred row 5 | Let them crash; out of scope |

## Owner decisions
| ID | Answer | Date |
|---|---|---|
| Q-016 | "Chore commit before WI-001 (Recommended)." — owner untracks `.pyc` and adds `.gitignore` | 2026-10-17 |
| Q-017 | "One docs commit now, then docs/lab/ changes with each item's commit (Recommended)." | 2026-10-17 |
| Q-018 | "3.10 or later (Recommended) — my laptop runs Python 3.12." | 2026-10-17 |
