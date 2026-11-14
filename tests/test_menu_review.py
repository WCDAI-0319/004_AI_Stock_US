import unittest
from tools.review_expanded_menu import theme, select

class MenuReviewTests(unittest.TestCase):
    def test_identifiable_themes_and_unknown(self):
        self.assertEqual(theme('GDXJ'),theme('RING'))
        self.assertEqual(theme('URNM'),theme('URA'))
        self.assertEqual(theme('SHLD'),'DEFENSE')
        self.assertEqual(theme('JETS'),'AIRLINES')
        self.assertEqual(theme('NOTKNOWN'),'UNKNOWN')

    def test_unknown_and_closed_end_are_not_recommended(self):
        rows=[{'kind':'ETF','ticker':t,'rank':str(i),'industry':'X','bucket':'X'} for i,t in enumerate(['GDXJ','RING','NOTKNOWN','SHLD'],1)]
        rows += [{'kind':'STOCK','ticker':'DXYZ','rank':'1','industry':'Closed End Investments','bucket':'TECH'}, {'kind':'STOCK','ticker':'LLY','rank':'2','industry':'Drug Makers','bucket':'HEALTH'}]
        got=select(rows)
        self.assertEqual([x['ticker'] for x in got],['GDXJ','SHLD','LLY'])

    def test_rgcs_extreme_split_adjustment_is_not_recommended_while_unverified(self):
        rows=[{'kind':'STOCK','ticker':'RGC','rank':'1','industry':'Biotechnology','bucket':'HEALTH'},
              {'kind':'STOCK','ticker':'LLY','rank':'2','industry':'Drug Makers','bucket':'HEALTH'}]
        self.assertEqual([x['ticker'] for x in select(rows)],['LLY'])

if __name__=='__main__':unittest.main()
