from decimal import Decimal as D
import unittest

from tools.replay_approved_etf_frontier import classify_pair, etf_weights, fraction


class ETFFrontierTests(unittest.TestCase):
    def test_cash_fills_the_rest_without_leverage(self):
        self.assertEqual(fraction(.2,.25), D(".8"))
        self.assertEqual(fraction(.3,.25), D(1))
        self.assertEqual(etf_weights(D(".7"),D(".8")),{"QQQ":D(".56"),"SMH":D(".24")})

    def test_unmatched_risk_cannot_pass_either_decision(self):
        a={"cagr":"0.26","mdd":"-0.25","volatility":.20,"end_nav":"500000"}
        b={"cagr":"0.22","mdd":"-0.35","volatility":.22,"end_nav":"400000"}
        self.assertFalse(classify_pair(a,b)["complex_edge"])
        self.assertFalse(classify_pair(b,a)["simple_replicates"])

    def test_return_and_drawdown_tolerances_are_both_required(self):
        a={"cagr":"0.26","mdd":"-0.25","volatility":.20,"end_nav":"500000"}
        b={"cagr":"0.255","mdd":"-0.27","volatility":.21,"end_nav":"490000"}
        self.assertTrue(classify_pair(a,b)["simple_replicates"])
        self.assertFalse(classify_pair(a,{**b,"mdd":"-0.271"})["simple_replicates"])
