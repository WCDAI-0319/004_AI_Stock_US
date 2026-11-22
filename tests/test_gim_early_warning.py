from datetime import date, timedelta
from decimal import Decimal as D
import unittest

from tools.replay_gim_early_warning import features, nearest_rank, policies, warning


class WarningTests(unittest.TestCase):
    def test_training_rank_and_missing_input(self):
        self.assertEqual(nearest_rank([D(i) for i in range(1, 11)], D(".1")), D(1))
        sample = {"credit": D("-.01"), "below": 6, "vix": None, "weak": True}
        self.assertIsNone(warning(sample, D("-.01"), D("20")))
        sample["vix"] = D("10")
        self.assertIs(warning(sample, D("-.01"), D("20")), True)

    def test_policy_respects_two_known_clear_closes_and_baseline_floor(self):
        days = [date(2021, 1, 4) + timedelta(days=i) for i in range(8)]
        alerts = dict(zip(days, [True, False, None, False, False, False, False, False]))
        observed = {day: {"below": 4} for day in days}
        original = {d: {"scale": D(s), "streak": n} for d, s, n in zip(
            days, ["1", "1", "1", "1", "1", ".75", ".75", "1"], [5, 6, 7, 8, 9, 0, 2, 5])}
        result = policies(observed, original, alerts)
        self.assertEqual(list(result["EARLY"].values()), [D(s) for s in
                         (".875", ".875", ".875", ".875", "1", ".75", ".75", "1")])
        self.assertEqual(list(result["BOTH"].values()), [D(s) for s in
                         (".875", ".875", ".875", ".875", "1", ".75", ".875", "1")])

    def test_features_use_completed_history_only(self):
        from tools.replay_gim_satellite import BREADTH
        data = dict.fromkeys(("SPY", "HYG", "IEF", *BREADTH), [D("1")] * 100 + [D("9")])
        value = features(data, 100, D("10"))
        self.assertEqual((value["credit"], value["below"], value["weak"]), (D(0), 0, False))
        data["HYG"] = [D(1)] * 99 + [None, D("9")]
        self.assertIsNone(features(data, 100, D("10"))["credit"])
