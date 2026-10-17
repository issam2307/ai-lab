"""Each importer exposes `detect(header: list[str]) -> bool` and `parse(rows: list[dict]) -> list[Sale]`.
Register new importers in IMPORTERS — the summary only sees registered ones."""
from . import etsy, shopify

IMPORTERS = [etsy, shopify]
