from datetime import date
from decimal import Decimal
import unittest

from tools.replay_cb_factorial import POOL, SharedBook, b_weights


class SharedBookTests(unittest.TestCase):
    def test_real_tickets_net_opposite_sleeve_orders(self):
        dates = tuple(date(2025, 5, day) for day in (19, 20, 21, 22))
        book = SharedBook(80, dates)
        marks = {"QQQ": Decimal(10)}
        book.advance(dates[0])
        book.fill({"C": {"QQQ": 4000}, "B": {}}, marks, 10)
        book.advance(dates[1])
        book.fill({"C": {"QQQ": -1000}, "B": {"QQQ": 1200}}, marks, 10)
        self.assertEqual(book.tickets[-1]["units"], 200)
        self.assertEqual(book.tickets[-1]["c_units"], 0)
        self.assertEqual(book.crosses[-1]["units_to_c"], -1000)
        self.assertEqual(book.book.positions["QQQ"], 4200)
        self.assertEqual(book.views["C"].positions["QQQ"], 3000)
        self.assertEqual(book.views["B"].positions["QQQ"], 1200)
        book.reconcile(marks)
        book.advance(dates[2])
        book.reconcile(marks)

    def test_b_cannot_spend_c_cash(self):
        dates = (date(2025, 5, 19), date(2025, 5, 20))
        book = SharedBook(90, dates)
        marks = {"QQQ": Decimal(10)}
        book.advance(dates[0])
        book.fill({"C": {}, "B": {"QQQ": 5000}}, marks, 0)
        self.assertLess(book.book.positions["QQQ"], 1000)
        self.assertGreater(book.views["C"].available, book.views["B"].available)
        book.reconcile(marks)

    def test_matched_spy_uses_the_active_target_equity_budget(self):
        metrics = dict.fromkeys(POOL, (Decimal(0), Decimal(1), Decimal(0)))
        metrics.update(XLF=(Decimal(".2"), Decimal("1.1"), Decimal(20_000_000)),
                       XLK=(Decimal(".1"), Decimal(".99"), Decimal(20_000_000)))
        active = b_weights("active", metrics)
        self.assertEqual(set(active), {"XLF"})
        self.assertEqual(sum(active.values()), b_weights("matched_spy", metrics)["SPY"])


if __name__ == "__main__":
    unittest.main()
