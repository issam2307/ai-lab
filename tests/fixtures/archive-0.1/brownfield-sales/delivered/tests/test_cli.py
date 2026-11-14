"""WI-004: the CLI wires rates, conversion and the Q-007 fail policy; failures exit 1 on stderr only."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from salesbook.__main__ import main
from test_kdp_summary import GOLDEN_030  # shared constant only, never a TestCase

HERE = Path(__file__).parent
DATA = HERE / "data"
KDP = HERE / "data_kdp"
CASES = HERE / "data_kdp_cases"
KDP_NAME = "kdp-royalties-2026-09.csv"

# WI-003 AC-3: the 4 lines for tests/data_kdp with the test rates (M-01: 13 units, 76.47, 31.16)
KDP_SEPT = "\n".join([
    "sku\ttitle\tunits\trevenue\tkdp\trefunded units\troyalty (not in revenue)",
    "B0FAKE0001\tCalm Kids Coloring Book\t5\t38.56\t38.56\t0\t8.76",
    "B0FAKE0002\tWeekly Planner 2027\t8\t37.91\t37.91\t-1\t22.40",
    "TOTAL\t\t13\t76.47\t\t-1\t31.16",
])

# The two EUR rows of unknown-type/ alone (its KENP Read row moved out of the month)
EUR_ONLY_SEPT = "\n".join([
    "sku\ttitle\tunits\trevenue\tkdp\trefunded units\troyalty (not in revenue)",
    "B0FAKE0002\tWeekly Planner 2027\t4\t17.96\t17.96\t0\t10.27",
    "B0FAKE0001\tCalm Kids Coloring Book\t2\t16.98\t16.98\t0\t3.86",
    "TOTAL\t\t6\t34.94\t\t0\t14.13",
])


def run(folder, month="2026-09"):
    """-> (return code, stdout, stderr) of `summary --month <month> <folder>`."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(["summary", "--month", month, str(folder)])
    return code, out.getvalue(), err.getvalue()


class TempFolder(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def write(self, name, text):
        with open(self.dir / name, "w", newline="", encoding="utf-8") as fh:
            fh.write(text)


class KdpMonth(unittest.TestCase):
    # AC-1
    def test_kdp_month_end_to_end_twice(self):
        first = run(KDP)
        second = run(KDP)
        self.assertEqual(first, (0, KDP_SEPT + "\n", ""))
        self.assertEqual(second, first)


class MissingRate(unittest.TestCase):
    # AC-2
    def test_missing_gbp_rate_fails_cleanly(self):
        code, out, err = run(CASES / "missing-gbp")
        self.assertEqual(code, 1)
        self.assertEqual(err, "missing rate for GBP in 2026-09 (rates.csv)\n")
        self.assertEqual(out, "")


class UnknownRow(TempFolder):
    # AC-3, first case
    def test_in_month_unknown_row_fails_the_run(self):
        code, out, err = run(CASES / "unknown-type")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(len(err.splitlines()), 1)
        for part in ("KENP Read", KDP_NAME, "line 4"):
            self.assertIn(part, err)
        self.assertEqual(err, f'unknown KDP row type "KENP Read" in {KDP_NAME} line 4\n')

    # AC-3, second case: only EUR rows, so no rates.csv is needed
    def test_unknown_row_outside_the_month_is_ignored(self):
        text = (CASES / "unknown-type" / KDP_NAME).read_text(encoding="utf-8")
        self.assertEqual(text.count("2026-09-20,"), 1)
        self.write(KDP_NAME, text.replace("2026-09-20,", "2026-10-02,"))
        self.assertEqual(run(self.dir), (0, EUR_ONLY_SEPT + "\n", ""))

    # ADR-0003: an unparsable date counts as inside the month
    def test_unknown_row_without_date_counts_as_in_month(self):
        text = (CASES / "unknown-type" / KDP_NAME).read_text(encoding="utf-8")
        self.write(KDP_NAME, text.replace("2026-09-20,", "not-a-date,"))
        code, out, err = run(self.dir)
        self.assertEqual((code, out), (1, ""))
        self.assertEqual(err, f'unknown KDP row type "KENP Read" in {KDP_NAME} line 4\n')


class MalformedRates(TempFolder):
    # AC-4
    def test_zero_rate_on_line_2_fails_cleanly(self):
        self.write("rates.csv", "month,currency,units_per_eur\n2026-09,USD,0\n")
        code, out, err = run(self.dir)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(len(err.splitlines()), 1)
        self.assertIn("line 2", err)


class ExistingInvocation(unittest.TestCase):
    # AC-5
    def test_etsy_shopify_month_prints_030_golden(self):
        self.assertFalse((DATA / "rates.csv").exists())
        self.assertEqual(run(DATA), (0, GOLDEN_030 + "\n", ""))


if __name__ == "__main__":
    unittest.main()
