import unittest
from datetime import date
from decimal import Decimal as D

from tools.replay_weight_risk_frontier import MonthlyBand, minimum_variance
from tools.replay_fixed_approved import HISTORICAL


class WeightFrontierTests(unittest.TestCase):
    def test_covariance_changes_weights_while_constraints_hold(self):
        count = len(HISTORICAL)
        diagonal = [[1.0 if i == j else 0.0 for j in range(count)] for i in range(count)]
        with_overlap = [row.copy() for row in diagonal]
        with_overlap[0][1] = with_overlap[1][0] = .5
        base, grouped = minimum_variance(diagonal), minimum_variance(with_overlap)
        self.assertEqual(sum(grouped.values()), D(1))
        self.assertTrue(all(D(".05") <= w <= D(".30") for w in grouped.values()))
        self.assertLess(grouped[HISTORICAL[0]], base[HISTORICAL[0]])
        self.assertLess(grouped[HISTORICAL[1]], base[HISTORICAL[1]])

    def test_band_hold_and_reset_at_next_review(self):
        hold = MonthlyBand()
        names = HISTORICAL
        marks = {"marks": dict.fromkeys(names, D(10))}
        portfolio = dict.fromkeys(names, 100)
        weights = dict.fromkeys(names, D(1) / len(names))
        proposed = dict.fromkeys(names, 102)
        self.assertEqual(hold.plan(date(2022, 1, 3), marks, portfolio, proposed, weights, D(7000), D(0), True), portfolio)
        self.assertEqual(hold.plan(date(2022, 1, 4), marks, portfolio, proposed, weights, D(7000), D(0), False), portfolio)
        drifted = dict(portfolio)
        drifted[names[0]] += 40
        self.assertEqual(hold.plan(date(2022, 2, 1), marks, drifted, proposed, weights, D(7400), D(0), True), proposed)
