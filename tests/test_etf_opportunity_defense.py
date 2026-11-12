import unittest
from decimal import Decimal as D
from tools.replay_etf_opportunity_defense import choose_opportunities, holding_alarm, market_alarm, own_risk_policy, good_quality, make_policy, risk_cash_partition
from tools.evaluate_watchlist_timing import Bar
from datetime import date, timedelta
from pathlib import Path
import hashlib
import json


class OpportunityDefenseTests(unittest.TestCase):
    def test_relative_stock_gate_is_against_current_etf(self):
        scores={'A':D('.3'),'B':D('.21'),'C':D('.15')}
        self.assertEqual(choose_opportunities(scores,D('.2'),True),('A',))
        self.assertEqual(choose_opportunities(scores,D('.2'),False),('A','B'))

    def test_insufficient_holdings_is_unknown(self):
        self.assertIsNone(holding_alarm([D('-.10')]))
        self.assertTrue(holding_alarm([D('-.10'),D('-.06')]))
        self.assertFalse(holding_alarm([D('.03'),D('-.01')]))

    def test_holdings_are_weighted_and_market_requires_acceleration(self):
        self.assertFalse(holding_alarm([D('-.10'),D('-.01')],[D(1),D(9)]))
        self.assertTrue(holding_alarm([D('-.10'),D('-.01')],[D(9),D(1)]))
        self.assertTrue(market_alarm(D('-.025'),D(0)))
        self.assertFalse(market_alarm(D('-.025'),D('-.03')))

    def test_adjacent_opportunity_thresholds_are_distinct(self):
        scores={'A':D('.29')}
        self.assertEqual(choose_opportunities(scores,D('.2'),True,D('.08')),('A',))
        self.assertEqual(choose_opportunities(scores,D('.2'),True,D('.12')),())

    def test_risk_account_signal_uses_its_actual_holdings(self):
        observed=[]
        def base(day,info,previous,positions,monthly):
            observed.append(positions.copy())
            return ('QQQ',),{}, {'QQQ':D('.6')}, {'active_defense':bool(positions.get('X'))}
        def shadow(*args):
            return (),{}, {}, {'risk_multiplier':D('.5'),'source_asof':'2018-01-02'}
        _,_,weights,trace=own_risk_policy(base,shadow)(None,{},(),{'X':2},True)
        self.assertEqual(observed,[{'X':2}])
        self.assertEqual(weights,{'QQQ':D('.3')})
        self.assertTrue(trace['active_defense'])

    def test_quality_requires_available_fresh_filing_and_observed_positive_cash(self):
        day=date(2020,7,1)
        fact={'filed':date(2020,6,1),'growth':D('.1'),'margin':D('.1'),'status':'ELIGIBLE'}
        self.assertTrue(good_quality(fact,day))
        self.assertFalse(good_quality(None,day))
        self.assertFalse(good_quality({**fact,'filed':day},day))
        self.assertFalse(good_quality({**fact,'status':'NONPOSITIVE_FCF'},day))

    def test_monthly_core_does_not_reenter_after_midmonth_disqualification(self):
        dates=[date(2019,1,1)+timedelta(days=i) for i in range(270)]
        closes=[D(100)]*270;closes[259]=D(101);closes[260]=D(99);closes[261]=D(101)
        panel={'QQQ':[Bar(x,x,D(1000)) for x in closes],
               'SPY':[Bar(D(100),D(100),D(1000)) for _ in closes]}
        p=make_policy((False,False,False,False),panel,dates,core_review=True)
        info={'i':260,'rank':{},'facts':{},'trends':set(),'marks':{},'issuer_block':{}}
        self.assertEqual(p(dates[260],info,(),{},True)[2],{'QQQ':D(1)})
        info['i']=261;self.assertEqual(p(dates[261],info,(),{},False)[2],{})
        info['i']=262;self.assertEqual(p(dates[262],info,(),{},False)[2],{})

    def test_risk_cash_separates_volatility_budget_from_no_opportunity(self):
        result=risk_cash_partition(D(100),D(100),D(1),D('.5'),{},D(0),D(0))
        self.assertEqual(result['preopen']['defense'],D(50))
        self.assertEqual(result['preopen']['no_opportunity'],D(50))

    def test_saved_public_result_hashes_match_actual_bytes(self):
        root=Path(__file__).resolve().parents[1]/'RESULTS/us-c2-etf-core-stock-opportunity-defense-20261112'
        source=json.loads((root/'SOURCES.json').read_bytes())
        expected={'REPORT.md':source['report_sha256'],'ANNUAL.md':source['annual_sha256'],
                  'METRICS.json':source['metrics_sha256'],'SENSITIVITY_METRICS.json':source['sensitivity']['metrics_sha256'],
                  'EVENT_DIAGNOSTICS.json':source['event_diagnostics_sha256'],
                  'RISK_CASH_RECLASSIFICATION.json':source['risk_cash_reclassification_sha256']}
        for name,digest in expected.items():
            with self.subTest(name=name):self.assertEqual(hashlib.sha256((root/name).read_bytes()).hexdigest(),digest)


if __name__=='__main__':unittest.main()
