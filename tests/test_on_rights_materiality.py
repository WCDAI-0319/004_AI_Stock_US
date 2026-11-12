import unittest
from decimal import Decimal as D
from tools.measure_gehc_event import event_overnight

class RightsMaterialityTest(unittest.TestCase):
    def test_mother_and_child_price_without_double_count(self):
        result=event_overnight(D('100'),D('80'),D('100'),D('80'),D('60'),D(1)/3,D('.25'),D('100000'))
        self.assertLess(abs(result['difference_in_account_nav_fraction']-D('.05')),D('1e-25'))
        self.assertLess(abs(result['difference_in_usd_at_open_proxy_scale']-D('5000')),D('1e-20'))
    def test_no_prior_exposure_means_no_overnight_right(self):
        result=event_overnight(D('100'),D('80'),D('100'),D('80'),D('60'),D(1)/3,D(0),D('100000'))
        self.assertEqual(result['difference_in_usd_at_open_proxy_scale'],D(0))
    def test_adjusted_proxy_already_reflects_entire_child(self):
        result=event_overnight(D('100'),D('100'),D('100'),D('80'),D('60'),D(1)/3,D('.25'),D('100000'))
        self.assertLess(abs(result['difference_in_usd_at_open_proxy_scale']),D('1e-20'))
if __name__=='__main__':unittest.main()
