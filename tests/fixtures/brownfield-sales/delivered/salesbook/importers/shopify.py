from datetime import datetime

from ..model import Sale
from ..money import to_cents

REQUIRED = {"Name", "Created at", "Lineitem name", "Lineitem quantity", "Lineitem price", "Lineitem sku"}


def detect(header):
    return REQUIRED.issubset(header)


def parse(rows):
    out = []
    for r in rows:
        # Shopify: "2026-09-03 14:22:10 +0200"; one row per line item, order fields only on the first row
        day = datetime.strptime(r["Created at"][:10], "%Y-%m-%d").date()
        qty = int(r["Lineitem quantity"])
        sku = r["Lineitem sku"].strip() or r["Lineitem name"].strip()
        out.append(Sale("shopify", r["Name"], day, sku, r["Lineitem name"].strip(), qty, to_cents(r["Lineitem price"]) * qty))
    return out
