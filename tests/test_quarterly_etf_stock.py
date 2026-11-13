import unittest
from decimal import Decimal as D
from tools.replay_quarterly_etf_stock import choose_stock, target_weights, make_policy
from datetime import date, timedelta
from types import SimpleNamespace

class QuarterSatelliteTests(unittest.TestCase):
    def test_selects_highest_positive_63_day_score_with_stable_tie(self):
        self.assertEqual(choose_stock({'B':D('.4'),'A':D('.4'),'C':D('-.1')},{'A','B','C'}),('A',))
        self.assertEqual(choose_stock({'C':D('-.1')},{'C'}),())
    def test_asof_financial_gate_and_trend_exit(self):
        sessions=[date(2016,1,1)+timedelta(days=i) for i in range(230)]
        bars=[SimpleNamespace(close=D('10'),volume=D('2000000')) for _ in sessions]
        bars[219]=SimpleNamespace(close=D('14'),volume=D('2000000'))
        panel={'A':bars};day=sessions[220]
        info={'i':220,'trends':{'A'},'marks':{'A':D('14')},'issuer_block':{},
              'facts':{'A':{'filed':day,'status':'ELIGIBLE','growth':D('.1'),'margin':D('.1')}}}
        p=make_policy(panel,sessions,{'A':sessions[200]},True)
        self.assertEqual(p(day,info,(),{},True)[2],{'QQQ':D(1)})
        info['facts']['A']['filed']=day-timedelta(days=1)
        self.assertEqual(p(day,info,(),{},True)[2],{'QQQ':D('.8'),'A':D('.2')})
        info['trends']=set()
        self.assertEqual(p(day,info,(),{},False)[2],{'QQQ':D(1)})
    def test_financial_filter_and_core_allocation(self):
        self.assertEqual(choose_stock({'A':D('.4'),'B':D('.2')},{'B'}),('B',))
        self.assertEqual(target_weights(()),{'QQQ':D(1)})
        self.assertEqual(target_weights(('B',)),{'QQQ':D('.8'),'B':D('.2')})
if __name__=='__main__':unittest.main()
