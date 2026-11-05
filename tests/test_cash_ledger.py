import unittest
from datetime import date
from decimal import Decimal as D

from CODE.cash_ledger import CashLedger, public_fee, section31_rate, settlement_date


def d(value):
    return date.fromisoformat(value)


class CashLedgerTests(unittest.TestCase):
    def test_double_settlement_at_both_changes(self):
        for dates, pairs, expected in (
            (["2017-09-01", "2017-09-05", "2017-09-06", "2017-09-07"],
             ("2017-09-01", "2017-09-05"), "2017-09-07"),
            (["2024-05-24", "2024-05-28", "2024-05-29"],
             ("2024-05-24", "2024-05-28"), "2024-05-29"),
        ):
            with self.subTest(expected=expected):
                self.assertEqual([settlement_date(d(x), tuple(map(d, dates))) for x in pairs],
                                 [d(expected), d(expected)])

    def test_public_fee_rounding_and_zero_rate(self):
        self.assertEqual(public_fee(D("10000"), False, D("20.60")), (D("25"), D("0")))
        self.assertEqual(public_fee(D("10000"), True, D("20.60")), (D("25"), D("0.21")))
        self.assertEqual(public_fee(D("2"), True, D("0")), (D("0.01"), D("0")))

    def test_charge_date_matches_fubon_2024_notice(self):
        days = tuple(map(d, ["2024-05-17", "2024-05-20", "2024-05-21", "2024-05-22"]))
        first = section31_rate(settlement_date(days[0], days))
        second = section31_rate(settlement_date(days[1], days))
        self.assertEqual((first, second), (D("8"), D("27.80")))
        self.assertEqual(public_fee(D("10000"), True, second), (D("25"), D("0.28")))
        self.assertEqual(section31_rate(d("2025-05-14")), D("0"))
        with self.assertRaisesRegex(ValueError, "outside"):
            section31_rate(d("2026-01-02"))

    def test_cash_reservation_and_reentry_after_settlement(self):
        days = tuple(map(d, ["2024-05-28", "2024-05-29", "2024-05-30", "2024-05-31"]))
        book = CashLedger(D("101"), days)
        book.advance(days[0])
        with self.assertRaisesRegex(ValueError, "cash"):
            book.trade("ETF", 1, D("101"), D("1"), fill_id="buy")
        book.trade("ETF", 1, D("100"), D("1"), fill_id="buy")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            book.trade("ETF", 1, D("100"), D("1"), fill_id="buy")
        self.assertEqual((book.cash, book.available, book.nav({"ETF": D("100")})),
                         (D("101"), D("0"), D("100")))
        book.advance(days[1])
        book.trade("ETF", -1, D("110"), D("1"), fill_id="sell")
        with self.assertRaisesRegex(ValueError, "cash"):
            book.trade("ETF", 1, D("100"), D("1"), fill_id="buy-again")
        self.assertEqual(book.nav({}), D("109"))
        book.advance(days[2])
        self.assertEqual(book.cash, D("109"))
        book.trade("ETF", 1, D("100"), D("1"), fill_id="buy-again")
        book.advance(days[3])
        self.assertEqual((book.cash, book.positions["ETF"]), (D("8"), 1))

    def test_distribution_on_opening_shares_and_paid_only_once(self):
        days = tuple(map(d, ["2025-09-18", "2025-09-19", "2025-09-22", "2025-11-14"]))
        book = CashLedger(D("30"), days)
        book.advance(days[0])
        book.trade("ETF", 1, D("10"), D("0"), fill_id="first")
        book.advance(days[1])
        book.trade("ETF", 1, D("10"), D("0"), fill_id="second")
        book.dividend("event", "ETF", D("1.25"), days[3])
        self.assertEqual(book.available, D("10"))
        self.assertEqual(book.nav({"ETF": D("10")}), D("31.25"))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            book.dividend("event", "ETF", D("1.25"), days[3])
        book.advance(days[3])
        self.assertEqual(book.cash, D("11.25"))
        with self.assertRaises(ValueError):
            book.advance(days[3])

    def test_customer_cash_date_can_differ_from_exchange_settlement(self):
        days = tuple(map(d, ["2024-05-23", "2024-05-24", "2024-05-28", "2024-05-29",
                             "2024-05-30", "2024-05-31"]))
        book = CashLedger(D("10"), days)
        book.advance(days[0])
        book.trade("ETF", 1, D("10"), D("0"), fill_id="buy")
        book.advance(days[1])
        book.trade("ETF", -1, D("11"), D("0"), fill_id="sell", cash_date=days[4])
        book.advance(days[3])
        self.assertEqual(book.available, D("0"))
        self.assertEqual(book.nav({}), D("11"))
        book.advance(days[4])
        self.assertEqual(book.available, D("11"))

    def test_2025_entitlement_retained_and_2026_processing_rejected(self):
        days = tuple(map(d, ["2025-12-30", "2025-12-31", "2026-01-02"]))
        book = CashLedger(D("100"), days)
        book.advance(days[0])
        book.trade("ETF", 1, D("90"), D("0"), fill_id="buy")
        book.advance(days[1])
        book.dividend("year-end", "ETF", D("2"), days[2])
        self.assertEqual((book.available, book.nav({"ETF": D("90")})), (D("10"), D("102")))
        with self.assertRaisesRegex(ValueError, "2017–2025"):
            book.advance(days[2])
