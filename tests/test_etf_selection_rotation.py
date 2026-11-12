import unittest
from datetime import date
from decimal import Decimal as D

from tools.replay_etf_selection_rotation import admitted, buffer_select, make_policy, forward_pair, historical_choice, assert_quote_coverage


class ETFSelectionRotationTests(unittest.TestCase):
    def test_listing_warmup_gap_and_liquidity(self):
        self.assertFalse(admitted(date(2018,6,18),date(2018,6,19),300,D(10),D(20_000_000)))
        self.assertFalse(admitted(date(2019,6,1),date(2018,6,19),251,D(10),D(20_000_000)))
        self.assertTrue(admitted(date(2019,6,1),date(2018,6,19),252,D(10),D(20_000_000)))
        self.assertFalse(admitted(date(2019,6,1),date(2018,6,19),0,D(10),D(20_000_000)))
        self.assertFalse(admitted(date(2019,6,1),date(2018,6,19),300,D(10),D(9_999_999)))

    def test_buffer_keeps_top_four_and_requires_score_gap(self):
        scores={'C':D('.5'),'D':D('.4'),'A':D('.3'),'B':D('.2'),'E':D('.1')}
        self.assertEqual(buffer_select(('A','B'),scores,D('.05')),('A','B'))
        self.assertEqual(buffer_select(('A','E'),scores,D('.45')),('A','E'))
        self.assertEqual(buffer_select(('A','E'),scores,D('.05')),('A','C'))

    def test_confirmation_requires_two_weekly_reviews_and_five_completed_bad_closes(self):
        days=[date(2020,1,n) for n in (2,3,6,7,8,9,10)]
        p=make_policy('L','T',{days[0],days[2]},D('.05'))
        info={'scores':{'L':{'A':D('.4')}},'tradable':{'A'},'bad_trend':set(),'cap':D(1)}
        selected,_,_,_=p(days[0],info,(),{},True)
        self.assertEqual(selected,())
        selected,_,weights,_=p(days[2],info,selected,{},True)
        self.assertEqual(selected,('A',))
        self.assertEqual(sum(weights.values()),D('.5'))
        info['bad_trend']={'A'}
        for day in days[3:]:selected,_,_,_=p(day,info,selected,{},False)
        self.assertEqual(selected,('A',))
        selected,_,_,_=p(date(2020,1,13),info,selected,{},False)
        self.assertEqual(selected,())

    def test_future_event_window_is_diagnostic_and_end_missing_remains_unknown(self):
        self.assertIsNone(forward_pair([D(1),D(2)],[D(1),D(3)],0,5,D('.007')))
        r=forward_pair([D(100),D(110)],[D(100),D(105)],0,1,D('.01'))
        self.assertEqual(r['relative_return'],D('.05'))
        self.assertEqual(r['net_relative_return'],D('.04'))

    def test_weekly_review_does_not_bypass_five_day_trend_exit(self):
        days=[date(2020,1,n) for n in (2,6,13)]
        p=make_policy('L','T',set(days),D('.05'))
        info={'scores':{'L':{'A':D('.4')}},'all_scores':{'L':{'A':D('.4')}},
              'tradable':{'A'},'bad_trend':set(),'cap':D(1)}
        p(days[0],info,(),{},True)
        selected,_,_,_=p(days[1],info,(),{},True)
        info['scores']['L']={};info['bad_trend']={'A'}
        selected,_,_,_=p(days[2],info,selected,{},True)
        self.assertEqual(selected,('A',))

    def test_meta_choice_ignores_future_winner(self):
        def row(y,n):return {'day':date(y,12,31),'prior_nav':D(100),'nav':D(n)}
        accounts={'A':[row(2017,100),row(2018,110),row(2019,10000)],
                  'B':[row(2017,100),row(2018,120),row(2019,1)]}
        name,proof=historical_choice(accounts,date(2019,1,2))
        self.assertEqual(name,'B')
        self.assertLess(proof['last_observation'],date(2019,1,2))

    def test_full_exit_cannot_hide_missing_current_held_quote(self):
        row={'positions':{},'executions':[{'symbol':'XLRE','shares':-1}]}
        with self.assertRaises(ValueError):assert_quote_coverage(row,{'XLRE':1},{'XLRE':False})
        row={'positions':{},'executions':[]}
        with self.assertRaises(ValueError):assert_quote_coverage(row,{'XLRE':1},{'XLRE':False})


if __name__=='__main__':unittest.main()
