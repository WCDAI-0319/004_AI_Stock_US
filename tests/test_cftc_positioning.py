import unittest
from datetime import date, timedelta
from decimal import Decimal as D

from CODE.cftc_positioning import CODES, Signal, available, cutoff, signals
from tools.replay_institutional_g import overlay


class PublicationClockTest(unittest.TestCase):
    def test_special_release_and_shutdown(self):
        self.assertEqual(cutoff(date(2023,1,31)),date(2023,2,24))
        self.assertEqual(cutoff(date(2025,9,30)),date(2025,11,19))
        self.assertEqual(cutoff(date(2025,12,23)),date(2025,12,31))
        self.assertIsNone(cutoff(date(2019,1,8)))
        self.assertGreaterEqual(cutoff(date(2017,3,28)),date(2017,4,4))
        self.assertGreaterEqual(cutoff(date(2019,3,26)),date(2019,4,3))

    def test_strict_next_open_and_staleness(self):
        s = Signal(date(2020,3,3),date(2020,2,4),date(2020,3,11),(D(".02"),D(".03")),(D(0),D(0)))
        days = tuple(date(2020,3,d) for d in (10,11,12,13,17,18))
        self.assertEqual(list(available(days,[s]).values()),[None,None,s,s,s,None])
        self.assertEqual(list(available(days,[s],lag=1).values()),[None,None,None,s,s,None])

    def test_both_reference_reports_have_to_be_available(self):
        start = date(2023,1,31)
        weeks = [start+timedelta(days=7*i) for i in range(5)]
        positions = {(d,c):(100,40+i,20,20,30) for i,d in enumerate(weeks) for c in CODES}
        s, = signals(weeks,positions)
        self.assertEqual(s.anchor,start)
        self.assertEqual(s.cutoff,date(2023,3,14))
        self.assertEqual(s.asset_changes,(D(".04"),D(".04")))


class ExposureOverlayTest(unittest.TestCase):
    def test_step_requires_risk_clearance_and_source(self):
        days = tuple(date(2020,5,d) for d in (1,4,5,6,7,8))
        sig = Signal(date(2020,4,28),date(2020,3,31),date(2020,5,4),(D(".02"),D(".02")),(D(0),D(0)))
        base = dict(zip(days,[(D(".5"),False),(D(".5"),False),(D(".5"),False),(D(".5"),True),
                              (D(".5"),False),(D(1),False)]))
        risks = dict.fromkeys(days,(False,3,5,D(20),D(".10")))
        risks[days[3]] = False,3,5,None,None
        flow = {d:sig for d in days[1:5]}
        del flow[days[4]]
        prices = dict.fromkeys(days,(D(".01"),True,False))
        got = overlay(base,risks,flow,prices,"joint",D(".005"))
        self.assertEqual([cap for cap,_ in got.values()],list(map(D,(".5",".75",".75",".75",".5","1"))))
