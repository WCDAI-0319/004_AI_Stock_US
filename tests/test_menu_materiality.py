import csv,unittest
from tools.close_menu_evidence import quarantine,OUT

class MenuMaterialityTest(unittest.TestCase):
    def test_evidence_is_not_backdated_to_other_period(self):
        self.assertFalse(quarantine('2024-H1','ARKF'))
        self.assertTrue(quarantine('2025-H1','ARKF'))
        self.assertTrue(quarantine('2024-H1','ARKW'))
        self.assertFalse(quarantine('2025-H2','SEZL'))

    def test_delivered_lists_preserve_raw_ranking_and_do_not_fill_user_choices(self):
        def rows(n):
            with (OUT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
        original={(r['period'],r['ticker']):r for r in rows('CANDIDATES_REVIEWED.csv')}
        for r in rows('FINAL_SUGGESTIONS.csv'):
            self.assertFalse(quarantine(r['period'],r['ticker']))
            self.assertEqual(r['return126'],original[(r['period'],r['ticker'])]['return126'])
        self.assertTrue(all(not r['user_fixed_candidates'] for r in rows('USER_SELECTION_TEMPLATE.csv')))

if __name__=='__main__':unittest.main()
