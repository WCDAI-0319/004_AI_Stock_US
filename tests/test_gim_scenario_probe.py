import unittest
from decimal import Decimal as D

from CODE.gim_scenario_probe import allocation


class Scenarios(unittest.TestCase):
    targets = {"XLV": D(".70"), "LLY": D(".15"), "UNRELATED": D(".15")}
    core = {"XLV"}

    def run_case(self, cap="1", policy="proportional", event=None, quality=None):
        return allocation(D(cap), self.targets, self.core, policy, event, quality)

    def test_defense_choices_are_explicit(self):
        core_first, _, _ = self.run_case(".5", "core_first")
        self.assertEqual(core_first, {"XLV": D(".5"), "LLY": D(0), "UNRELATED": D(0)})
        proportional, _, _ = self.run_case(".5")
        self.assertEqual(proportional, {"XLV": D(".35"), "LLY": D(".075"), "UNRELATED": D(".075")})
        risk_first, _, _ = self.run_case(".5", "risk_first", ("LLY", "closed", None, {"XLV": D(".056")}))
        self.assertEqual(risk_first, {"XLV": D(".35"), "LLY": D(0), "UNRELATED": D(".15")})

    def test_confirmed_event_counts_etf_and_leaves_unrelated_stock(self):
        event = ("LLY", "confirmed", D(".08"), {"XLV": D(".056")})
        weights, _, exposure = self.run_case(event=event)
        self.assertEqual(exposure, D(".08"))
        self.assertEqual(weights["LLY"], D(".0408"))
        self.assertEqual(weights["UNRELATED"], D(".15"))

    def test_etf_reduces_when_it_alone_exceeds_the_limit(self):
        weights, _, exposure = self.run_case(event=("LLY", "confirmed", D(".01"), {"XLV": D(".056")}))
        self.assertLessEqual(exposure, D(".01"))
        self.assertEqual(weights["LLY"], D(0))
        self.assertLess(weights["XLV"], D(".70"))

    def test_unknown_blocks_only_relevant_or_unmapped_positions(self):
        _, blocked, exposure = self.run_case(event=("LLY", "unknown", None, {}))
        self.assertEqual(blocked, {"XLV", "LLY"})
        self.assertIsNone(exposure)

    def test_confirmed_event_does_not_claim_unknown_etf_weight(self):
        weights, blocked, exposure = self.run_case(event=("LLY", "confirmed", D(".08"), {}))
        self.assertEqual(weights["LLY"], D(".08"))
        self.assertEqual(blocked, {"XLV"})
        self.assertIsNone(exposure)

    def test_market_recovery_and_event_closure_are_independent(self):
        event = ("LLY", "confirmed", D(".08"), {"XLV": D(".056")})
        self.assertEqual(self.run_case(event=event)[2], D(".08"))
        weights, blocked, exposure = self.run_case(event=("LLY", "closed", None, {"XLV": D(".056")}))
        self.assertEqual(weights, self.targets)
        self.assertFalse(blocked)
        self.assertEqual(exposure, D(".1892"))

    def test_missing_confirmed_cap_fails_closed(self):
        with self.assertRaises(ValueError):
            self.run_case(event=("LLY", "confirmed", None, {}))

    def test_quality_cap_is_distinct_from_issuer_exposure(self):
        event = ("LLY", "confirmed", D(".08"), {"XLV": D(".056")})
        weights, _, exposure = self.run_case(event=event, quality={"LLY": D(".03")})
        self.assertEqual(weights["LLY"], D(".03"))
        self.assertEqual(exposure, D(".0692"))

    def test_no_direct_holding_still_checks_fund(self):
        weights, _, exposure = allocation(D(1), {"XLV": D(".70")}, self.core, "proportional",
                                          ("LLY", "confirmed", D(".05"), {"XLV": D(".056")}))
        self.assertEqual(weights["XLV"], D(".70"))
        self.assertEqual(exposure, D(".0392"))
