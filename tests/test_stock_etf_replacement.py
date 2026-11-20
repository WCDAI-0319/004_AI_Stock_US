import unittest
from decimal import Decimal as D

from tools.replay_stock_etf_replacement import factor_loadings, fit_mix, replace_slot


class ReplacementTests(unittest.TestCase):
    def test_orthogonal_market_and_semiconductor_factors(self):
        matrix = [[4, 6, 4], [6, 13, 10], [4, 10, 9]]
        beta = factor_loadings(("SPY", "SMH", "QQQ"), matrix)
        self.assertEqual(beta["SPY"], (1.0, 0.0))
        self.assertEqual(beta["SMH"], (1.5, 1.0))
        self.assertEqual(beta["QQQ"], (1.0, 1.0))

    def test_fit_reports_unattainable_factor_exposure(self):
        inside = fit_mix((1, 1), (2, 1), (1.3, 1.1))
        self.assertAlmostEqual(inside["smh_weight"], 0.3)
        self.assertAlmostEqual(inside["distance"], 0.1)
        outside = fit_mix((1, 1), (2, 1), (0.25, 1.25))
        self.assertEqual(outside["smh_weight"], 0)
        self.assertLess(outside["unbounded_smh_weight"], 0)
        self.assertGreater(outside["distance"], 0.2)

    def test_replacement_leaves_other_slots_and_gross_unchanged(self):
        weights = {"QQQ": D(".47"), "SMH": D(".47"), "ETN": D(".03"), "LLY": D(".03")}
        self.assertEqual(replace_slot(weights, "LLY", D(".75")),
                         {"QQQ": D(".4775"), "SMH": D(".4925"), "ETN": D(".03")})
        self.assertEqual(replace_slot(weights, "VRT", D(".75")), weights)
        self.assertIn("LLY", weights)


if __name__ == "__main__":
    unittest.main()
