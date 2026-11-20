import unittest
from decimal import Decimal as D

from tools.replay_etf_core_stock_sleeve import sleeve_weights, condition_passes

class EtfCoreSleeveTests(unittest.TestCase):
    def test_unavailable_and_excluded_slots_flow_to_etfs(self):
        a=sleeve_weights(("LLY","ETN","BNTX"))
        self.assertEqual(a["QQQ"],D(".455"))
        self.assertEqual(sum(a.values()),D(1))
        b=sleeve_weights(("LLY","ETN","BNTX"), exclude_lly=True)
        self.assertNotIn("LLY",b)
        self.assertEqual(b["QQQ"],D(".47"))
        self.assertEqual(b["SMH"],D(".47"))
        self.assertEqual(b["ETN"],D(".03"))

    def test_gate_requires_strictly_positive_and_strictly_beating_core(self):
        self.assertTrue(condition_passes(D(".10"),D(".04")))
        self.assertFalse(condition_passes(D(".04"),D(".04")))
        self.assertFalse(condition_passes(D("-.01"),D("-.03")))
        self.assertFalse(condition_passes(D(0),D("-.03")))
