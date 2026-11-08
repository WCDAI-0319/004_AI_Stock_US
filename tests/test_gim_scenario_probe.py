import unittest
from decimal import Decimal as D
from CODE.gim_scenario_probe import decision


class Scenarios(unittest.TestCase):
    def test_confirmed_event_limits_satellite(self):
        self.assertEqual(decision(D("1"),"confirmed","high",D(".05"))["satellite_max"],D(".05"))

    def test_market_cap_controls_total(self):
        a=decision(D(".5"),"clear","high")
        self.assertLessEqual(a["core"]+a["satellite_max"],D(".5"))

    def test_unknown_event_pauses_additions(self):
        self.assertFalse(decision(D("1"),"unknown","high")["new_satellite_buy"])

    def test_recovery_does_not_erase_event_cap(self):
        self.assertEqual(decision(D("1"),"confirmed","high",D(".1"))["satellite_max"],D(".1"))

    def test_missing_confirmed_cap_fails_closed(self):
        with self.assertRaises(ValueError):
            decision(D("1"),"confirmed","high")


if __name__=="__main__":
    unittest.main()
