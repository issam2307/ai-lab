"""Monthly exchange rates (rates.csv, ADR-0001) and conversion of one month's sales to EUR (ADR-0002)."""
import csv
import re
from dataclasses import replace
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .money import to_eur_cents

HEADER = ["month", "currency", "units_per_eur"]
MONTH = re.compile(r"\d{4}-(0[1-9]|1[0-2])")


class MissingRates(Exception):
    """Non-EUR sales in `month` whose currency has no rate; raised once with every such currency."""

    def __init__(self, month, currencies):
        self.month = month
        self.currencies = list(currencies)
        super().__init__(f"missing rate for {', '.join(self.currencies)} in {month} (rates.csv)")


def _bad(line, reason):
    return ValueError(f"rates.csv line {line}: {reason}")


def load_rates(path):
    """rates.csv -> {(month, currency): Decimal units_per_eur}. A missing file gives {} (the file is optional).

    Raises ValueError starting `rates.csv line <n>:`; n is the physical line, header = 1.
    """
    path = Path(path)
    if not path.is_file():
        return {}
    rates, seen_at = {}, {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        header = [c.strip() for c in next(reader, [])]
        if header != HEADER:
            raise _bad(1, f"header must be {','.join(HEADER)}")
        for row in reader:
            line = reader.line_num
            cells = [c.strip() for c in row]
            if not any(cells):
                continue
            if len(cells) != 3:
                raise _bad(line, f"expected 3 cells, got {len(cells)}")
            month, currency, text = cells
            if not MONTH.fullmatch(month):
                raise _bad(line, f"month {month!r} is not YYYY-MM")
            try:
                rate = Decimal(text)
                valid = rate.is_finite() and rate > 0
            except InvalidOperation:
                valid = False
            if not valid:
                raise _bad(line, f"units_per_eur {text!r} is not a number > 0")
            key = (month, currency)
            if key in rates:
                raise _bad(line, f"duplicate rate for {currency} in {month} (first on line {seen_at[key]})")
            rates[key] = rate
            seen_at[key] = line
    return rates


def convert(sales, month, rates):
    """Keep the sales of `month` ('YYYY-MM'), in order; EUR sales pass through as the same object,
    others get revenue and royalty converted with one half-up rounding each and currency "EUR".

    Raises MissingRates once, naming every currency without a rate in order of first appearance.
    """
    y, m = map(int, month.split("-"))
    out, missing = [], []
    for s in sales:
        if (s.day.year, s.day.month) != (y, m):
            continue
        if s.currency == "EUR":
            out.append(s)
            continue
        rate = rates.get((month, s.currency))
        if rate is None:
            if s.currency not in missing:
                missing.append(s.currency)
            continue
        out.append(replace(
            s,
            revenue=to_eur_cents(s.revenue, rate),
            royalty=None if s.royalty is None else to_eur_cents(s.royalty, rate),
            currency="EUR",
        ))
    if missing:
        raise MissingRates(month, missing)
    return out
