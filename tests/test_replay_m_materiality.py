from datetime import date
from decimal import Decimal as D
import unittest

from tools.replay_m_materiality import candidate, capped_weights, terminal_stress, stock_fraction


class MaterialityTest(unittest.TestCase):
    def setUp(self):
        self.cur = (date(2020, 1, 1), date(2020, 9, 30))
        self.old = (date(2019, 1, 1), date(2019, 9, 30))
        self.day = date(2021, 1, 4)
        self.filed = date(2020, 10, 20)
        self.gap = {"status": "MISSING_COMPARABLE", "accession": "x",
                    "filed": self.filed, "start": self.cur[0], "period": self.cur[1]}
        self.facts = {}
        for tag, pair in (("NetCashProvidedByUsedInOperatingActivities", (80, 70)),
                          ("PaymentsToAcquirePropertyPlantAndEquipment", (20, 15)),
                          ("RevenueFromContractWithCustomerIncludingAssessedTax", (200, 100))):
            for period, value in zip((self.cur, self.old), pair):
                self.facts[(tag, *period)] = {D(value)}

    def test_candidate_uses_same_filing_periods_and_positive_fcf(self):
        got = candidate(self.gap, (self.filed, "10-Q", self.facts), self.day)
        self.assertEqual(got["values"]["cfo"], [D(80), D(70)])
        self.assertEqual(got["margin"], D(".3"))
        self.assertEqual(got["growth"], D(1))
        self.assertIsNone(candidate(self.gap, (self.filed, "10-Q", self.facts), self.filed))

    def test_conflicting_or_mismatched_scope_cannot_pass(self):
        self.facts[("NetCashProvidedByUsedInOperatingActivitiesContinuingOperations", *self.cur)] = {D(70)}
        self.assertIsNone(candidate(self.gap, (self.filed, "10-Q", self.facts), self.day))
        del self.facts[("NetCashProvidedByUsedInOperatingActivitiesContinuingOperations", *self.cur)]
        self.facts[("RevenueFromContractWithCustomerIncludingAssessedTax", *self.old)].add(D(120))
        self.assertIsNone(candidate(self.gap, (self.filed, "10-Q", self.facts), self.day))

    def test_exposure_and_terminal_stress(self):
        self.assertEqual(stock_fraction(8, 10), D(".8"))
        self.assertEqual(stock_fraction(0, 0), D(0))
        self.assertEqual(terminal_stress(D(100), 2, D(".10"), D(".50")), D("90.25"))

    def test_stock_budget_matches_controls_even_with_a_missing_financial(self):
        pool = {"XLK": ["A", "B"], "XLI": ["C"], "XLU": []}
        unavailable = {"XLK": [], "XLI": [], "XLU": []}
        evidence = {"A": {"status": "ELIGIBLE", "growth": D(1), "margin": D(1)},
                    "B": None, "C": {"status": "NONPOSITIVE_FCF"}}
        for style in ("quality", "equal", "liquidity"):
            weights = capped_weights(style, pool, unavailable, self.day, evidence, evidence)
            self.assertEqual(weights.get("A", 0) + weights.get("B", 0), D(".05"))
            self.assertEqual(weights.get("C", 0), D(0))
            self.assertEqual(sum(weights.values()), D(1))
