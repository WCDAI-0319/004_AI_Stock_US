from decimal import Decimal as D
from types import SimpleNamespace
import unittest

from tools.replay_simple_etf_core import LOOKBACK, absolute_qualification, annual_units, same_risk_qualification


class SimpleEtfCoreTests(unittest.TestCase):
    def test_annual_input_excludes_the_decision_open_and_close(self):
        closes = [SimpleNamespace(close=D(100+i%3)) for i in range(LOOKBACK+2)]
        plan = {"SAMPLE": {"QQQ": D(1)}}
        i = LOOKBACK+1
        before = annual_units({"QQQ": closes}, i, plan)
        closes[-1] = SimpleNamespace(close=D("1000000"))
        self.assertEqual(before, annual_units({"QQQ": closes}, i, plan))
        with self.assertRaisesRegex(ValueError, "warmup"):
            annual_units({"QQQ": closes}, i-1, plan)

    def test_risk_mismatch_and_equal_returns_do_not_qualify(self):
        def m(c, v):
            return {"cagr": c, "volatility": v, "mdd": "-0.2", "end_nav": "100000"}
        good = m(".20", ".19")
        self.assertTrue(same_risk_qualification(good, {"QQQ":m(".19",".18")})["pass"])
        self.assertFalse(same_risk_qualification(good, {"QQQ":m(".19",".179")})["pass"])
        self.assertFalse(same_risk_qualification(good, {"QQQ":m(".20",".19")})["pass"])
        self.assertTrue(absolute_qualification(good, {"QQQ":m(".19",".26")})["pass"])
        self.assertFalse(absolute_qualification(m(".30",".26"), {"QQQ":m(".19",".26")})["pass"])
