import unittest
from datetime import date
from decimal import Decimal as D

from tools.replay_core_etf_risk_parity import matched_budget, rolling_months


class CoreEtfRiskParityTests(unittest.TestCase):
    def test_shared_budget_caps_and_always_preserves_no_leverage(self):
        risk = {"large": .40, "smaller": .16}
        target, allocations = matched_budget(risk)
        self.assertEqual(target, D(".16"))
        self.assertEqual(allocations, {"large": D(".4"), "smaller": D(1)})
        target, _ = matched_budget({"a": .45, "b": .35})
        self.assertEqual(target, D(".20"))

    def test_rolling_uses_full_months_and_opening_capital(self):
        nav = {date(2017, month, 25): D(100000) + 1000*month for month in range(1,13)}
        nav[date(2018,1,25)] = D(114000)
        rows = rolling_months(nav, 12)
        self.assertEqual(list(rows), ["2017-12","2018-01"])
        self.assertEqual(rows["2017-12"], D(".12"))
        self.assertEqual(rows["2018-01"], D(114000)/D(101000)-1)
