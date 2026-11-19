import unittest
from datetime import date, timedelta
from decimal import Decimal as D

from tools.replay_portfolio_risk_cycle import make_scaled_policy, risk_path, worst_window
from tools.replay_fixed_approved import HISTORICAL


class PortfolioRiskCycleTests(unittest.TestCase):
    def test_confirmed_reentry_resets_on_interruption(self):
        start = date(2022, 1, 3)
        days = [start + timedelta(days=i) for i in range(9)]
        signals = dict(zip(days, (True, False, True, True, False, True, True, True, True)))
        result = risk_path(signals, D(".5"), 3)
        self.assertEqual([r["scale"] for r in result.values()], list(map(D, (1,.5,.5,.5,.5,.5,.5,1,1))))
        self.assertEqual(result[days[7]]["streak"], 3)

    def test_signal_changes_scale_on_a_non_monthly_day(self):
        start = date(2022, 1, 3)
        next_day = start + timedelta(days=1)
        path = risk_path({start: True, next_day: False}, D(".75"), 1)
        policy = make_scaled_policy(lambda day: path[day]["scale"])
        _, _, before, _ = policy(start, {"inverse_vol": dict.fromkeys(HISTORICAL, D(1))}, (), {}, True)
        _, _, after, _ = policy(next_day, {}, (), {}, False)
        for name in HISTORICAL:
            self.assertEqual(after[name], before[name] * D(".75"))

    def test_worst_window_uses_completed_valuation_marks(self):
        start = date(2022, 1, 3)
        days = [start + timedelta(days=i) for i in range(4)]
        nav = dict(zip(days, map(D, (100, 80, 90, 110))))
        result = worst_window(nav, 2)
        self.assertEqual((result["start"], result["end"], result["return"]), (days[0], days[2], D("-.1")))
