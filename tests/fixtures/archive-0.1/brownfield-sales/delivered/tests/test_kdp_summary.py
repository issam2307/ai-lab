"""WI-003: KDP sales in the summary, refunded units and royalty columns (CR-001), 0.3.0 golden output."""
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from salesbook.model import Excluded, Sale
from salesbook.rates import convert, load_rates
from salesbook.summary import UnknownRows, load, render, summarize

HERE = Path(__file__).parent
DATA = HERE / "data"
KDP = HERE / "data_kdp"
KDP_NAME = "kdp-royalties-2026-09.csv"

# stdout of `python3 -m salesbook summary --month 2026-09 tests/data` at tag v0.3.0, without the final "\n"
GOLDEN_030 = "\n".join([
    "sku\ttitle\tunits\trevenue\tetsy\tshopify",
    "BUDGET\tBudget Sheet\t3\t3703.50\t0.00\t3703.50",
    "PLAN-W\tWeekly Planner PDF\t4\t25.00\t18.00\t7.00",
    "Habit Tracker\tHabit Tracker\t1\t4.50\t4.50\t0.00",
    "TOTAL\t\t8\t3733.00",
])

KENP_ROW = "2026-09-28,Weekly Planner 2027,P. Nest,B0FAKE0002,Amazon.de,70%,KENP Read,0,0,0,0.00,0.00,1.23,EUR\n"


def kdp_summary():
    lst = []
    sales, _ = load(KDP, excluded=lst)
    return summarize(convert(sales, "2026-09", load_rates(KDP / "rates.csv")), "2026-09")


class LoadKdp(unittest.TestCase):
    # AC-1
    def test_kdp_folder_loads_cleanly(self):
        lst = []
        sales, skipped = load(KDP, excluded=lst)
        self.assertEqual(len(sales), 4)
        self.assertEqual({s.channel for s in sales}, {"kdp"})
        self.assertEqual(skipped, [])
        self.assertEqual(lst, [])
        self.assertNotIn("rates.csv", skipped)
        self.assertNotIn("rates.csv", [e.source for e in lst])

    def test_load_without_list_returns_pair_when_nothing_excluded(self):
        sales, skipped = load(DATA)
        self.assertEqual({s.channel for s in sales}, {"etsy", "shopify"})
        self.assertEqual(skipped, [])


class SummarizeKdp(unittest.TestCase):
    # AC-2
    def test_m01_totals_in_eur(self):
        t = kdp_summary()
        self.assertEqual(sum(r["units"] for r in t.values()), 13)
        self.assertEqual(sum(r["revenue"] for r in t.values()), 7647)
        self.assertEqual(sum(r["royalty"] for r in t.values()), 3116)
        self.assertEqual(sum(r["refunded"] for r in t.values()), -1)

    def test_per_product_values(self):
        t = kdp_summary()
        self.assertEqual(set(t), {"B0FAKE0001", "B0FAKE0002"})
        expected = {
            "B0FAKE0001": (5, 3856, 876, 0),
            "B0FAKE0002": (8, 3791, 2240, -1),
        }
        for sku, (units, revenue, royalty, refunded) in expected.items():
            r = t[sku]
            self.assertEqual((r["units"], r["revenue"], r["royalty"], r["refunded"]),
                             (units, revenue, royalty, refunded), sku)
            self.assertEqual(dict(r["by_channel"]), {"kdp": revenue}, sku)


def mixed_summary():
    sales = [
        Sale("etsy", "1", date(2026, 9, 3), "PLAN-W", "Weekly Planner", 2, 1200),
        Sale("kdp", "", date(2026, 9, 25), "B0FAKE0002", "Weekly Planner 2027", 4, 1796,
             currency="EUR", royalty=1027, refunded=-1),
    ]
    return summarize(sales, "2026-09")


class RenderKdp(unittest.TestCase):
    # AC-3
    def test_refunded_and_royalty_columns(self):
        expected = "\n".join([
            "sku\ttitle\tunits\trevenue\tkdp\trefunded units\troyalty (not in revenue)",
            "B0FAKE0001\tCalm Kids Coloring Book\t5\t38.56\t38.56\t0\t8.76",
            "B0FAKE0002\tWeekly Planner 2027\t8\t37.91\t37.91\t-1\t22.40",
            "TOTAL\t\t13\t76.47\t\t-1\t31.16",
        ])
        self.assertEqual(render(kdp_summary()), expected)

    def test_mixed_month_non_kdp_row_has_zero_refunded_and_empty_royalty(self):
        lines = render(mixed_summary()).split("\n")
        plan_w = next(line for line in lines if line.startswith("PLAN-W\t"))
        self.assertEqual(plan_w.split("\t"),
                         ["PLAN-W", "Weekly Planner", "2", "12.00", "12.00", "0.00", "0", ""])


class Golden030(unittest.TestCase):
    # AC-4
    def test_etsy_shopify_month_byte_identical(self):
        out = render(summarize(load(DATA)[0], "2026-09"))
        self.assertEqual(out, GOLDEN_030)
        self.assertNotIn("royalty", out)
        self.assertNotIn("refunded", out)


class NoSilentDropOrMixing(unittest.TestCase):
    # AC-5
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        target = self.dir / KDP_NAME
        shutil.copyfile(KDP / KDP_NAME, target)
        with open(target, "a", newline="", encoding="utf-8") as fh:
            fh.write(KENP_ROW)

    def test_load_without_list_raises(self):
        with self.assertRaises(UnknownRows) as cm:
            load(self.dir)
        self.assertEqual(len(cm.exception.records), 1)
        msg = str(cm.exception)
        for part in ("KENP Read", KDP_NAME, "line 6"):
            self.assertIn(part, msg)

    def test_load_with_list_sets_aside_excluded(self):
        lst = []
        sales, skipped = load(self.dir, excluded=lst)
        self.assertEqual(len(sales), 4)
        self.assertEqual(skipped, [])
        self.assertEqual(len(lst), 1)
        self.assertIsInstance(lst[0], Excluded)
        self.assertEqual(lst[0].source, KDP_NAME)
        self.assertEqual(lst[0].line, 6)
        self.assertEqual(lst[0].row_type, "KENP Read")

    def test_summarize_rejects_unconverted_sales(self):
        unconverted, _ = load(KDP, excluded=[])
        with self.assertRaises(ValueError) as cm:
            summarize(unconverted, "2026-09")
        self.assertRegex(str(cm.exception), r"USD|GBP")


if __name__ == "__main__":
    unittest.main()
