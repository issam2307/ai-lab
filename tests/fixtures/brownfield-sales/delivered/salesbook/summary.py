import csv
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

from .importers import IMPORTERS
from .model import Excluded
from .money import fmt

RATES_FILE = "rates.csv"  # ADR-0001: dropped by exact name before detection, never in `skipped`


class UnknownRows(Exception):
    """Source rows of an unknown type found by `load` when the caller gave no `excluded` list (R-007)."""

    def __init__(self, records):
        self.records = list(records)
        super().__init__("unknown row types: " + "; ".join(
            f"{e.row_type!r} in {e.source} line {e.line}" for e in self.records))


def load(folder, excluded=None):
    """-> (sales, skipped). `Excluded` records go to `excluded` with `source` = file name;
    with no list given, any such record raises UnknownRows."""
    sales, skipped, unknown = [], [], []
    for path in sorted(Path(folder).glob("*.csv")):
        if path.name == RATES_FILE:
            continue
        with open(path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            header = reader.fieldnames or []
            imp = next((i for i in IMPORTERS if i.detect(header)), None)
            if imp is None:
                skipped.append(path.name)   # TODO: unknown files are silently skipped; should warn
                continue
            for rec in imp.parse(list(reader)):
                if isinstance(rec, Excluded):
                    unknown.append(replace(rec, source=path.name))
                else:
                    sales.append(rec)
    if excluded is None:
        if unknown:
            raise UnknownRows(unknown)
    else:
        excluded.extend(unknown)
    return sales, skipped


def summarize(sales, month):
    """month 'YYYY-MM' -> {sku: {"title", "units", "revenue", "by_channel": {channel: revenue},
    "royalty": cents or None, "refunded": units <= 0}}. Only EUR sales may reach it (G-02)."""
    y, m = map(int, month.split("-"))
    table = defaultdict(lambda: {"title": "", "units": 0, "revenue": 0, "by_channel": defaultdict(int),
                                 "royalty": None, "refunded": 0})
    for s in sales:
        if (s.day.year, s.day.month) != (y, m):
            continue
        if s.currency != "EUR":
            raise ValueError(f"non-EUR sale ({s.currency}) in {month}: convert to EUR before summarize")
        row = table[s.sku]
        row["title"] = row["title"] or s.title
        row["units"] += s.units
        row["revenue"] += s.revenue
        row["by_channel"][s.channel] += s.revenue
        if s.royalty is not None:
            row["royalty"] = (row["royalty"] or 0) + s.royalty
        row["refunded"] += s.refunded
    return table


def render(table):
    channels = sorted({c for r in table.values() for c in r["by_channel"]})
    royalties = [r["royalty"] for r in table.values() if r["royalty"] is not None]
    extra = ["refunded units", "royalty (not in revenue)"] if royalties else []
    lines = ["\t".join(["sku", "title", "units", "revenue"] + channels + extra)]
    for sku, r in sorted(table.items(), key=lambda kv: -kv[1]["revenue"]):
        cells = ([sku, r["title"], str(r["units"]), fmt(r["revenue"])]
                 + [fmt(r["by_channel"].get(c, 0)) for c in channels])
        if extra:
            cells += [str(r["refunded"]), "" if r["royalty"] is None else fmt(r["royalty"])]
        lines.append("\t".join(cells))
    total = sum(r["revenue"] for r in table.values())
    total_line = f"TOTAL\t\t{sum(r['units'] for r in table.values())}\t{fmt(total)}"
    if extra:
        total_line += "\t" * (len(channels) + 1) + "\t".join(
            [str(sum(r["refunded"] for r in table.values())), fmt(sum(royalties))])
    lines.append(total_line)
    return "\n".join(lines)
