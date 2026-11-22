from datetime import date
from decimal import Decimal as D
import unittest

from CODE.preopen_batch import build_batch
from tools.complete_gim_november import (
    ARMS_NEW, END, START, NovemberCash, check_signals, execute_open, factor_paths, sessions,
)


class NovemberCompletionTests(unittest.TestCase):
    def test_last_postclose_warning_cannot_emit_an_order_inside_the_window(self):
        days = sessions(START, END)
        all_full = dict.fromkeys(ARMS_NEW, D(1))
        anchor = {"open": START, "original": D(1), "factors": all_full}
        close_rows = [{"earliest_open": d, "original": D(1), "factors": all_full} for d in days[1:]]
        close_rows.append({"earliest_open": date(2026, 11, 23), "original": D(".75"),
                           "factors": dict.fromkeys(ARMS_NEW, D(".75"))})
        self.assertEqual(factor_paths(close_rows, anchor)["BOTH"], dict.fromkeys(days, D(1)))

    def test_overlap_gate_rejects_an_agreeing_alert_but_different_breadth(self):
        seed = {"alert": False, "original": D(1), "factors": dict.fromkeys(ARMS_NEW, D(1))}
        day = {"signal_date": START, "credit": D(0), "sectors_below_ma100": 2, "spy_below_ma50": False, **seed}
        with self.assertRaisesRegex(ValueError, "source replacement"):
            check_signals([day], [day], [{**day, "sectors_below_ma100": 3}], seed, seed, seed)

    def test_no_sale_below_limit_and_no_advance_past_mark(self):
        book = NovemberCash()
        book.advance(END)
        book.positions = {"QQQ": 10, "SMH": 10}
        tickets, _ = build_batch(book, {"QQQ": -2, "SMH": -2}, {"QQQ": D(100), "SMH": D(100)}, {}, 25)
        tape = {"QQQ": {END: (D(100), D(100), D(10000))},
                "SMH": {END: (D(95), D(95), D(10000))}}
        fills = execute_open(book, tickets, tape, END, {"QQQ": D(10000), "SMH": D(10000)},
                             25, D(".001"), D(".0005"))
        self.assertEqual([(f["symbol"], f["shares"], f["status"]) for f in fills],
                         [("QQQ", -2, "FILLED"), ("SMH", 0, "LIMIT_MISS")])
        self.assertEqual(fills[0]["market_due"], date(2026, 11, 23))
        self.assertEqual(fills[0]["bank_due"], date(2026, 11, 24))
        self.assertEqual(book.available, book.cash)
        with self.assertRaisesRegex(ValueError, "diagnostic"):
            book.advance(date(2026, 11, 23))
