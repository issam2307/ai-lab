import csv
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from salesbook.importers import etsy, kdp, shopify
from salesbook.model import Excluded, Sale
from salesbook.rates import convert

HERE = Path(__file__).parent
KDP_FILE = HERE / "data_kdp" / "kdp-royalties-2026-09.csv"
ETSY_FILE = HERE / "data" / "etsy-sold-orders.csv"
SHOPIFY_FILE = HERE / "data" / "shopify-orders.csv"


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def kdp_row(**overrides):
    row = {
        "Royalty Date": "2026-09-04",
        "Title": "Calm Kids Coloring Book",
        "Author Name": "P. Nest",
        "ASIN/ISBN": "B0FAKE0001",
        "Marketplace": "Amazon.com",
        "Royalty Type": "60%",
        "Transaction Type": "Standard - Paperback",
        "Units Sold": "3",
        "Units Refunded": "0",
        "Net Units Sold": "3",
        "Avg. List Price without tax": "8.99",
        "Avg. Offer Price without tax": "8.99",
        "Royalty": "6.12",
        "Currency": "USD",
    }
    row.update(overrides)
    return row


class Detect(unittest.TestCase):
    """AC-1: only the KDP header is detected as KDP, and only as KDP."""

    def test_detection_matrix(self):
        kdp_header, _ = read(KDP_FILE)
        etsy_header, _ = read(ETSY_FILE)
        shopify_header, _ = read(SHOPIFY_FILE)
        self.assertTrue(kdp.detect(kdp_header))
        self.assertFalse(kdp.detect(etsy_header))
        self.assertFalse(kdp.detect(shopify_header))
        self.assertFalse(etsy.detect(kdp_header))
        self.assertFalse(shopify.detect(kdp_header))


class ParseSample(unittest.TestCase):
    """AC-2: the 4 sample rows become native-currency Sales."""

    def test_sample_rows(self):
        _, rows = read(KDP_FILE)
        sales = kdp.parse(rows)
        self.assertEqual(len(sales), 4)
        self.assertTrue(all(isinstance(s, Sale) for s in sales))
        self.assertEqual([s.units for s in sales], [3, 2, 4, 4])
        self.assertEqual(sum(s.units for s in sales), 13)
        self.assertEqual([(s.revenue, s.currency) for s in sales],
                         [(2697, "USD"), (1698, "EUR"), (1596, "GBP"), (1796, "EUR")])
        self.assertEqual([s.royalty for s in sales], [612, 386, 970, 1027])
        self.assertTrue(all(s.order_id == "" for s in sales))
        self.assertEqual([s.day for s in sales],
                         [date(2026, 9, 4), date(2026, 9, 11), date(2026, 9, 18), date(2026, 9, 25)])
        self.assertEqual(sales[2].title, "Weekly Planner 2027")


class Grouping(unittest.TestCase):
    """AC-3: Q-006 — one `kdp` channel, keyed by ASIN/ISBN; Author Name is never needed."""

    def test_channel_and_key(self):
        _, rows = read(KDP_FILE)
        self.assertTrue(all(kdp.channel_of(r) == "kdp" for r in rows))
        sales = kdp.parse(rows)
        self.assertTrue(all(s.channel == "kdp" for s in sales))
        self.assertEqual([s.sku for s in sales],
                         ["B0FAKE0001", "B0FAKE0001", "B0FAKE0002", "B0FAKE0002"])
        self.assertEqual([kdp.product_key(r) for r in rows],
                         ["B0FAKE0001", "B0FAKE0001", "B0FAKE0002", "B0FAKE0002"])

    def test_identical_without_author_name(self):
        _, rows = read(KDP_FILE)
        stripped = [{k: v for k, v in r.items() if k != "Author Name"} for r in rows]
        self.assertTrue(all("Author Name" not in r for r in stripped))
        self.assertEqual(kdp.parse(stripped), kdp.parse(rows))


