import io
import unittest
from datetime import date

from tools.check_etf_slice import check_rows


class SliceTests(unittest.TestCase):
    def test_complete_slice(self):
        bars = io.StringIO("date,symbol,open,high,low,close,volume\n"
                           "2025-09-19,QQQ,11,13,10,12,300\n"
                           "2025-09-19,SPY,21,22,20,21,400\n")
        self.assertEqual(check_rows(bars, {date(2025, 9, 19)}), 2)

    def test_rejects_invalid_price_duplicates_gaps_and_2026(self):
        header = "date,symbol,open,high,low,close,volume\n"
        qqq = "2025-09-19,QQQ,11,13,10,12,300\n"
        spy = "2025-09-19,SPY,21,22,20,21,400\n"
        for bars in (qqq, qqq + spy + qqq, qqq.replace(",13,", ",10,") + spy,
                     qqq.replace("2025-", "2026-") + spy):
            with self.subTest(bars=bars), self.assertRaises(ValueError):
                check_rows(io.StringIO(header + bars), {date(2025, 9, 19)})
