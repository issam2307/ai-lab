from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Sale:
    channel: str      # "etsy" | "shopify" — lowercase, used as a column name in reports
    order_id: str
    day: date
    sku: str          # product key; falls back to the title when the channel has no SKU
    title: str
    units: int
    revenue: int      # cents, item price x units, before fees and taxes
    currency: str = "EUR"        # ISO code of revenue/royalty; "EUR" after rates.convert()
    royalty: int | None = None   # cents; None = channel has no royalty (Etsy, Shopify)
    refunded: int = 0            # units refunded, <= 0; units, not money, never converted (CR-001)


@dataclass(frozen=True)
class Excluded:
    """A source row of an unknown type; never carries amounts into a total (ADR-0003)."""
    channel: str
    day: date | None  # None if unparsable -> treated as inside the requested month
    row_type: str     # raw `Transaction Type`
    line: int         # 1-based line in the source file (header = 1)
    source: str = ""  # file name, filled in by load
