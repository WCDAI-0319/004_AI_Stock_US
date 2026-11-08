import unittest
from unittest.mock import patch
from datetime import date
from decimal import Decimal as D

from tools.replay_second_pit import START, eligible_proxy, make_weights, observed_financial, quarter_dates


class SecondPITTest(unittest.TestCase):
    def test_conflicting_ticker_never_enters_proxy_panel(self):
        row = {"identity": {"ticker": "IR"}, "quote": {"missing_reason": "HISTORICAL_TICKER_CIK_CHANGED"}}
        self.assertFalse(eligible_proxy(row, {"IR"}, {"IR": {START: 1}}, (START,)))

    def test_missing_session_blocks_proxy_panel(self):
        row = {"identity": {"ticker": "A"}, "quote": {"missing_reason": None}}
        self.assertFalse(eligible_proxy(row, {"A"}, {"A": {START: 1}}, (START, date(2020, 2, 3))))
        self.assertTrue(eligible_proxy(row, {"A"}, {"A": {START: 1}}, (START,)))

    def test_quarter_clock_and_2026_fence(self):
        days = (START, date(2020, 2, 3), date(2020, 4, 1))
        self.assertEqual(quarter_dates(days), [START, date(2020, 4, 1)])
        with self.assertRaises(ValueError):
            quarter_dates(days + (date(2026, 1, 2),))

    def test_unpriced_winner_and_equal_fallback(self):
        pool = {"XLK": ["A"], "XLI": ["B"], "XLU": ["C"]}
        data = {"A": {"status": "ELIGIBLE", "growth": D(1), "margin": D(1)},
                "X": {"status": "ELIGIBLE", "growth": D(2), "margin": D(2)}}
        missing = {"XLK": ["X"], "XLI": [], "XLU": []}
        quality, diagnostics = make_weights("quality_missing_price_etf", pool, missing, data)
        self.assertEqual(quality["XLK"], D(".10"))
        self.assertEqual(diagnostics["XLK"], "X")
        equal, _ = make_weights("equal_missing_etf", pool, missing, data)
        self.assertEqual(equal["XLK"], D(".05"))
        self.assertEqual(sum(equal.values()), D(1))

    def test_rank_has_no_missing_value_imputation(self):
        pool = {"XLK": ["A"], "XLI": ["B"], "XLU": ["C"]}
        quality, _ = make_weights("quality", pool, {k: [] for k in pool}, {"A": None})
        self.assertEqual(quality, {"SPY": D(".70"), "XLK": D(".10"), "XLI": D(".10"), "XLU": D(".10")})

    def test_post_merger_financial_cannot_rank_old_ticker(self):
        records = {"UTX": {"source": "old"}}
        with patch("tools.replay_second_pit.select_financial", return_value="observed") as select:
            self.assertEqual(observed_financial("UTX", records, date(2020, 4, 1)), "observed")
            self.assertIsNone(observed_financial("UTX", records, date(2020, 4, 3)))
            select.assert_called_once()
