import unittest
from datetime import date
from decimal import Decimal as D
from types import SimpleNamespace

from CODE.cash_ledger import CashLedger
from tools.replay_gim_events import market_states, rebalance


class EventReplay(unittest.TestCase):
    def test_halt_preserves_shares_and_cash(self):
        sessions = tuple(date(2023, 3, d) for d in (8, 9, 10, 13, 14))
        book = CashLedger(D(1000), sessions)
        book.advance(sessions[0])
        book.trade("SIVB", 1, D(200), D(0), fill_id="seed")
        book.advance(sessions[2])
        fills, skipped = rebalance(book, {"SIVB": D(0)}, set(), {"SIVB": D(200)}, [D(0), D(0)],
                                   halted={"SIVB"})
        self.assertEqual(fills, [])
        self.assertEqual(skipped, {"SIVB": "HALTED"})
        self.assertEqual(book.positions, {"SIVB": 1})
        self.assertEqual(book.available, D(800))
        self.assertFalse(book.unsettled)

    def test_sales_do_not_fund_same_day_buys(self):
        sessions = tuple(date(2023, 1, d) for d in (17, 18, 19, 20, 23, 24, 25))
        book = CashLedger(D(1000), sessions)
        book.advance(sessions[0])
        book.trade("LLY", 9, D(100), D(0), fill_id="seed")
        book.advance(sessions[3])
        fills, skipped = rebalance(book, {"LLY": D(0), "XLV": D(1)}, set(),
                                   {"LLY": D(100), "XLV": D(100)}, [D(0), D(0)])
        self.assertEqual([fill["units"] for fill in fills], [-9])
        self.assertEqual(skipped, {"XLV": "INSUFFICIENT_SETTLED_CASH"})
        book.advance(sessions[5])
        self.assertGreater(book.available, D(990))

    def test_vix_cutoff_and_missing_value(self):
        sessions = tuple(range(129))
        market = [SimpleNamespace(close=D(100)) for _ in sessions]
        market[125] = SimpleNamespace(close=D(80))
        market[126] = SimpleNamespace(close=D(75))
        states = market_states(sessions, market, {125: D(30), 127: D(14)})
        self.assertEqual(states[126][:2], ("defense", D(".50")))
        self.assertEqual(states[127][:2], ("unknown", D(".50")))
        self.assertEqual(states[128][:2], ("normal", D(1)))
