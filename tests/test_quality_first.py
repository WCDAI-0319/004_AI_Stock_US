import unittest
from decimal import Decimal as D
from tools.quality_first import quality,rank_rows,choose
class QualityFirstTests(unittest.TestCase):
    def test_unknown_never_passes_quality_and_etf_has_separate_gate(self):
        self.assertFalse(quality({'kind':'STOCK','financial_observed':False},'Q1'))
        self.assertTrue(quality({'kind':'ETF'},'Q1'))
    def test_negative_fcf_is_observed_but_not_positive_quality(self):
        row={'kind':'STOCK','financial_observed':True,'financial_status':'NONPOSITIVE_FCF','fcf_margin':D(-1),'growth':D(1)}
        self.assertTrue(quality(row,'OBS'));self.assertFalse(quality(row,'Q1'))
    def test_growth_extra_gate_is_not_implicit_in_basic_gate(self):
        row={'kind':'STOCK','financial_observed':True,'financial_status':'ELIGIBLE','fcf_margin':D('.1'),'growth':D('-.1')}
        self.assertTrue(quality(row,'Q1'));self.assertFalse(quality(row,'Q2'))
    def test_same_raw_scale_not_asset_percentile(self):
        rows=[{'kind':'ETF','ticker':'E','return126':D('.1')},{'kind':'STOCK','ticker':'S','return126':D('.2')}]
        self.assertEqual(rank_rows(rows,'M1')[0]['ticker'],'S')
if __name__=='__main__':unittest.main()
