from datetime import date, timedelta
from decimal import Decimal as D
import unittest

from tools.evaluate_watchlist_timing import Bar
from tools.replay_forward_pool import forecast, select


class ForwardPoolTest(unittest.TestCase):
    def test_training_excludes_opening_label_on_current_day(self):
        days = [date(2016,1,1)+timedelta(days=i) for i in range(290)]
        values = [Bar(D(20)+D(i)/100,D(20)+D(i)/100,D(1_000_000)) for i in range(290)]
        groups = {"XLK":"XLK"}
        base, _, provenance = forecast({"XLK":values},("XLK",),days,100,5,"ETF",groups)
        decision = next(d for d,p in provenance.items() if p==(20,12))
        i=days.index(decision)
        mutated=values.copy()
        mutated[i]=Bar(D(999),values[i].close,values[i].volume)
        changed,_,_=forecast({"XLK":mutated},("XLK",),days,100,5,"ETF",groups)
        self.assertEqual(base[decision],changed[decision])

    def test_sector_overlap_and_cost_hurdle(self):
        scores={"SMH":.03,"SOXX":.02,"XLI":.01}
        groups={"SMH":"XLK","SOXX":"XLK","XLI":"XLI"}
        self.assertEqual(select(scores,(),2,groups,lambda _:0,threshold=False)[0],("SMH","XLI"))
        self.assertEqual(select(scores,("SOXX",),1,groups,lambda _:.02,threshold=True)[0],("SOXX",))
