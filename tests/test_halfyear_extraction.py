import unittest
from tools.extract_halfyear_rankings import events,snapshot

class HalfyearExtractionTest(unittest.TestCase):
    def test_selection_does_not_imply_fill_or_ownership(self):
        previous={'day':'2023-12-29','positions':{'OLD':7}}
        current={'day':'2024-01-02','asof':'2023-12-29','selected':['NEW'],'positions':{'OLD':3},
                 'executions':[{'symbol':'NEW','shares':0,'status':'LIMIT_MISS','remainder':5},
                               {'symbol':'OLD','shares':-4,'status':'PARTIAL','remainder':-3}],
                 'excluded':[]}
        r,p=snapshot([previous,current],'2024-01-02')
        new=events(r,p,'NEW');old=events(r,p,'OLD')
        self.assertTrue(new['model_selected']);self.assertEqual(new['fill_buy_shares'],0)
        self.assertEqual(new['held_after_shares'],0);self.assertEqual(new['unfilled_shares'],5)
        self.assertFalse(old['model_selected']);self.assertEqual(old['held_after_shares'],3)
        self.assertEqual(old['fill_sell_shares'],4);self.assertEqual(old['unfilled_shares'],3)
    def test_rejects_noncausal_asof(self):
        with self.assertRaisesRegex(ValueError,'noncausal'):
            snapshot([{'day':'2023-12-29'},{'day':'2024-01-02','asof':'2024-01-02'}],'2024-01-02')
if __name__=='__main__':unittest.main()
