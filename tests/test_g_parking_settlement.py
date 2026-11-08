from datetime import date,timedelta
from decimal import Decimal as D
import unittest

from tools.replay_fubon_buying_power import BrokerExecution


class ParkingSettlementTest(unittest.TestCase):
    def setUp(self):
        start = date(2025, 1, 6)
        self.days = [start + timedelta(days=i) for i in range(32) if (start + timedelta(days=i)).weekday() < 5]
        self.engine = BrokerExecution(self.days, self.days, "B_PHASE", settled_only_asset="BIL")
        self.book = self.engine.book
        self.marks = {"QQQ": D(100), "BIL": D(100)}

    def trade(self, weights):
        return self.engine.rebalance(weights, set(), self.marks, [D(0), D(0)], 0, priority=False, retry=False)

    def test_stocks_to_bond_and_back_require_posted_cash(self):
        days = self.days
        self.book.advance(days[0])
        self.trade({"QQQ": D(1)})
        self.book.advance(days[1])
        fills, skipped = self.trade({"QQQ": D(".75"), "BIL": D(".25")})
        self.assertEqual([x["ticker"] for x in fills], ["QQQ"])
        self.assertEqual(skipped["BIL"], "INSUFFICIENT_SETTLED_CASH")
        self.book.advance(days[2])
        self.assertFalse(self.trade({"BIL": D(".25")})[0])
        self.book.advance(days[3])
        self.assertEqual(self.trade({"BIL": D(".25")})[0][0]["ticker"], "BIL")
        self.book.advance(days[4])
        fills, skipped = self.trade({"QQQ": D(1), "BIL": D(0)})
        self.assertEqual([x["ticker"] for x in fills], ["BIL"])
        self.assertEqual(skipped["QQQ"], "INSUFFICIENT_SETTLED_CASH")
        self.book.advance(days[5])
        self.assertFalse(self.trade({"QQQ": D(1)})[0])
        self.book.advance(days[6])
        self.assertEqual(self.trade({"QQQ": D(1)})[0][0]["ticker"], "QQQ")
        self.assertTrue(all(not row["matched"] for row in self.book.journal))


if __name__ == "__main__":
    unittest.main()
