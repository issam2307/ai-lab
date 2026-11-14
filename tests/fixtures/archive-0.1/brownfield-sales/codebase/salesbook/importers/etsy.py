from datetime import datetime

from ..model import Sale
from ..money import to_cents

REQUIRED = {"Sale Date", "Item Name", "Quantity", "Price", "Order ID"}


def detect(header):
    return REQUIRED.issubset(header)


def parse(rows):
    out = []
    for r in rows:
        # Etsy exports dates as MM/DD/YY
        day = datetime.strptime(r["Sale Date"], "%m/%d/%y").date()
        qty = int(r["Quantity"])
        sku = (r.get("SKU") or "").strip() or r["Item Name"].strip()
        out.append(Sale("etsy", r["Order ID"], day, sku, r["Item Name"].strip(), qty, to_cents(r["Price"]) * qty))
    return out
