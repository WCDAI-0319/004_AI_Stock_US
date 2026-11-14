import unittest
from decimal import Decimal as D
from tools.build_expanded_menu import etf_allowed, recommend, cutoff_history, stock_bucket, theme_bucket

class ExpandedMenuTests(unittest.TestCase):
    def test_etf_excludes_bonds_inverse_and_soxx(self):
        self.assertFalse(etf_allowed('SOXX','iShares Semiconductor ETF','',''))
        self.assertFalse(etf_allowed('BAD','Daily 3x Semiconductor Bull ETF','EQUITY','3x'))
        self.assertFalse(etf_allowed('BIL','Treasury Bill ETF','FIXED_INCOME','1x'))
        self.assertTrue(etf_allowed('SMH','VanEck Semiconductor ETF','',''))
    def test_recommendation_uses_only_top20_and_respects_overlap(self):
        etfs=[{'ticker':'QQQ','bucket':'NASDAQ100','rank':1}, {'ticker':'QQQM','bucket':'NASDAQ100','rank':2}, {'ticker':'SMH','bucket':'SEMICONDUCTOR','rank':3}]
        stocks=[{'ticker':'NVDA','sector_key':'TECH','bucket':'SEMICONDUCTOR','rank':1}, {'ticker':'LLY','sector_key':'HEALTH','bucket':'HEALTH','rank':2}]
        picked=recommend(etfs,stocks)
        self.assertEqual([x['ticker'] for x in picked],['QQQ','SMH','LLY'])
    def test_biotechnology_is_health_not_technology(self):
        self.assertEqual(stock_bucket('Health Care','Biotechnology'),'HEALTH')
        self.assertEqual(stock_bucket('Technology','Semiconductors'),'SEMICONDUCTOR')
    def test_internet_and_tech_funds_share_technology_bucket(self):
        self.assertEqual(theme_bucket('ARK Next Generation Internet ETF'),'TECH')
        self.assertEqual(theme_bucket('iShares Global Tech ETF'),'TECH')
    def test_cutoff_does_not_include_future_data(self):
        self.assertEqual(cutoff_history([('2025-06-30',D('1')),('2025-07-01',D('2'))],'2025-06-30'),[('2025-06-30',D('1'))])
if __name__=='__main__':unittest.main()
