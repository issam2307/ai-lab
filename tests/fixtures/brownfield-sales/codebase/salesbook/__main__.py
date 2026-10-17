import argparse
import sys

from .summary import load, render, summarize


def main(argv=None):
    ap = argparse.ArgumentParser(prog="salesbook")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("summary")
    s.add_argument("folder")
    s.add_argument("--month", required=True, help="YYYY-MM")
    a = ap.parse_args(argv)
    sales, skipped = load(a.folder)
    print(render(summarize(sales, a.month)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
