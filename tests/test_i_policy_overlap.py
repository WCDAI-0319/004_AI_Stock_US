from datetime import date, timedelta
from decimal import Decimal as D
import unittest

from tools.replay_i_policy_overlap import active_sessions, event_windows, placebo_windows, sleeve_weights


class PolicyOverlapTest(unittest.TestCase):
    def setUp(self):
        self.days = tuple(date(2022, 1, 3) + timedelta(days=i) for i in range(200))

    def test_next_session_and_expiry_with_independent_closure(self):
        days = self.days
        events = [("a", "TRIGGER", days[80]), ("b", "TRIGGER", days[86]),
                  ("a", "CLOSE", days[92]), ("c", "MONITOR", days[95])]
        windows = event_windows(days, events)
        self.assertEqual(windows, {"a": (81, 93), "b": (87, 107)})
        self.assertEqual(event_windows(days, events, delay=1), {"a": (82, 94), "b": (88, 108)})

    def test_duplicate_does_not_reset_and_overlap_is_counted_once(self):
        days = self.days
        events = [("a", "TRIGGER", days[80]), ("a", "TRIGGER", days[83]),
                  ("b", "TRIGGER", days[86])]
        windows = event_windows(days, events)
        self.assertEqual(windows, {"a": (81, 101), "b": (87, 107)})
        self.assertEqual(active_sessions(days, windows), set(days[81:107]))

    def test_holdout_cannot_enter_clock(self):
        with self.assertRaisesRegex(ValueError, "2026 is sealed"):
            event_windows(self.days, [("a", "TRIGGER", date(2026, 1, 2))])

    def test_exact_placebo_lag_and_actual_collision(self):
        actual = {"a": (65, 85), "b": (128, 148), "c": (165, 185)}
        self.assertEqual(placebo_windows(actual), ({"a": (2, 22), "c": (102, 122)}, ["b"]))

    def test_target_preserves_qqq_and_total(self):
        target = dict(QQQ=D(".70"), XLK=D(".10"), XLI=D(".10"), XLU=D(".10"))
        self.assertEqual(sleeve_weights(target, D(".05")),
                         dict(QQQ=D(".70"), XLK=D(".05"), XLI=D(".125"), XLU=D(".125")))
        self.assertEqual(sleeve_weights(target, D(".10")),
                         dict(QQQ=D(".70"), XLK=D("0"), XLI=D(".15"), XLU=D(".15")))


if __name__ == "__main__":
    unittest.main()
