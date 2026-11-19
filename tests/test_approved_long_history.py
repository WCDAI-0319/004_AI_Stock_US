import unittest
from datetime import date, timedelta
from decimal import Decimal as D

from tools.replay_approved_long_history import admit_symbols, ex_ante_scale, eligibility_index
from tools.replay_weight_risk_frontier import minimum_variance


class ApprovedLongHistoryTests(unittest.TestCase):
    def test_later_issuer_requires_127_completed_closes(self):
        first = date(2020,2,10)
        early = tuple(first + timedelta(days=i) for i in range(140))
        archive = {"VRT": {d: object() for d in early}}
        start = {"VRT": early[10]}
        filtered = admit_symbols(archive, start)["VRT"]
        self.assertNotIn(early[9], filtered)
        self.assertEqual(min(filtered), early[10])
        self.assertEqual(eligibility_index(start=10), 137)

    def test_risk_scale_uses_only_supplied_covariance_and_is_capped(self):
        covariance = [[4.0,0.0],[0.0,4.0]]
        keys = ("QQQ","SMH")
        self.assertEqual(ex_ante_scale({s:D(".5") for s in keys}, covariance, keys), (D(1), False))
        self.assertEqual(ex_ante_scale({"QQQ":D(1)}, covariance, keys), (D(1), True))
        self.assertEqual(ex_ante_scale({s:D(".25") for s in keys}, covariance, keys), (D(".5"), False))

    def test_optimizer_keeps_original_bounds_with_five_eligible_names(self):
        names = ("QQQ","SMH","LLY","ETN","AMGN")
        matrix = [[float(i==j) for j in range(5)] for i in range(5)]
        self.assertEqual(minimum_variance(matrix, symbols=names), dict.fromkeys(names,D(".2")))
