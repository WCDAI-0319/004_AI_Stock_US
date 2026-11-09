from datetime import date
from decimal import Decimal as D
import unittest

from tools.replay_sector_rotation_leaders import targets


class SectorTargetsTest(unittest.TestCase):
    def test_transfer_and_cash_change_the_same_sleeve(self):
        day = date(2017, 1, 3)
        rotation = {day: {"slots": {"XLK": {"target": "XLE"},
                                    "XLI": {"target": None},
                                    "XLU": {"target": "XLU"}}}}
        leaders = {day: {"XLU": {"leader": "DUK"}}}
        self.assertEqual(targets("C", day, rotation, leaders),
                         {"QQQ": D(".70"), "XLE": D(".10"), "XLU": D(".10")})
        self.assertEqual(targets("CASH", day, rotation, leaders),
                         {"QQQ": D(".70"), "XLU": D(".10")})
        self.assertEqual(targets("D", day, rotation, leaders),
                         {"QQQ": D(".70"), "XLE": D(".10"), "XLU": D(".05"), "DUK": D(".05")})

    def test_omission_replaces_direct_weight_with_same_etf(self):
        day = date(2017, 1, 3)
        leaders = {day: {"XLK": {"leader": "NVDA"}}}
        self.assertEqual(targets("B", day, {}, leaders, ("NVDA",)), targets("A", day, {}, leaders))
