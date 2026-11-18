import unittest
from decimal import Decimal as D

from tools.replay_approved_reduce_reentry import make_fixed_policy, make_timing_policy
from tools.replay_fixed_approved import HISTORICAL


class ReduceReentryPolicyTests(unittest.TestCase):
    def weights(self, policy, good, review=True):
        info = {
            "inverse_vol": dict.fromkeys(HISTORICAL, D(1)),
            "trends": {symbol: symbol == HISTORICAL[0] and good for symbol in HISTORICAL},
        }
        _, _, weights, _ = policy(None, info, (), {}, review)
        return weights

    def timeline(self, policy, signals):
        return [self.weights(policy, s).get(HISTORICAL[0], D(0)) * len(HISTORICAL) for s in signals]

    def test_four_arms_and_interrupted_confirmation(self):
        signals = (False, True, False, True, False, True, True)
        for retained, staged, expected in (
            (D(0), False, (0, 1, 0, 1, 0, 1, 1)),
            (D(".5"), False, (0, 1, .5, 1, .5, 1, 1)),
            (D(0), True, (0, 1, 0, .5, 0, .5, 1)),
            (D(".5"), True, (0, 1, .5, .5, .5, .5, 1)),
        ):
            with self.subTest(retained=retained, staged=staged):
                actual = self.timeline(make_timing_policy(retained, staged), signals)
                for a, e in zip(actual, expected, strict=True):
                    self.assertLess(abs(a - D(e)), D("1e-25"))

    def test_non_review_day_does_not_confirm_reentry(self):
        policy = make_timing_policy(D(0), True)
        self.timeline(policy, (True, False, True))
        partial = self.weights(policy, True, review=False)
        self.assertEqual(partial, self.weights(policy, False, review=False))
        full = self.weights(policy, True)
        self.assertEqual(full[HISTORICAL[0]], 2 * partial[HISTORICAL[0]])

    def test_matched_and_static_exposure_distribute_across_approved_names(self):
        timed = make_timing_policy(D(".5"), True)
        control = make_timing_policy(D(".5"), True, matched=True)
        for good in (False, True, False, True, True):
            expected = sum(self.weights(timed, good).values())
            weights = self.weights(control, good)
            self.assertLess(abs(sum(weights.values()) - expected), D("1e-25"))
            if expected:
                self.assertEqual(set(weights), set(HISTORICAL))
                self.assertEqual(len(set(weights.values())), 1)
        fixed = self.weights(make_fixed_policy(), False)
        self.assertLess(abs(sum(fixed.values()) - D(".75")), D("1e-25"))
