import csv
from collections import defaultdict
from pathlib import Path

from .importers import IMPORTERS
from .money import fmt


def load(folder):
    sales, skipped = [], []
    for path in sorted(Path(folder).glob("*.csv")):
        with open(path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            header = reader.fieldnames or []
            imp = next((i for i in IMPORTERS if i.detect(header)), None)
            if imp is None:
                skipped.append(path.name)   # TODO: unknown files are silently skipped; should warn
                continue
            sales.extend(imp.parse(list(reader)))
    return sales, skipped


def summarize(sales, month):
    """month 'YYYY-MM' -> {sku: {"title", "units", "revenue", "by_channel": {channel: revenue}}}"""
    y, m = map(int, month.split("-"))
    table = defaultdict(lambda: {"title": "", "units": 0, "revenue": 0, "by_channel": defaultdict(int)})
    for s in sales:
        if (s.day.year, s.day.month) != (y, m):
            continue
        row = table[s.sku]
        row["title"] = row["title"] or s.title
        row["units"] += s.units
        row["revenue"] += s.revenue
        row["by_channel"][s.channel] += s.revenue
    return table


def render(table):
    channels = sorted({c for r in table.values() for c in r["by_channel"]})
    lines = ["\t".join(["sku", "title", "units", "revenue"] + channels)]
    for sku, r in sorted(table.items(), key=lambda kv: -kv[1]["revenue"]):
        lines.append("\t".join([sku, r["title"], str(r["units"]), fmt(r["revenue"])]
                               + [fmt(r["by_channel"].get(c, 0)) for c in channels]))
    total = sum(r["revenue"] for r in table.values())
    lines.append(f"TOTAL\t\t{sum(r['units'] for r in table.values())}\t{fmt(total)}")
    return "\n".join(lines)
