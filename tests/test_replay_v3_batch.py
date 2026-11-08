from datetime import date
from decimal import Decimal as D
from types import SimpleNamespace
import unittest

from tools.replay_v3_batch import diversified, shallow_path, validate_sessions


class V3BatchTest(unittest.TestCase):
    def test_quality_weights_use_only_observable_positive_fcf(self):
        weights = diversified("quality", {"XLK": ["A", "B", "C"], "XLI": ["X"], "XLU": ["Y"]}, {
            "A": {"status": "ELIGIBLE"}, "B": {"status": "ELIGIBLE"}, "X": {"status": "NONPOSITIVE_FCF"},
        })
        self.assertEqual(weights, {"SPY": D(".70"), "A": D(".05"), "B": D(".05"),
                                   "XLI": D(".10"), "XLU": D(".10")})

    def test_shallow_risk_uses_previous_close_and_restores(self):
        days = tuple(date.fromordinal(date(2020, 1, 1).toordinal() + i) for i in range(66))
        bars = [SimpleNamespace(close=D(100)) for _ in days]
        bars[62].close = D(88)
        bars[63].close = D(94)
        bars[64].close = D(99)
        risks = {days[63]: (False, 6, 0, None, None),
                 days[64]: (False, 2, 5, None, None),
                 days[65]: (False, 0, 6, None, None)}
        path = shallow_path(days, bars, risks)
        self.assertEqual([path[day][0] for day in days[-3:]], [D(".75"), D(".875"), D(1)])
        bars[65].close = D(1)
        self.assertEqual(shallow_path(days, bars, risks), path)

    def test_historical_date_guard(self):
        with self.assertRaises(ValueError):
            validate_sessions([date(2016, 1, 4), date(2026, 1, 2)])
