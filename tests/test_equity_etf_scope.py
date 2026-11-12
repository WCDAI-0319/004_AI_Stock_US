import unittest
from tools.replay_equity_etf_rotation import ETFS, prepare


class EquityScopeTests(unittest.TestCase):
    def test_non_equity_and_leveraged_products_are_excluded(self):
        self.assertEqual(len(ETFS), 17)
        self.assertTrue({'SPY', 'QQQ', 'SMH'} <= set(ETFS))
        self.assertFalse(set(ETFS) & {'BIL', 'IEF', 'TLT', 'GLD', 'SOXX', 'TQQQ', 'SQQQ'})


if __name__ == '__main__':
    unittest.main()