class UnknownTypes(unittest.TestCase):
    """AC-4: unknown Transaction Types become Excluded, never Sale."""

    def test_unknown_rows_excluded(self):
        rows = [
            kdp_row(),
            kdp_row(**{"Royalty Date": "2026-09-18", "ASIN/ISBN": "B0FAKE0002", "Title": " Weekly Planner 2027 ",
                       "Transaction Type": "Standard", "Net Units Sold": "4",
                       "Avg. Offer Price without tax": "3.99", "Royalty": "9.70", "Currency": "GBP"}),
            kdp_row(**{"Royalty Date": "2026-09-20", "Transaction Type": "KENP Read",
                       "Net Units Sold": "120", "Royalty": "5.00"}),
            kdp_row(),
            kdp_row(**{"Royalty Date": "n/a", "Transaction Type": "Free Promotion",
                       "Net Units Sold": "7", "Avg. Offer Price without tax": "0.00", "Royalty": "0.00"}),
        ]
        out = kdp.parse(rows)
        self.assertEqual(len(out), 5)

        excluded = [x for x in out if isinstance(x, Excluded)]
        self.assertEqual(excluded, [
            Excluded(channel="kdp", day=date(2026, 9, 20), row_type="KENP Read", line=4),
            Excluded(channel="kdp", day=None, row_type="Free Promotion", line=6),
        ])
        self.assertIs(out[2], excluded[0])
        self.assertIs(out[4], excluded[1])

        sales = [x for x in out if isinstance(x, Sale)]
        self.assertEqual(len(sales), 3)
        self.assertTrue(all(s.channel == "kdp" for s in sales))
        self.assertEqual([(s.units, s.revenue, s.royalty, s.currency) for s in sales],
                         [(3, 2697, 612, "USD"), (4, 1596, 970, "GBP"), (3, 2697, 612, "USD")])
        self.assertEqual(sales[1].title, "Weekly Planner 2027")
        self.assertNotIn(120, [s.units for s in sales])
        self.assertNotIn(7, [s.units for s in sales])


class Refunded(unittest.TestCase):
    """WI-005 (CR-001): refunded KDP units ride on Sale.refunded, apart from units and amounts."""

    def test_refunded_per_sample_row(self):
        """WI-005 AC-1."""
        _, rows = read(KDP_FILE)
        sales = kdp.parse(rows)
        self.assertEqual([s.refunded for s in sales], [0, 0, -1, 0])
        self.assertEqual(sum(s.refunded for s in sales), -1)
        self.assertTrue(all(type(s.refunded) is int for s in sales))

    def test_required_holds_units_refunded(self):
        """WI-005 AC-3 (detection matrix: Detect.test_detection_matrix)."""
        self.assertIn("Units Refunded", kdp.REQUIRED)
        self.assertEqual(len(kdp.REQUIRED), 9)
        kdp_header, _ = read(KDP_FILE)
        etsy_header, _ = read(ETSY_FILE)
        shopify_header, _ = read(SHOPIFY_FILE)
        self.assertNotIn("Units Refunded", etsy_header)
        self.assertNotIn("Units Refunded", shopify_header)
        self.assertTrue(kdp.detect(kdp_header))
        self.assertFalse(kdp.detect(etsy_header))
        self.assertFalse(kdp.detect(shopify_header))

    def test_etsy_and_shopify_keep_default(self):
        """WI-005 AC-4."""
        _, etsy_rows = read(ETSY_FILE)
        _, shopify_rows = read(SHOPIFY_FILE)
        sales = etsy.parse(etsy_rows) + shopify.parse(shopify_rows)
        self.assertTrue(sales)
        self.assertTrue(all(s.refunded == 0 for s in sales))

    def test_convert_keeps_refunded(self):
        """WI-005 AC-5."""
        _, rows = read(KDP_FILE)
        rates = {("2026-09", "USD"): Decimal("1.25"), ("2026-09", "GBP"): Decimal("0.80")}
        out = convert(kdp.parse(rows), "2026-09", rates)
        self.assertEqual([s.refunded for s in out], [0, 0, -1, 0])
        self.assertEqual([s.revenue for s in out], [2158, 1698, 1995, 1796])
        self.assertEqual([s.royalty for s in out], [490, 386, 1213, 1027])
        self.assertTrue(all(s.currency == "EUR" for s in out))
        self.assertEqual(sum(s.units for s in out), 13)
        self.assertEqual(sum(s.revenue for s in out), 7647)
        self.assertEqual(sum(s.royalty for s in out), 3116)


if __name__ == "__main__":
    unittest.main()
