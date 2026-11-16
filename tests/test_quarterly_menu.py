import unittest
from decimal import Decimal as D
from io import BytesIO
from zipfile import ZipFile
from tools.quarterly_selection import read_prices,percentiles,net_label,calendar_windows,combined,recommend

class QuarterlyMenuTests(unittest.TestCase):
    def test_reader_stops_at_holdout_boundary(self):
        memory=BytesIO()
        with ZipFile(memory,'w') as z:z.writestr('x','<TICKER>,<PER>,<DATE>,<TIME>,<OPEN>,<HIGH>,<LOW>,<CLOSE>,<VOL>,<OPENINT>\nX,D,20251231,000000,1,2,1,2,3,0\nX,D,20260102,000000,999,999,999,999,999,0\n')
        with ZipFile(memory) as z: self.assertEqual(list(read_prices(z,'x')),['20251231'])
    def test_percentiles_ties_and_asset_class_scale(self):
        self.assertEqual(percentiles({'a':D(1),'b':D(2),'c':D(2)}),{'a':D(0),'b':D('.5'),'c':D('.5')})
        self.assertEqual(percentiles({'e':D(2),'f':D(3)})['f'],D(1))
    def test_net_label_charges_both_legs(self):
        gross,net=net_label(D(100),D(100),'20241231',25)
        self.assertEqual(gross,0);self.assertLess(net,D('-.0069'));self.assertGreater(net,D('-.0072'))
    def test_last_quarter_cannot_exit_in_2026(self):
        days=['20231229','20250930','20251001','20251231','20260102']
        w=calendar_windows(days)['2025Q4'];self.assertEqual(w['cutoff'],'20250930');self.assertIsNone(w['exit'])
    def test_combined_ranks_normalize_classes_before_merging(self):
        rows=[{'ticker':'S1','kind':'STOCK','return126':D(100)}, {'ticker':'S2','kind':'STOCK','return126':D(99)}, {'ticker':'E1','kind':'ETF','return126':D(2)}, {'ticker':'E2','kind':'ETF','return126':D(1)}]
        self.assertEqual([r['ticker'] for r in combined(rows)],['E1','S1','E2','S2'])
    def test_no_five_etf_quota_and_unknown_is_not_diversification(self):
        rows=[{'ticker':str(i),'kind':'ETF','review_theme':t,'industry':'Fund','financial_observed':False} for i,t in enumerate(['TECH','HEALTH','AIRLINES','FINTECH','GOLD_MINERS','URANIUM','UNKNOWN'])]
        picked,reasons=recommend(rows)
        self.assertEqual(len(picked),6);self.assertIn('未知',reasons['6'])
if __name__=='__main__':unittest.main()
