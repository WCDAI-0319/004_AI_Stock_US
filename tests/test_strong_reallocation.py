from datetime import date, timedelta
from decimal import Decimal as D
import unittest

from tools.replay_strong_reallocation import ExitFunds, allowed_quantity


class StrongReallocationTest(unittest.TestCase):
    def test_pending_cash_never_spent_and_confirmed_lots_are_traced_fifo(self):
        day = date(2020,3,9)
        due = day + timedelta(days=2)
        funds = ExitFunds()
        funds.add("exit1",due,D(50))
        funds.add("exit2",due,D(80))
        self.assertEqual(funds.confirmed(day),D(0))
        with self.assertRaises(ValueError):
            funds.take(day,D(1))
        self.assertEqual(funds.take(due,D(60)),[("exit1",D(50)),("exit2",D(10))])
        self.assertEqual(funds.confirmed(due),D(70))
        self.assertEqual(funds.take(due,D(20)),[("exit2",D(20))])
        self.assertEqual(funds.reset(),[("exit2",D(50))])
        self.assertEqual(funds.confirmed(due),D(0))

    def test_caps_include_limit_and_actual_peer_market_value(self):
        limit = D("10.20")
        # 40 already held, 220 in the same industry, 50% single-name and 2/3 group caps.
        self.assertEqual(allowed_quantity(D(400),D(620),D(1000),limit,D(250),25),4)
        self.assertEqual(allowed_quantity(D(400),D(400),D(1000),limit,D(30),25),2)
        self.assertEqual(allowed_quantity(D(500),D(500),D(1000),limit,D(300),25),0)


if __name__ == "__main__":
    unittest.main()
