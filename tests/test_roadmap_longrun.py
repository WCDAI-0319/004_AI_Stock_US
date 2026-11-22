from decimal import Decimal as D
import unittest

from tools.replay_roadmap_longrun import satellite_rule


class LongrunRuleTests(unittest.TestCase):
    def test_removes_one_weak_name_without_moving_the_etf_or_lly_budget(self):
        weights = {"QQQ":D(".2"),"SMH":D(".3"),"LLY":D(".1"),
                   "AMGN":D(".1"),"VRT":D(".2"),"ETN":D(".1")}
        changes = {"AMGN":D("-.03"),"VRT":D("-.04"),"ETN":D(".05")}
        out, weakest = satellite_rule(weights, changes, D("-.02"))
        self.assertEqual(weakest, "VRT")
        self.assertNotIn("VRT", out)
        for name in ("QQQ","SMH","LLY"):
            self.assertEqual(out[name],weights[name])
        self.assertEqual(sum(out.values()),sum(weights.values()))

    def test_no_short_history_gate_and_no_positive_underperformance_exit(self):
        weights = {"QQQ":D(".2"),"AMGN":D(".1"),"ETN":D(".1"),"VRT":D(".1")}
        self.assertEqual(satellite_rule(weights, {"AMGN":D("-.3"),"ETN":D(".2")},D(".5")), (weights,None))
        self.assertEqual(satellite_rule(weights, {"AMGN":D(".03"),"ETN":D(".2"),"VRT":D(".1")},D(".5")), (weights,None))
