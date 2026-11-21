from decimal import Decimal as D
import unittest

from tools.replay_approved_lly_cap import CappedBand, capped_weights, common_cap


class LLYCapTests(unittest.TestCase):
    def test_redistributes_only_excess(self):
        old={"LLY":D(".23"),"QQQ":D(".27"),"SMH":D(".26"),"ETN":D(".24")}
        self.assertEqual(capped_weights(old,D(".10")),
                         {"LLY":D(".10"),"QQQ":D(".335"),"SMH":D(".325"),"ETN":D(".24")})
        self.assertEqual(old["LLY"],D(".23"))

    def test_overweight_prior_close_overrides_a_skipped_month(self):
        audit=CappedBand(D(".10"))
        desired={"LLY":10,"QQQ":45,"SMH":45}
        pos={"LLY":11,"QQQ":45,"SMH":44}
        w={"LLY":D(".10"),"QQQ":D(".45"),"SMH":D(".45")}
        info={"marks":dict.fromkeys(w,D(1))}
        self.assertEqual(audit.plan(None,info,pos,desired,w,D(100),D(0),True),desired)
        self.assertTrue(audit.observe(None,[],[],D(0))["lly_forced_review"])
        self.assertEqual(audit.plan(None,info,desired,desired,w,D(100),D(0),True),desired)
        self.assertTrue(audit.observe(None,[],[],D(0))["skipped_month"])

    def test_alternate_threshold_uses_training_exposure_only(self):
        targets={"x":[D(".20")]*60,"y":[D(".12")]*60,"z":[D(".10")]*60}
        self.assertEqual(common_cap(targets)[0],D(".09"))
