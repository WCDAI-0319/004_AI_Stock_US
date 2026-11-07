from datetime import date, timedelta
from decimal import Decimal
import unittest

from tools.evaluate_watchlist_timing import Bar, Scenario, Sleeve, features


class WatchlistTimingTests(unittest.TestCase):
    def test_current_and_future_prices_do_not_change_signal(self):
        def bar(price):
            return Bar(Decimal(price), Decimal(price), Decimal(1))

        sequence = [bar(100 + index) for index in range(132)]
        panel = {"QQQ": sequence[:], "X": sequence[:]}
        before = features(panel, ("X",))
        self.assertIsNone(before[126])
        self.assertEqual(before[127][-2:], (("X",), ("X",)))
        panel["QQQ"][129:] = [bar(10_000)] * 3
        panel["X"][129:] = [bar(1)] * 3
        after = features(panel, ("X",))
        self.assertEqual(before[:130], after[:130])
        self.assertNotEqual(before[130], after[130])

    def test_replacement_buys_wait_for_settlement(self):
        days = tuple(date(2025, 1, 6) + timedelta(days=i) for i in range(5))
        sleeve = Sleeve("satellite", Decimal(100), days)
        marks = {"X": Decimal(10), "Y": Decimal(20)}
        scenario = Scenario("test", "monthly", slippage_bps=0, commission=False)
        sleeve.ledger.advance(days[0])
        sleeve.rebalance({"X": Decimal(1)}, marks, scenario)
        sleeve.execute(marks, marks, days[0], scenario)
        sleeve.ledger.advance(days[1])
        sleeve.rebalance({"Y": Decimal(1)}, marks, scenario)
        sleeve.execute(marks, marks, days[1], scenario)
        self.assertEqual([row["action"] for row in sleeve.events], ["BUY", "EXIT"])
        self.assertEqual(sleeve.ledger.available, Decimal(0))
        sleeve.ledger.advance(days[2])
        sleeve.execute(marks, marks, days[2], scenario)
        self.assertEqual([row["action"] for row in sleeve.events], ["BUY", "EXIT", "BUY"])
        self.assertEqual(sleeve.ledger.positions["Y"], 5000)
        self.assertEqual(sleeve.ledger.nav({"Y": Decimal(".02")}), Decimal(100))

    def test_adverse_opening_gap_is_deferred(self):
        days = tuple(date(2025, 1, 6) + timedelta(days=i) for i in range(5))
        sleeve = Sleeve("satellite", Decimal(100), days)
        scenario = Scenario("test", "monthly", opening_gap_limit=Decimal(".01"))
        sleeve.ledger.advance(days[0])
        sleeve.rebalance({"X": Decimal(1)}, {"X": Decimal(110)}, scenario)
        sleeve.execute({"X": Decimal(110)}, {"X": Decimal(100)}, days[0], scenario)
        self.assertEqual(sleeve.events, [])
        self.assertEqual(sleeve.deferred_limit_attempts, 1)
        sleeve.ledger.advance(days[1])
        sleeve.execute({"X": Decimal(109)}, {"X": Decimal(110)}, days[1], scenario)
        self.assertEqual(sleeve.events[0]["action"], "BUY")


if __name__ == "__main__":
    unittest.main()
