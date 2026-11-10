from datetime import date
from decimal import Decimal as D
import unittest

from tools.replay_pit_return_discovery import choose, observed


class PITReturnDiscoveryTest(unittest.TestCase):
    def test_financial_clock_rejects_same_day_and_keeps_negative_fcf(self):
        day = date(2020,5,11)
        base = dict(filed=date(2020,5,8), status="NONPOSITIVE_FCF", growth=D(".1"), margin=D("-.2"))
        self.assertTrue(observed(base,day))
        self.assertFalse(observed({**base,"filed":day},day))
        self.assertFalse(observed({**base,"status":"MISSING_COMPARABLE"},day))

    def test_unknown_has_no_financial_score_and_momentum_coverage_is_matched(self):
        day = date(2020,5,11)
        f = lambda n: dict(filed=date(2020,5,8),status="ELIGIBLE",growth=D(n),margin=D(n))
        rank = {s:D(v) for s,v in zip("ABCD",(".80",".70",".60",".50"))}
        facts = {"B":f(".01"),"C":f(".3"),"D":f(".5")}
        groups = {"A":"X","B":"X","C":"X","D":"Y"}
        self.assertEqual(choose(rank,facts,groups,day,"price"),("A","B","D"))
        self.assertEqual(choose(rank,facts,groups,day,"matched"),("B","C","D"))
        self.assertEqual(choose(rank,facts,groups,day,"blend"),("B","C","D"))


if __name__ == "__main__":
    unittest.main()
