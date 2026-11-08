import unittest
from decimal import Decimal as D

from tools.replay_g_etf_priority import difference_by_leg, log_components, target_weights


class SleevePriorityTest(unittest.TestCase):
    def test_prespecified_core_and_total_exposure(self):
        for core in ("QQQ", "SPY"):
            for cap, expected in (
                (D(1), (D(".70"), D(".70"), D(".70"))),
                (D(".875"), (D(".70"), D(".6125"), D(".575"))),
                (D(".75"), (D(".70"), D(".525"), D(".45"))),
            ):
                for mode, core_weight in zip(("B", "C", "D"), expected, strict=True):
                    with self.subTest(core=core, cap=cap, mode=mode):
                        weights = target_weights(core, mode, cap)
                        self.assertEqual(weights[core], core_weight)
                        self.assertEqual(sum(weights.values()), cap)
                        self.assertLess(abs(weights["XLK"] - weights["XLU"]), D("1e-24"))

    def test_does_not_admit_new_cap(self):
        with self.assertRaises(ValueError):
            target_weights("QQQ", "B", D(".80"))

    def test_exposure_and_composition_reconcile_exact_log_return(self):
        left = {"QQQ": D(".7"), "XLK": D(".15")}
        right = {"QQQ": D(".6"), "XLK": D(".25")}
        returns = {"QQQ": D(".05"), "XLK": D(".01")}
        exposure, composition = difference_by_leg(left, right, returns, D(".05"))
        self.assertEqual(exposure, D(0))
        self.assertEqual(composition, D(".004"))
        a, b = D(".032"), D(".030")
        logged = log_components(a, b, (exposure, composition, a-b-composition))
        self.assertLess(abs(sum(logged) - ((1+a)/(1+b)).ln()), D("1e-25"))

    def test_identical_daily_return_keeps_offsetting_effects(self):
        result = log_components(D(".05"), D(".05"), (D(".01"), D("-.01"), D(0)))
        self.assertEqual(sum(result), D(0))
        self.assertNotEqual(result[0], 0)
