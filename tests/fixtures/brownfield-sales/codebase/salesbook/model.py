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
