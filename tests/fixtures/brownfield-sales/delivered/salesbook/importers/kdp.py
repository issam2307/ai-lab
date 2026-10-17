"""Amazon KDP royalties report importer (design § KDP importer, ADR-0003).

Reads only the REQUIRED columns; personal columns of the report are never read.
Amounts stay in native-currency cents; conversion to EUR is rates.convert's job.
"""
from datetime import date

from ..model import Excluded, Sale
from ..money import to_cents

REQUIRED = {
    "Royalty Date",
    "Title",
    "ASIN/ISBN",
    "Transaction Type",
    "Net Units Sold",
    "Units Refunded",
    "Avg. Offer Price without tax",
    "Royalty",
    "Currency",
}

# Adding a type here is a change request (ADR-0003).
KNOWN_TYPES = frozenset({"Standard", "Standard - Paperback"})


def detect(header):
    return REQUIRED.issubset(header)


def channel_of(row):
    """Q-006 (a): one `kdp` column for every marketplace."""
    return "kdp"


def product_key(row):
    """Q-006 (b): keyed by ASIN/ISBN; paperback and ebook are separate products."""
    return row["ASIN/ISBN"]


def _day_or_none(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def parse(rows):
    out = []
    for i, r in enumerate(rows):
        row_type = r["Transaction Type"]
        if row_type not in KNOWN_TYPES:
            # header is line 1, so the data row at index i is line i + 2
            out.append(Excluded(channel_of(r), _day_or_none(r["Royalty Date"]), row_type, i + 2))
            continue
        units = int(r["Net Units Sold"])
        out.append(Sale(
            channel_of(r),
            "",
            date.fromisoformat(r["Royalty Date"]),
            product_key(r),
            r["Title"].strip(),
            units,
            to_cents(r["Avg. Offer Price without tax"]) * units,
            currency=r["Currency"],
            royalty=to_cents(r["Royalty"]),
            # CR-001: shown on its own as negative units; never changes units, revenue or royalty
            refunded=-int(r["Units Refunded"]),
        ))
    return out
