from decimal import Decimal as D
import unittest

from tools.replay_fixed_equity_budget import fit_budgets, normalize_weights, training_stats


class FixedBudgetTests(unittest.TestCase):
    def test_risk_budget_is_bounded_by_the_lowest_unlevered_candidate(self):
        risk, budgets=fit_budgets({"SPY":D(".18"),"QQQ":D(".24"),"SMH":D(".30")})
        self.assertEqual(risk,D(".18"))
        self.assertEqual(budgets,{"SPY":D(1),"QQQ":D(".75"),"SMH":D(".6")})

    def test_normalization_preserves_relative_allocation_and_caps_weight(self):
        result=normalize_weights({"QQQ":D(".27"),"SMH":D(".63"),"LLY":D(".1")},D(".8"))
        self.assertEqual(result,{"QQQ":D(".216"),"SMH":D(".504"),"LLY":D(".08")})

    def test_training_drawdown_and_market_standards(self):
        path=training_stats([D(".1"),D("-.2"),D(".05")])
        self.assertEqual(path["proxy_max_drawdown"],D("-.2"))
        self.assertGreater(path["unlevered_volatility"],D(0))
