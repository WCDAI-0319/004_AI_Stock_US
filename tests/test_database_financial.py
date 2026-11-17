import unittest
from datetime import date
from tools.database_financial import select_contexts
class ForeignFinancialTests(unittest.TestCase):
    def rows(self):
        r=[]
        for tag,val in [('Revenue',100),('CashFlowsFromUsedInOperatingActivities',40),('PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities',10)]:
            r.append({'tag':tag,'unit':'TWD','context':{'filed':'2024-04-20','form':'20-F','accn':'a','start':'2023-01-01','end':'2023-12-31','val':val}})
        r.append({'tag':'Revenue','unit':'TWD','context':{'filed':'2024-04-20','form':'20-F','accn':'a','start':'2022-01-01','end':'2022-12-31','val':80}});return r
    def test_annual_foreign_currency_is_comparable_but_not_backdated(self):
        self.assertIn('UNKNOWN',select_contexts(self.rows(),date(2024,3,31))['status'])
        a=select_contexts(self.rows(),date(2024,6,30));self.assertEqual(a['status'],'ELIGIBLE');self.assertEqual(a['unit'],'TWD');self.assertEqual(a['period_kind'],'ANNUAL')
        self.assertEqual(select_contexts(self.rows(),date(2024,12,31))['status'],'MISSING_OR_STALE')
    def test_noncomparable_capex_not_filled_zero(self):
        r=self.rows();r[2]['unit']='USD';self.assertIn('MISSING',select_contexts(r,date(2024,6,30))['status'])
