import unittest
from collections import defaultdict
from datetime import date
from decimal import Decimal as D

from CODE.gim_satellite_inputs import CFO, select_financial, top_quality
from tools.replay_gim_satellite import exposure_path, target_weights


class SatelliteResearch(unittest.TestCase):
    def test_filing_is_visible_from_next_calendar_day_and_compares_same_accession(self):
        filed = date(2021, 11, 1)
        a, b = date(2021, 1, 1), date(2021, 9, 30)
        c, d = date(2020, 1, 1), date(2020, 9, 30)
        facts = defaultdict(set)
        for tag, start, end, amount in ((CFO[1], a, b, 40), (CFO[1], c, d, 20),
                                        ("SalesRevenueNet", a, b, 120), ("SalesRevenueNet", c, d, 100),
                                        ("CapitalExpendituresOfPublicUtility", a, b, 10),
                                        ("OtherCapitalExpenditures", a, b, 6)):
            facts[tag, start, end].add(D(amount))
        records = {"original": (filed, "10-Q", facts),
                   "later": (date(2022, 1, 10), "10-Q", {})}
        self.assertIsNone(select_financial(records, filed))
        record = select_financial(records, date(2021, 11, 2))
        self.assertEqual((record["accession"], record["growth"], record["margin"]),
                         ("original", D(".20"), D(".20")))

    def test_missing_quality_falls_back_to_same_sector_etf(self):
        pool = {"XLK": ["A", "B"], "XLI": ["C"], "XLU": ["D"]}
        rows = {"A": {"status": "ELIGIBLE", "growth": D(1), "margin": D(".2"), "value": None},
                "B": {"status": "NONPOSITIVE_FCF"}}
        self.assertEqual(target_weights("quality", pool, rows),
                         {"SPY": D(".70"), "A": D(".10"), "XLI": D(".10"), "XLU": D(".10")})
        self.assertIsNone(top_quality({"B": rows["B"]}, False))

    def test_unknown_retains_cap_and_resets_reentry(self):
        risk = {1: (True, 8, 1, D(35), D(".55")), 2: (False, 4, 5, D(20), D(".2")),
                3: (False, 4, 5, D(20), None), 4: (False, 4, 5, D(20), D(".2")),
                5: (False, 4, 5, D(20), D(".2"))}
        self.assertEqual(exposure_path(risk, "exit2"),
                         {1: (D(0), False), 2: (D(0), False), 3: (D(0), True),
                          4: (D(0), False), 5: (D(1), False)})
        self.assertEqual(exposure_path(risk, "half2")[1], (D(".5"), False))
        self.assertEqual(exposure_path(risk, "no_credit")[3], (D(1), False))
