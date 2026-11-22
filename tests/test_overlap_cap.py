from decimal import Decimal as D
import unittest

from tools.replay_overlap_cap import restrict_group


class OverlapCapTests(unittest.TestCase):
    def test_cap_shifts_only_equity_between_existing_names(self):
        starting = {s:D(v) for s,v in {"QQQ":".2","SMH":".4","LLY":".1","AMGN":".1"}.items()}
        targets, shifted = restrict_group(starting)
        self.assertEqual(shifted, D(".36"))
        self.assertEqual(targets, {s:D(v) for s,v in {"QQQ":".08","SMH":".16","LLY":".1","AMGN":".46"}.items()})
        self.assertEqual(sum(starting.values()), sum(targets.values()))

    def test_all_etf_or_unbound_does_not_move_to_cash_or_add_tickers(self):
        for initial in ({"QQQ":D(".2"),"SMH":D(".5")}, {"QQQ":D(".1"),"SMH":D(".2"),"AMGN":D(".7")}):
            self.assertEqual(restrict_group(initial), (initial,D(0)))
