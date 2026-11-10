from datetime import date, timedelta
from decimal import Decimal as D
import unittest

from CODE.fubon_buying_power import FubonLedger
from CODE.preopen_batch import build_batch, execute_batch


class PreopenBatchTest(unittest.TestCase):
    def make_book(self, cash):
        days = tuple(date(2024, 5, 28) + timedelta(days=i) for i in range(9))
        book = FubonLedger(D(cash), days, days, recycle=False, same_day=False)
        book.advance(days[0])
        return book

    def test_exit_priority_ticket_overflow_leaves_residual(self):
        book = self.make_book(0)
        marks = {f"S{i:02}": D(10+i) for i in range(16)}
        book.positions.update(dict.fromkeys(marks, 1))
        orders, excluded = build_batch(book, dict.fromkeys(marks, -1), marks, {}, 25)
        self.assertEqual(len(orders), 15)
        self.assertEqual(excluded[0]["reason"], "TICKET_CAP")
        self.assertEqual(excluded[0]["symbol"], "S00")
        fills = execute_batch(book, orders, marks, dict.fromkeys(marks, 10), 25, 10)
        self.assertEqual(len(fills), 15)
        self.assertEqual(book.positions["S00"], 1)
        self.assertEqual(book.available, D(0))

    def test_funding_is_locked_before_sales_and_partial_or_miss_use_ticket(self):
        book = self.make_book(30)
        book.positions["SELL"] = 10
        marks = {"SELL": D(10), "BUY": D(10), "MISS": D(5)}
        orders, excluded = build_batch(book, {"SELL": -10, "BUY": 5, "MISS": 1}, marks, {}, 25)
        self.assertEqual([o.shares for o in orders], [-10, 2, 1])
        self.assertEqual(excluded[0]["reason"], "BUYING_POWER_CLIPPED")
        self.assertLessEqual(sum(o.reserve for o in orders), D(30))
        openings = {"SELL": D(9), "BUY": D(10), "MISS": D(6)}
        fills = execute_batch(book, orders, openings, {"SELL": 100, "BUY": 1, "MISS": 100}, 25, 10)
        self.assertEqual([f["status"] for f in fills], ["LIMIT_MISS", "PARTIAL", "LIMIT_MISS"])
        self.assertEqual(book.positions, {"SELL": 10, "BUY": 1})
        self.assertEqual([o.shares for o in orders], [-10, 2, 1])

    def test_open_sale_does_not_fund_buy_and_issuer_gate_only_blocks_add(self):
        book = self.make_book(0)
        book.positions["SELL"] = 10
        marks = {"SELL": D(10), "BUY": D(10), "NVDA": D(10)}
        orders, excluded = build_batch(book, {"SELL": -10, "BUY": 2, "NVDA": 1}, marks, {"NVDA": "I_BLOCK"}, 25)
        self.assertEqual([o.symbol for o in orders], ["SELL"])
        self.assertEqual({x["reason"] for x in excluded}, {"I_BLOCK", "NO_BUYING_POWER"})
        execute_batch(book, orders, marks, dict.fromkeys(marks, 100), 25, 10)
        self.assertEqual(book.available, D(0))
        self.assertEqual(book.positions, {"SELL": 0})


if __name__ == "__main__":
    unittest.main()
