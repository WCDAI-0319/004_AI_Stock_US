import unittest
from decimal import Decimal
from tools.attribute_nine_stock import summarize
from tools.export_nine_stock_comparison import summary_windows

class SavedLedgerAttributionTest(unittest.TestCase):
    def test_pnl_fees_and_missed_order_are_not_double_counted(self):
        row={'day':'2017-01-03','pnl':{'MU':'10'},'positions':{'MU':1},
             'executions':[{'symbol':'MU','shares':1,'price':'100','commission':'1','section31':'0','slippage':'.1'},
                           {'symbol':'NVDA','shares':0,'status':'LIMIT_MISS'}],
             'excluded':[{'symbol':'NVDA','reason':'NO_BUYING_POWER'}],
             'rank':{'MU':'1'},'selected':['MU'],'cash':'10','buying_power':'5',
             'pending':[['2017-01-05','-2']],'prior_nav':'100','nav':'110'}
        a=summarize([row]);self.assertEqual(a[0]['2017']['MU'],Decimal('10'))
        self.assertEqual(a[7]['commission'],Decimal('1'));self.assertEqual(a[8][('2017','NVDA','LIMIT_MISS')],1)
        self.assertEqual(a[9][('2017','MU')],Decimal('100'));self.assertEqual(a[-1]['signed_pending_mean'],Decimal('-2'))
        row['nav']='111'
        with self.assertRaisesRegex(ValueError,'does not reconcile'): summarize([row])
    def test_saved_36_month_windows_are_summarized(self):
        v=summary_windows([{'net_return':'-.1'},{'net_return':'.3'}])
        self.assertEqual(v['count'],2)
        self.assertEqual(v['median_net_return'],Decimal('.1'))
        self.assertEqual(v['positive_fraction'],Decimal('.5'))
        self.assertEqual(v['worst_net_return'],Decimal('-.1'))
    def test_holdout_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'outside research window'):
            summarize([{'day':'2026-01-02'}])
if __name__=='__main__':unittest.main()
