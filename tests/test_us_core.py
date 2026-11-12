from decimal import Decimal as D
import unittest
from datetime import date,timedelta
from types import SimpleNamespace
from tools.validate_us_core import risk_scale, windows, fifo_quality, target_policy

class CoreValidationTest(unittest.TestCase):
    def test_risk_rule_never_borrows_and_uses_supplied_past_returns(self):
        self.assertEqual(risk_scale([D(0)]*63,D(".12")),D(1))
        self.assertEqual(risk_scale([D(".001")]*63,D(".12")),D(1))
        scale=risk_scale([D(".02"),D("-.02")]*32,D(".12"))
        self.assertGreater(scale,D(0))
        self.assertLess(scale,D(".4"))
        self.assertEqual(windows(108,36),list(range(73)))

    def test_fifo_uses_actual_fill_costs_and_reports_remaining_position(self):
        rows=[{"executions":[{"symbol":"X","shares":10,"price":D(10),"fee":D(1)}]},
              {"executions":[{"symbol":"X","shares":-4,"price":D(12),"fee":D(".5")}]}]
        result=fifo_quality(rows)
        self.assertEqual(result["closed_pairs"],1)
        self.assertEqual(result["open_units"],6)
        self.assertEqual(result["positive_fraction"],1)
        self.assertAlmostEqual(result["median_net_return"],D("7.1")/D("40.4"))

    def test_same_day_shadow_outcome_cannot_change_preopen_weights(self):
        sessions=tuple(date(2016,10,1)+timedelta(days=i) for i in range(150))
        rows=[{"day":d,"nav":D(100),"prior_nav":D(100),"positions":{"SPY":10}} for d in sessions[63:]]
        panel={"SPY":[SimpleNamespace(close=D(10)) for _ in sessions]}
        day=rows[65]["day"]
        info={"i":128,"marks":{"SPY":D(10)}}
        policy,trace=target_policy(rows,sessions,panel,D(".12"))
        before=policy(day,info,(),{},True)
        rows[65]["nav"]=D(9000)
        rows[65]["positions"]={"SPY":900}
        policy2,_=target_policy(rows,sessions,panel,D(".12"))
        after=policy2(day,info,(),{},True)
        self.assertEqual(before,after)
        self.assertLess(trace[-1]["asof"],day)

if __name__=="__main__":
    unittest.main()
