import unittest
from decimal import Decimal as D

from tools.replay_sector_core_position import transition, triangle_mix, core_weights


class SectorCoreTests(unittest.TestCase):
    def test_triangular_mix_can_fit_exactly_or_clip_to_side(self):
        cases=((1,0),(2,0),(1,1))
        self.assertAlmostEqual(triangle_mix(cases,(1.3,.2))["distance"],0.0)
        side=triangle_mix(cases,(.5,.4))
        self.assertAlmostEqual(side["distance"],.5)
        self.assertAlmostEqual(side["weights"][1],0.0)
        self.assertAlmostEqual(sum(side["weights"]),1.0)

    def test_hysteresis_and_missing_risk(self):
        self.assertTrue(transition(False,(-.1,-.1,-.1),.61))
        self.assertTrue(transition(True,(-.1,-.1,-.1),.58))
        self.assertFalse(transition(True,(.01,-.1,-.1),.58))
        self.assertFalse(transition(True,(-.1,-.1,-.1),.55))
        self.assertTrue(transition(True,(.01,-.1,-.1),None))
        self.assertFalse(transition(False,(-.1,-.1,-.1),.59))

    def test_core_weights_reallocate_without_touching_stocks(self):
        w=core_weights({"QQQ":D(".485"),"SMH":D(".485"),"LLY":D(".03")},D(".35"))
        self.assertEqual(w,{"QQQ":D(".6305"),"SMH":D(".3395"),"LLY":D(".03")})
