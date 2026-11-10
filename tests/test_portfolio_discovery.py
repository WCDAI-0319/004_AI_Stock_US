from decimal import Decimal as D
from types import SimpleNamespace
import unittest

from tools.replay_portfolio_discovery import rotation_weights, trend_weights


class PortfolioDiscoveryTest(unittest.TestCase):
    def test_rotation_uses_previous_closes_and_limits_correlated_names(self):
        def series(past, execution_close):
            return [SimpleNamespace(close=D(x)) for x in [1]*199+[past, execution_close]]

        panel = {"QQQ": series(4, 1), "SMH": series(5, 1), "TLT": series(2, 20), "GLD": series(1, 100)}
        self.assertEqual(rotation_weights(panel, tuple(panel), 200),
                         {"QQQ": D(0), "SMH": D(".5"), "TLT": D(".5"), "GLD": D(0)})
        self.assertEqual(rotation_weights(panel, ("QQQ", "SMH", "GLD"), 200),
                         {"QQQ": D(0), "SMH": D(".5"), "GLD": D(0)})
        with self.assertRaises(ValueError):
            rotation_weights(panel, tuple(panel), 199)

    def test_sleeves_apply_independent_prior_session_signal(self):
        panel = {s: [SimpleNamespace(close=D(x)) for x in [2]*199 + close]
                 for s, close in {"QQQ": [3, 1], "SMH": [1, 3]}.items()}
        sleeves = {"QQQ": (D(".7"), None), "SOXL": (D(".3"), "SMH")}
        self.assertEqual(trend_weights(panel, sleeves, 200), {"QQQ": D(".7"), "SOXL": D(0)})
        self.assertEqual(trend_weights(panel, sleeves, 201), {"QQQ": D(".7"), "SOXL": D(".3")})
        with self.assertRaises(ValueError):
            trend_weights(panel, sleeves, 199)


if __name__ == "__main__":
    unittest.main()
