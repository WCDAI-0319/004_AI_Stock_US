import unittest
from datetime import date, timedelta
from decimal import Decimal as D

from CODE.fubon_buying_power import FubonLedger
from tools.replay_fubon_buying_power import proportional_quantities


def dates(*stamps):
    return tuple(date.fromisoformat(x) for x in stamps)


def weekdays(first, last):
    return tuple(first + timedelta(days=i) for i in range((last-first).days+1)
                 if (first + timedelta(days=i)).weekday() < 5)


class FubonBuyingPowerTest(unittest.TestCase):
    def setUp(self):
        self.sessions = weekdays(*dates("2025-01-06", "2025-01-17"))
        self.book = FubonLedger(D(100), self.sessions, self.sessions)
        self.book.advance(self.sessions[0])
        self.book.trade("A", 9, D(10), D(1), fill_id="seed")
        self.book.advance(self.sessions[1])

    def test_sold_only_in_sequence_and_never_twice(self):
        book = self.book
        with self.assertRaisesRegex(ValueError, "insufficient"):
            book.trade("B", 2, D(10), D(0), fill_id="early")
        book.trade("A", -9, D(10), D(1), fill_id="sale")
        self.assertEqual(book.available, D(98))
        self.assertEqual(book.funds_available(long_order=True), D(9))
        self.assertEqual(book.funds_available(currency="TWD"), D(0))
        self.assertEqual(book.funds_available(market="HK"), D(0))
        book.trade("B", 4, D(10), D(1), fill_id="first")
        book.trade("C", 4, D(10), D(1), fill_id="second")
        with self.assertRaisesRegex(ValueError, "insufficient"):
            book.trade("C", 2, D(10), D(0), fill_id="excess")
        self.assertEqual(book.available, D(16))
        self.assertEqual(book.nav({"B": D(10), "C": D(10)}), D(96))
        book.advance(self.sessions[2])
        self.assertEqual(book.cash, D(9))
        self.assertEqual(book.available, D(16))
        book.advance(self.sessions[3])
        self.assertEqual(book.cash, D(16))
        self.assertFalse(book.unsettled)

    def test_reservation_and_dividend_do_not_inflate_funds(self):
        book = self.book
        book.dividend("ex", "A", D(1), self.sessions[4])
        self.assertEqual(book.available, D(9))
        book.trade("A", -4, D(10), D(1), fill_id="sale")
        book.reserve("open-order", D(40))
        self.assertEqual(book.available, D(8))
        with self.assertRaisesRegex(ValueError, "insufficient"):
            book.trade("B", 1, D(10), D(0), fill_id="held")
        book.release("open-order")
        with self.assertRaisesRegex(ValueError, "insufficient"):
            book.trade("B", 1, D(10), D(0), fill_id="long", long_order=True)
        book.trade("B", 1, D(10), D(0), fill_id="normal")
        book.advance(self.sessions[4])
        self.assertEqual(book.cash, D(47))
        self.assertEqual(book.nav({"A": D(10), "B": D(10)}), D(107))

    def test_next_day_only_and_multiple_sources(self):
        self.book.same_day = False
        self.book.trade("A", -4, D(10), D(1), fill_id="first-sale")
        self.assertEqual(self.book.available, D(9))
        self.book.advance(self.sessions[2])
        self.assertEqual(self.book.cash, D(9))
        self.assertEqual(self.book.available, D(48))
        self.book.same_day = True
        self.book.trade("A", -5, D(10), D(1), fill_id="second-sale")
        self.book.trade("B", 9, D(10), D(1), fill_id="buy")
        self.assertEqual(self.book.journal[-1]["matched"], [("first-sale", D(39)), ("second-sale", D(49))])
        self.assertEqual(self.book.available, D(6))
        self.book.advance(self.sessions[4])
        self.assertEqual(self.book.cash, D(6))

    def test_historical_and_current_clock_examples(self):
        start, end = dates("2017-08-30", "2017-09-08")
        bank = weekdays(start, end)
        sessions = tuple(d for d in bank if d != date(2017, 9, 4))
        book = FubonLedger(D(100), sessions, bank, from_day=date(2017, 1, 1))
        old, new = dates("2017-09-01", "2017-09-05")
        self.assertEqual(book.dates(old, True), dates("2017-09-07", "2017-09-08"))
        self.assertEqual(book.dates(new, True), dates("2017-09-07", "2017-09-08"))
        start, end = dates("2024-05-22", "2024-06-07")
        bank = weekdays(start, end)
        sessions = tuple(d for d in bank if d != date(2024, 5, 27))
        book = FubonLedger(D(100), sessions, bank, from_day=date(2017, 1, 1))
        examples = (
            ("2024-05-23", "2024-05-28", "2024-05-24", "2024-05-29"),
            ("2024-05-24", "2024-05-29", "2024-05-27", "2024-05-30"),
            ("2024-05-28", "2024-05-29", "2024-05-29", "2024-05-30"),
            ("2024-05-29", "2024-05-30", "2024-05-30", "2024-05-31"),
            ("2024-05-30", "2024-05-31", "2024-05-31", "2024-06-03"),
            ("2024-05-31", "2024-06-03", "2024-06-03", "2024-06-04"),
        )
        for example in examples:
            t, settle, debit, credit = dates(*example)
            with self.subTest(day=t):
                self.assertEqual(book.dates(t, False), (settle, debit))
                self.assertEqual(book.dates(t, True), (settle, credit))

    def test_market_trading_with_no_settlement_and_sealed_dates(self):
        sessions = weekdays(*dates("2024-10-10", "2024-10-18"))
        book = FubonLedger(D(100), sessions, sessions)
        self.assertEqual(book.dates(date(2024, 10, 11), True), dates("2024-10-15", "2024-10-16"))
        self.assertEqual(book.dates(date(2024, 10, 14), False), dates("2024-10-15", "2024-10-15"))
        with self.assertRaisesRegex(ValueError, "2017–2025"):
            book.advance(date(2026, 1, 2))

    def test_proportional_allocation_respects_integer_and_fees(self):
        wanted = {"A": 80, "B": 20}
        prices = {"A": D(10), "B": D(10)}
        self.assertEqual(proportional_quantities(wanted, prices, D(501.25)), {"A": 40, "B": 10})
        self.assertEqual(proportional_quantities(wanted, prices, D(0)), {"A": 0, "B": 0})
