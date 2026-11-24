from datetime import date, timedelta
from decimal import Decimal as D
import unittest

from tools.replay_roadmap_risk_feasibility import review_days, risk_budget, available_weights


class RoadmapRiskFeasibilityTests(unittest.TestCase):
    def test_clock_includes_holiday_open_and_composition_changes(self):
        first = date(2021, 5, 28)
        dates = [first, first + timedelta(days=4), first + timedelta(days=5),
                 first + timedelta(days=7), first + timedelta(days=10)]
        weights = {"2021-05-28": {"SPY": D(1)}, "2021-06-02": {"QQQ": D(1)}}
        self.assertEqual(review_days(dates, (weights,), "weekly"), tuple(dates[i] for i in (0, 1, 2, 4)))
        self.assertEqual(review_days(dates, (weights,), "monthly"), tuple(dates[i] for i in (0, 1, 2)))
        self.assertEqual(available_weights(weights, dates[1]), weights["2021-05-28"])

    def test_sizing_is_common_long_only_and_reacts_to_faster_risk(self):
        slow = {"SPY": D(".13"), "CAP": D(".24")}
        fast = {"SPY": D(".41"), "CAP": D(".32")}
        risk, common, allocation = risk_budget(slow, fast)
        self.assertEqual(risk, {"SPY": D(".41"), "CAP": D(".32")})
        self.assertEqual(common, D(".20"))
        for key in risk:
            self.assertLessEqual(allocation[key], D(1))
            self.assertAlmostEqual(risk[key] * allocation[key], common, places=24)
