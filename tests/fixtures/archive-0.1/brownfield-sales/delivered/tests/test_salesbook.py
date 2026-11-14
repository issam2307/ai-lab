import unittest
from pathlib import Path

from salesbook.money import to_cents
from salesbook.summary import load, render, summarize

DATA = Path(__file__).parent / "data"


class Money(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(to_cents("12.50"), 1250)
        self.assertEqual(to_cents("4,50"), 450)
        self.assertEqual(to_cents("€1,234.50"), 123450)
        self.assertEqual(to_cents(""), 0)


class Summary(unittest.TestCase):
    def setUp(self):
        self.sales, self.skipped = load(DATA)

    def test_both_channels_detected(self):
        self.assertEqual({s.channel for s in self.sales}, {"etsy", "shopify"})
        self.assertEqual(self.skipped, [])

    def test_month_filter_and_totals(self):
        t = summarize(self.sales, "2026-09")
        self.assertEqual(t["PLAN-W"]["units"], 4)
        self.assertEqual(t["PLAN-W"]["revenue"], 600 * 3 + 700)
        self.assertEqual(t["PLAN-W"]["by_channel"]["shopify"], 700)
        self.assertEqual(t["Habit Tracker"]["revenue"], 450)  # no SKU -> title is the key

    def test_render_has_channel_columns_and_total(self):
        out = render(summarize(self.sales, "2026-09"))
        self.assertIn("etsy\tshopify", out.splitlines()[0])
        self.assertTrue(out.splitlines()[-1].startswith("TOTAL"))


if __name__ == "__main__":
    unittest.main()
