from datetime import date
from decimal import Decimal as D
import unittest

from tools.replay_rotation_gate_audit import month_clock, target_for


class RotationGateAuditTest(unittest.TestCase):
    def test_month_clock_uses_first_actual_session(self):
        first = date(2017, 1, 3)
        second = date(2017, 2, 1)
        self.assertEqual(list(month_clock((first, date(2017, 1, 4), second))), [first, second])

    def test_half_and_cash_only_change_the_destination_budget(self):
        signal = {"slots": {"XLK": {"target": "XLF"}, "XLI": {"target": "XLI"}, "XLU": {"target": None}}}
        self.assertEqual(target_for(signal, D(".5")), {"QQQ": D(".70"), "XLF": D(".05"), "XLI": D(".10")})
        self.assertEqual(target_for(signal, D(0)), {"QQQ": D(".70"), "XLF": D(0), "XLI": D(".10")})
