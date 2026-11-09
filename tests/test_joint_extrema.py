from datetime import date
from decimal import Decimal as D
import unittest

from tools.replay_joint_extrema import candidate_dates, drawdown, factor_grid, first_positive_tie, shock_map


class JointExtremaTest(unittest.TestCase):
    def test_reselects_peak_and_trough(self):
        days = [date(2022, 1, n) for n in range(1, 8)]
        nav = list(map(D, ("95", "100", "99.8", "80", "80.2", "100", "79.9")))
        peaks, troughs = candidate_dates(days, nav, days[1], days[3], days[5])
        self.assertEqual(peaks, {days[1], days[2]})
        self.assertEqual(troughs, {days[3], days[4]})
        result = drawdown(days[:-1], list(map(D, ("95", "99", "100", "81", "80", "101"))), D(95))
        self.assertEqual((result["peak"], result["trough"], result["mdd"]), (days[2], days[4], D("-.2")))

    def test_same_symbol_and_session_has_one_factor(self):
        peak, trough = date(2022, 1, 3), date(2022, 10, 14)
        shocks = shock_map({peak}, {trough}, "qqq_vs_sectors", D(".005"), (1, -1))
        self.assertEqual(shocks[peak]["QQQ"], D(".005"))
        self.assertEqual(shocks[peak]["SOXX"], D("-.005"))
        self.assertEqual(shocks[trough]["QQQ"], D("-.005"))
        self.assertEqual(len(list(factor_grid())), 140)

    def test_original_extrema_tie_solves_shared_not_single_arm_error(self):
        lower_risk = (D(".7"), D(1), D(".75"))
        higher_risk = (D(".69"), D(1), D(1))
        self.assertAlmostEqual(first_positive_tie(lower_risk, higher_risk), D(".01") / D(".165"))
        self.assertIsNone(first_positive_tie((D(".7"), D(1), D(1)), higher_risk))


if __name__ == "__main__":
    unittest.main()
