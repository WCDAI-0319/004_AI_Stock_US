from datetime import date
from decimal import Decimal as D
import unittest

from tools.replay_c3_weekly_equal import paired_window, month_windows


class CandidateRobustnessTest(unittest.TestCase):
    def test_continuous_cut_uses_opening_nav_and_restarts_drawdown_peak(self):
        rows = [{"day":date(2019,12,31),"nav":D(180),"prior_nav":D(100)},
                {"day":date(2020,1,2),"nav":D(120),"prior_nav":D(180)},
                {"day":date(2020,1,31),"nav":D(198),"prior_nav":D(120)}]
        result = paired_window(rows[1:],1)
        self.assertEqual(result["start_nav"], D(180))
        self.assertEqual(result["net_return"],D(".1"))
        self.assertAlmostEqual(result["mdd"],D("-1")/3)
        self.assertEqual(result["recovery"],date(2020,1,31))

    def test_rolling_indices_cover_entire_months_and_overlap(self):
        days = [date(2019,12,31),date(2020,1,2),date(2020,1,31),date(2020,2,28)]
        self.assertEqual(month_windows(days,2),[(0,3),(1,4)])


if __name__ == "__main__":
    unittest.main()
