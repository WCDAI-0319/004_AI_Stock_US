from datetime import date
from decimal import Decimal as D
import unittest

from tools.replay_gim_aaa_recovery import confirmation_mask, overlay_factors


class GimAaaRecoveryTests(unittest.TestCase):
    def test_an_isolated_missing_observation_cannot_confirm_two_days(self):
        confirmed, possible = confirmation_mask(dict(enumerate([False, None, False, True, True])))
        self.assertEqual(confirmed, {4})
        self.assertEqual(possible, {4})
        self.assertEqual(confirmation_mask({0: True, 1: None}), (set(), {1}))

    def test_uses_prior_observation_and_restores_original_retreat(self):
        days = [date(2025, 4, day) for day in (1, 2, 3, 4, 7, 8)]
        rows = {today: {"asof": previous, "scale": D(factor)} for today, previous, factor in
                zip(days[1:], days, (".75", ".75", ".75", "1", ".75"))}
        self.assertEqual(list(overlay_factors(rows, {days[1]}).values()),
                         [D(".75"), D(1), D(1), D(1), D(".75")])
