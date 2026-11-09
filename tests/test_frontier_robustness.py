from datetime import date,timedelta
from decimal import Decimal as D
import unittest

from CODE.cash_ledger import public_fee
from tools.replay_fubon_buying_power import BrokerExecution
from tools.replay_frontier_robustness import window_metrics, nav_error_for_mdd_tie


class FrontierRobustnessTest(unittest.TestCase):
    def test_fee_pressure_flows_to_execution_and_sizing(self):
        start=date(2025,3,3)
        days=[start+timedelta(days=i) for i in range(12) if (start+timedelta(days=i)).weekday()<5]
        execution=BrokerExecution(days,days,"B_PHASE",commission_bps=50)
        execution.book.advance(start)
        fees=[D(0),D(0)]
        fills,_=execution.rebalance({"QQQ":D(1)},set(),{"QQQ":D(100)},fees,0,priority=False,retry=False)
        self.assertEqual(fills[0]["units"],995)
        self.assertEqual(fees[0],D("497.50"))
        self.assertEqual(public_fee(D(10000),True,D("20.60"),commission_bps=50),(D(50),D(".21")))

    def test_window_uses_existing_boundary_and_censors_unrecovered(self):
        days=[None]+[date(2017,1,day) for day in range(3,8)]
        nav=[D(x) for x in (100,150,130,120,150,140)]
        window=window_metrics(nav,days,1,3)
        self.assertEqual(window["return"],D(0))
        self.assertEqual(window["mdd"],D("-.2"))
        self.assertEqual(window["recovery_sessions"],3)
        self.assertIsNone(window_metrics(nav,days,1,2)["recovery_sessions"])

    def test_symmetric_nav_error_threshold(self):
        self.assertAlmostEqual(nav_error_for_mdd_tie(D("-.20"),D("-.25")),D(".05")/D("1.55"),places=25)


if __name__=="__main__":
    unittest.main()
