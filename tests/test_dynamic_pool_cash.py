"""Causal selection and separate cash clocks for the ETF/pool experiment."""
import unittest
from datetime import date
from decimal import Decimal as D

from tools.replay_dynamic_pool_cash import choose, cash_buckets, make_policy, CashObserver, cash_metrics, same_amounts, parking_policy, entry_delays


class DynamicPoolCashTests(unittest.TestCase):
    def test_correlation_excludes_near_duplicate_and_keeps_lower_ranked_sector(self):
        scores = {"NVDA":D(4),"SMH":D(3),"XLU":D(2)}
        result = choose(scores, {"NVDA":"XLK","SMH":"XLK","XLU":"XLU"},
                        {("NVDA","SMH"):D('.95')}, {})
        self.assertEqual(result, ('NVDA','XLU'))

    def test_no_financial_data_is_not_a_quality_pass(self):
        self.assertEqual(choose({'B':D(1),'A':D(1)}, {'A':'X','B':'Y'}, {}, {'B':True}), ('B','A'))

    def test_cash_defense_demand_residual_and_reservations_are_separate(self):
        x = cash_buckets(D(100),D(100),D('.5'),D('.3'),D(20),D(18))
        self.assertEqual(x['preopen'], {'defense':D(50),'no_opportunity':D(20),'target_demand':D(20),'sizing_residual':D(10)})
        self.assertEqual(x['at_submission'], {'reserved':D(18),'not_reserved':D(82)})
        self.assertEqual(sum(x['preopen'].values()),D(100))

    def test_defense_cannot_exceed_bank_available(self):
        x=cash_buckets(D(100),D(12),D('.5'),D('.3'),D(30),D(8))
        self.assertEqual(x['preopen']['defense'],D(12))
        self.assertEqual(sum(x['preopen'].values()),D(12))

    def test_volatility_defense_is_not_classed_as_missing_opportunity(self):
        observer=CashObserver(risk_control=True)
        observer.plan(date(2020,1,2),{'cap':D(1),'marks':{'SPY':D(10)}},
                      {},{'SPY':3},{'SPY':D('.3')},D(100),D(100),True)
        x=observer.observe(date(2020,1,2),[],[],D(100))
        self.assertEqual(x['preopen']['defense'],D(70))
        self.assertEqual(x['preopen']['no_opportunity'],D(0))

    def test_long_held_core_shares_do_not_resize_with_daily_nav(self):
        observer=CashObserver(core=True)
        info={'cap':D(1),'marks':{'SPY':D(10),'QQQ':D(10)}}
        first=observer.plan(date(2020,1,2),info,{}, {'SPY':25,'QQQ':25},
                            {'SPY':D('.25'),'QQQ':D('.25')},D(1000),D(1000),True)
        second=observer.plan(date(2020,1,3),info,{}, {'SPY':26,'QQQ':26},
                             {'SPY':D('.25'),'QQQ':D('.25')},D(1040),D(1000),False)
        self.assertEqual(first,second)

    def test_fill_preserves_g_cap_and_does_not_use_ineligible_broad_etf(self):
        policy=make_policy(False,True,True,False,{'A'}, {'A':'X','SPY':'BROAD'}, {date(2020,1,2)})
        info={'scores':{'A':D(3)},'trends':{'A'},'facts':{},'quality':{},'correlations':{},
              'cap':D('.5'),'issuer_block':{},'volatility':{'A':D('.2')},'eligible':{'A'}}
        _,_,weights,trace=policy(date(2020,1,2),info,(),{},True)
        self.assertEqual(sum(weights.values()),D('.5')/3)
        self.assertEqual(trace['fill_symbols'],())
        info['scores']['SPY']=D(2);info['eligible'].add('SPY');info['trends'].add('SPY')
        _,_,weights,trace=policy(date(2020,1,3),info,('A',),{},False)
        self.assertLessEqual(sum(weights.values()),D('.5'))
        self.assertIn('SPY',weights)

    def test_stock_only_fill_never_introduces_etf(self):
        policy=make_policy(False,False,True,False,{'A'}, {'A':'X','SPY':'BROAD'}, {date(2020,1,2)})
        info={'scores':{'A':D(3),'SPY':D(2)},'trends':{'A','SPY'},'facts':{},'quality':{},
              'correlations':{},'cap':D('.5'),'issuer_block':{},'volatility':{'A':D('.2')},'eligible':{'A','SPY'}}
        _,_,weights,_=policy(date(2020,1,2),info,(),{},True)
        self.assertEqual(weights,{'A':D('.5')})

    def test_legacy_allocation_is_not_assumed_to_have_new_cash_partition(self):
        row={'allocation':{'old_diagnostic':1},'cash':D(10),'pending':[],
             'nav':D(100),'exposure':D('.9')}
        result=cash_metrics([row])
        self.assertEqual(result['amount_days']['preopen'],{})
        self.assertEqual(result['amount_days']['end']['bank_cash'],D(10))
        self.assertIsNone(result['released_reservation_amount_days'])

    def test_cash_reconstruction_tolerates_decimal_sum_order_but_not_missing_money(self):
        self.assertTrue(same_amounts({'x':D(1)},{'x':D(1)+D('1e-22')}))
        self.assertFalse(same_amounts({'x':D(1)},{'x':D('1.000001')}))
        self.assertFalse(same_amounts({'x':D(1)},{'y':D(1)}))

    def test_parking_uses_only_vacant_slots_and_requires_past_liquidity(self):
        def base(*args):return ('A',),{}, {'A':D('.3')}, {'intended_cap':D('.5')}
        policy=parking_policy(base)
        _,_,weights,trace=policy(None,{'parking_eligible':True},(),{},True)
        self.assertEqual(weights,{'A':D('.3'),'BIL':D('.2')})
        _,_,weights,_=policy(None,{'parking_eligible':False},(),{},True)
        self.assertNotIn('BIL',weights)

    def test_core_fill_and_parking_preserve_volatility_defense_with_full_slots(self):
        groups={'A':'X','B':'Y','C':'Z','SPY':'BROAD','QQQ':'BROAD'}
        day=date(2020,1,2)
        info={'scores':{'A':D(3),'B':D(2),'C':D(1),'SPY':D('.5')},
              'trends':{'A','B','C','SPY'},'quality':{},'correlations':{},'cap':D(1),
              'issuer_block':{},'volatility':dict.fromkeys(('A','B','C'),D('.60')),
              'parking_eligible':True,'marks':dict.fromkeys(groups,D(10))}
        for fill in (False,True):
            policy=parking_policy(make_policy(True,True,fill,True,{'A','B','C'},groups,{day}))
            _,_,weights,trace=policy(day,info,(),{},True)
            self.assertLessEqual(sum(weights.values()),D('.7')+D('1e-24'))
            self.assertLessEqual(weights.get('BIL',D(0)),D('1e-24'))
            observer=CashObserver(core=True)
            observer.plan(day,info,{},dict.fromkeys(weights,0),weights,D(100),D(100),True)
            self.assertAlmostEqual(observer.pre[2],D('.7'))

    def test_matched_entry_delay_uses_actual_fill_sessions_and_reports_missing_fill(self):
        def row(day,fill):
            return {'day':day,'positions':{'A':int(fill)},'policy_trace':{'ranked_holdings':['A']},
                    'executions':[{'symbol':'A','shares':int(fill)}]}
        days=[date(2020,1,i) for i in (2,3)]
        result=entry_delays([row(days[0],True),row(days[1],False)],
                            [row(days[0],False),row(days[1],True)])
        self.assertEqual(result['both_filled'],1)
        self.assertEqual(result['max_extra_fill_sessions'],1)
        result=entry_delays([row(days[0],True),row(days[1],False)],
                            [row(days[0],False),row(days[1],False)])
        self.assertEqual(result['control_filled_other_unfilled'],1)


if __name__=='__main__': unittest.main()
