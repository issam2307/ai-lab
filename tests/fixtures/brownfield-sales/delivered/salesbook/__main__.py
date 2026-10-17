import argparse
import sys
from pathlib import Path

from .rates import MissingRates, convert, load_rates
from .summary import RATES_FILE, load, render, summarize


def _fail(*messages):
    """Diagnostics go to stderr only; nothing reaches stdout (D11)."""
    for msg in messages:
        print(msg, file=sys.stderr)
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="salesbook")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("summary")
    s.add_argument("folder")
    s.add_argument("--month", required=True, help="YYYY-MM")
    a = ap.parse_args(argv)

    # design § CLI step order: load -> rates -> convert -> Q-007 policy -> one print
    excluded = []
    sales, skipped = load(a.folder, excluded=excluded)  # skipped still ignored (deferred)
    rates_path = Path(a.folder) / RATES_FILE
    try:
        rates = load_rates(rates_path) if rates_path.is_file() else {}  # ADR-0001: optional file
    except ValueError as e:  # malformed rates.csv; the message names the line
        return _fail(str(e))
    try:
        sales = convert(sales, a.month, rates)
    except MissingRates as e:  # reported before unknown rows (design step order)
        return _fail(str(e))

    # Q-007 = fail (ADR-0003): in-month unknown rows stop the run; day=None counts as in the month
    y, m = map(int, a.month.split("-"))
    in_month = [e for e in excluded if e.day is None or (e.day.year, e.day.month) == (y, m)]
    if in_month:
        return _fail(*(f'unknown {e.channel.upper()} row type "{e.row_type}" in {e.source} line {e.line}'
                       for e in in_month))

    print(render(summarize(sales, a.month)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
