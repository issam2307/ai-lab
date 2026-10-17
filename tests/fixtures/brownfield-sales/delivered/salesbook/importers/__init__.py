"""Each importer exposes `detect(header: list[str]) -> bool` and `parse(rows: list[dict]) -> list[Sale | Excluded]`.
Register new importers in IMPORTERS (last; first match wins) — the summary only sees registered ones."""
from . import etsy, kdp, shopify

IMPORTERS = [etsy, shopify, kdp]
