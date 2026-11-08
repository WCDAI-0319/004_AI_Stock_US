import unittest
from datetime import date, timedelta
from decimal import Decimal as D

from tools.replay_gim_satellite import exposure_path
from tools.replay_gim_timing import relative_interaction, timing_path


def series(*rows):
    first = date(2020, 1, 1)
    return {first+timedelta(days=i): row for i, row in enumerate(rows)}


class TimingPathTest(unittest.TestCase):
    def test_faster_exit_and_staged_reentry_with_original_parity(self):
        risk = series(
            (True, 5, 2, D(25), D(".35")),
            (True, 6, 2, D(28), D(".41")),
            (True, 6, 2, D(31), D(".51")),
            (True, 3, 6, D(24), D(".10")),
            (False, 3, 6, D(22), D(".10")),
            (False, 3, 6, D(22), D(".10")),
        )
        self.assertEqual(timing_path(risk), exposure_path(risk, "exit5"))
        path = timing_path(risk, True, True)
        self.assertEqual([cap for cap, _ in path.values()], list(map(D, (".5", "0", "0", ".5", ".5", "1"))))
        prefix = dict(list(risk.items())[:4])
        self.assertEqual(timing_path(prefix, True, True), {d: path[d] for d in prefix})

    def test_unknown_holds_and_resets_confirmation_and_warning(self):
        risk = series(
            (True, 5, 2, D(26), D(".35")),
            (True, 6, 2, D(28), None),
            (True, 6, 2, D(28), D(".41")),
            (False, 2, 7, D(22), D(".10")),
            (False, 2, 7, None, D(".10")),
            (False, 2, 7, D(22), D(".10")),
            (False, 2, 7, D(22), D(".10")),
        )
        self.assertEqual(list(timing_path(risk, True, True).values()),
                         [(D(".5"), flag) for flag in (False, True, False, False, True, False)]+[(D(1), False)])

    def test_interaction_is_zero_for_multiplicative_independent_legs(self):
        values = dict(hold=D(100), old=D(100), exit=D(110), entry=D(120), both=D(132))
        self.assertEqual(relative_interaction(values)["interaction"], D(0))
