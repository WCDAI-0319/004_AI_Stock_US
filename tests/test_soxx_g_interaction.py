from decimal import Decimal as D
import unittest

from tools.replay_soxx_g_interaction import mdd_mark_threshold, terminal_interaction


class InteractionTest(unittest.TestCase):
    def test_log_interaction_is_cross_ratio(self):
        nav = {"A0": D(200), "A1": D(180), "C0": D(300), "C1": D(240)}
        self.assertAlmostEqual(terminal_interaction(nav), (D(8)/9).ln(), places=24)
        nav["C1"] = D(270)
        self.assertEqual(terminal_interaction(nav), D(0))

    def test_close_only_peak_and_trough_bounds(self):
        nav = [D(100), D(95), D(80), D(90)]
        self.assertEqual(mdd_mark_threshold(nav, {1: D(10)}, D("-.20")), D(".5"))
        self.assertEqual(mdd_mark_threshold(nav, {3: D(20)}, D("-.20")), D(".5"))


if __name__ == "__main__":
    unittest.main()
