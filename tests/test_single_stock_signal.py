from datetime import date
from decimal import Decimal as D
import unittest

from tools.evaluate_watchlist_timing import Bar
from tools.replay_single_stock_signal import fit, make_rows, predict


class SingleStockSignalTest(unittest.TestCase):
    def test_label_does_not_cross_training_and_validation(self):
        sessions=[date(2017,12,29),date(2018,1,2),date(2018,1,3),date(2019,1,2),date(2019,1,3)]
        values=[Bar(D(20+i),D(20+i),D(100)) for i in range(len(sessions))]
        data={d:{"AAA":{}} for d in sessions}
        rows=list(make_rows(sessions,{"AAA":values},data,1,0))
        self.assertIsNone(rows[0]["return"])
        self.assertIsNotNone(rows[1]["return"])
        self.assertIsNone(rows[2]["return"])
        self.assertIsNone(rows[-1]["return"])

    def test_ridge_preserves_unpenalized_intercept_and_uses_own_features(self):
        rows=[{"x":(x, None), "return":.02+.01*x} for x in (-1,0,1)]
        model=fit(rows,(0,))
        self.assertAlmostEqual(predict(model,(0,None)),.02)
        self.assertGreater(predict(model,(1,None)),.02)
        self.assertLess(predict(model,(1,None)),.03)
