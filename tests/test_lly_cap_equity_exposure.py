from datetime import date, timedelta
from decimal import Decimal as D
import unittest

from tools.replay_lly_cap_equity_exposure import scaled_weights, static_factor
from tools.replay_portfolio_risk_cycle import risk_path


class EquityExposureTests(unittest.TestCase):
    def test_proportional_exposure_keeps_the_stock_mix(self):
        self.assertEqual(scaled_weights({"QQQ":D(".6"),"SMH":D(".3"),"LLY":D(".1")},D(".75")),
                         {"QQQ":D(".45"),"SMH":D(".225"),"LLY":D(".075")})

    def test_training_ratio_uses_daily_base_exposure(self):
        self.assertEqual(static_factor([(D(".8"), D(".75")), (D(".4"), D(1))]), D(5)/6)

    def test_original_reentry_uses_five_consecutive_closes(self):
        start=date(2017,1,3)
        days=[start+timedelta(days=i) for i in range(8)]
        path=risk_path(dict(zip(days, (False, True, False, True, True, True, True, True))),D(".75"),5)
        self.assertEqual([path[d]["scale"] for d in days], [D(".75")]*7+[D(1)])
