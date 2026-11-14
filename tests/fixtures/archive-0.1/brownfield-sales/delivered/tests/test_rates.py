import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from salesbook.model import Excluded, Sale
from salesbook.money import to_eur_cents
from salesbook.rates import MissingRates, convert, load_rates

VALID = "month,currency,units_per_eur\n2026-09,USD,1.25\n 2026-09 , GBP , 0.80 \n"


class NewShapes(unittest.TestCase):
    """AC-1: the 7-field positional Sale keeps working; new fields default; Excluded exists."""

    def test_sale_defaults(self):
        s = Sale("etsy", "1001", date(2026, 9, 3), "PLAN-W", "Weekly Planner", 2, 1200)
        self.assertEqual(s.currency, "EUR")
        self.assertIsNone(s.royalty)

    def test_excluded_source_default(self):
        e = Excluded("kdp", date(2026, 9, 3), "Free - Promotion", 5)
        self.assertEqual((e.channel, e.day, e.row_type, e.line, e.source),
                         ("kdp", date(2026, 9, 3), "Free - Promotion", 5, ""))
        self.assertIsNone(Excluded("kdp", None, "x", 2).day)


class ToEurCents(unittest.TestCase):
    """AC-2 / NFR-001: one ROUND_HALF_UP per amount."""

    def test_half_up(self):
        self.assertEqual(to_eur_cents(970, Decimal("0.80")), 1213)  # 1212.5

    def test_rounds_to_nearest(self):
        self.assertEqual(to_eur_cents(612, Decimal("1.25")), 490)  # 489.6

    def test_returns_int(self):
        self.assertIs(type(to_eur_cents(1596, Decimal("0.80"))), int)


class LoadRates(unittest.TestCase):
    """AC-3 / R-005: rates.csv read with Decimal, malformed files name the physical line."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, text):
        path = self.dir / "rates.csv"
        path.write_text(text, encoding="utf-8")
        return path

    def test_valid_file(self):
        rates = load_rates(self.write(VALID))
        self.assertEqual(rates, {("2026-09", "USD"): Decimal("1.25"), ("2026-09", "GBP"): Decimal("0.80")})
        self.assertTrue(all(type(r) is Decimal for r in rates.values()))

    def test_bom_and_crlf(self):
        path = self.dir / "rates.csv"
        path.write_bytes(b"\xef\xbb\xbf" + VALID.replace("\n", "\r\n").encode("utf-8"))
        self.assertEqual(len(load_rates(path)), 2)

    def test_missing_file_is_empty(self):
        self.assertEqual(load_rates(self.dir / "rates.csv"), {})

    def assertBad(self, text, prefix):
        with self.assertRaises(ValueError) as cm:
            load_rates(self.write(text))
        self.assertTrue(str(cm.exception).startswith(prefix), str(cm.exception))

    def test_wrong_header(self):
        self.assertBad("month,currency,eur_per_unit\n2026-09,USD,1.25\n", "rates.csv line 1:")

    def test_empty_file(self):
        self.assertBad("", "rates.csv line 1:")

    def test_bad_month(self):
        self.assertBad("month,currency,units_per_eur\n2026-9,USD,1.25\n", "rates.csv line 2:")

    def test_zero_rate(self):
        self.assertBad("month,currency,units_per_eur\n2026-09,USD,0\n", "rates.csv line 2:")

    def test_negative_rate(self):
        self.assertBad("month,currency,units_per_eur\n2026-09,USD,-1.1\n", "rates.csv line 2:")

    def test_not_a_number(self):
        self.assertBad("month,currency,units_per_eur\n2026-09,USD,abc\n", "rates.csv line 2:")

    def test_duplicate_names_later_line(self):
        self.assertBad(VALID + "2026-09,USD,1.30\n", "rates.csv line 4:")

    def test_wrong_cell_count(self):
        self.assertBad("month,currency,units_per_eur\n2026-09,USD\n", "rates.csv line 2:")


def sale(day, currency, revenue, royalty=None, sku="B0", channel="kdp"):
    return Sale(channel, "", day, sku, "Book", 1, revenue, currency, royalty)


class Convert(unittest.TestCase):
    """AC-4 / R-003, R-004: month filter, EUR identity, per-sale conversion."""

    RATES = {("2026-09", "USD"): Decimal("1.25"), ("2026-09", "GBP"): Decimal("0.80")}

    def test_converts_one_month(self):
        eur_etsy = Sale("etsy", "1001", date(2026, 9, 3), "PLAN-W", "Weekly Planner", 2, 1200)
        eur_kdp = sale(date(2026, 9, 5), "EUR", 999, 350, sku="B1")
        usd = sale(date(2026, 9, 10), "USD", 2697, 612, sku="B2")
        gbp = sale(date(2026, 9, 12), "GBP", 1596, 970, sku="B3")
        august = sale(date(2026, 8, 31), "USD", 500, 100, sku="B4")

        out = convert([eur_etsy, august, eur_kdp, usd, gbp], "2026-09", self.RATES)

        self.assertEqual([s.sku for s in out], ["PLAN-W", "B1", "B2", "B3"])
        self.assertIs(out[0], eur_etsy)
        self.assertIs(out[1], eur_kdp)
        self.assertEqual((out[2].revenue, out[2].royalty, out[2].currency), (2158, 490, "EUR"))
        self.assertEqual((out[3].revenue, out[3].royalty, out[3].currency), (1995, 1213, "EUR"))
        self.assertEqual(out[2].units, usd.units)
        self.assertEqual((usd.revenue, usd.currency), (2697, "USD"))  # input untouched (frozen)

    def test_out_of_month_needs_no_rate(self):
        august = sale(date(2026, 8, 31), "USD", 500)
        self.assertEqual(convert([august], "2026-09", {}), [])

    def test_royalty_none_stays_none(self):
        out = convert([sale(date(2026, 9, 1), "USD", 2697)], "2026-09", self.RATES)
        self.assertIsNone(out[0].royalty)
        self.assertEqual(out[0].revenue, 2158)


class Missing(unittest.TestCase):
    """AC-5 / R-006: every missing currency collected, raised once."""

    def test_raised_once_with_all_currencies(self):
        sales = [
            sale(date(2026, 9, 1), "USD", 100),
            sale(date(2026, 9, 2), "GBP", 100),
            sale(date(2026, 9, 3), "USD", 200),
            sale(date(2026, 9, 4), "EUR", 300),
        ]
        with self.assertRaises(MissingRates) as cm:
            convert(sales, "2026-09", {})
        self.assertEqual(cm.exception.month, "2026-09")
        self.assertEqual(cm.exception.currencies, ["USD", "GBP"])
        self.assertEqual(str(cm.exception), "missing rate for USD, GBP in 2026-09 (rates.csv)")

    def test_rate_for_other_month_does_not_count(self):
        with self.assertRaises(MissingRates) as cm:
            convert([sale(date(2026, 9, 1), "USD", 100)], "2026-09", {("2026-08", "USD"): Decimal("1.1")})
        self.assertEqual(cm.exception.currencies, ["USD"])


if __name__ == "__main__":
    unittest.main()
