from copy import deepcopy
from decimal import Decimal
import json
import unittest

from tools.audit_m_quality_migration import rank
from tools.audit_xli_sec_comparables import RESULT, TARGETS, observed, repair_rows, reviewed_financial


class XliSecComparablesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = json.loads((RESULT / "SOURCES.json").read_bytes())["issuer_sources"]

    def test_all_six_original_statement_values_and_signs(self):
        self.assertEqual(set(self.sources), TARGETS)
        expected = {
            "AME": 710689000, "CPRT": 80665000, "J": -502413000,
            "ITW": 1977000000, "SNA": 400100000, "JBHT": 215224000,
        }
        for symbol, fcf in expected.items():
            with self.subTest(symbol=symbol):
                result = reviewed_financial(self.sources[symbol])
                self.assertEqual(result["fcf_usd"], Decimal(fcf))
                self.assertEqual(result["status"], "ELIGIBLE" if fcf > 0 else "NONPOSITIVE_FCF")
        self.assertEqual(self.sources["JBHT"]["historical_mapping"], "DATED_ALIAS")
        self.assertEqual(self.sources["SNA"]["rows"]["capex"]["tag"], "us-gaap:PaymentsForCapitalImprovements")

    def test_sale_proceeds_cannot_make_j_eligible(self):
        source = deepcopy(self.sources["J"])
        source["separate_disclosures_usd"]["investing_cash_proceeds_sales_of_businesses_line"] *= 1000
        audited = reviewed_financial(source)
        self.assertEqual(audited["fcf_usd"], Decimal("-502413000"))
        self.assertEqual(audited["status"], "NONPOSITIVE_FCF")
        self.assertIsNone(audited["margin"])

    def test_reject_future_filing_or_quarter_against_ytd(self):
        source = deepcopy(self.sources["AME"])
        source["accepted_at_utc"] = "2020-01-30T14:30:01+00:00"
        with self.assertRaises(ValueError):
            reviewed_financial(source)
        source = deepcopy(self.sources["AME"])
        source["prior_period"][0] = "2018-07-01"
        with self.assertRaises(ValueError):
            reviewed_financial(source)

    def test_immutable_controls_observe_negative_fcf_and_keep_tie_break(self):
        quotes = {"sessions": 20, "adjusted_close": Decimal(10), "turnover_proxy": Decimal(12000000)}
        rows = [
            {"identity": {"ticker": "J"}, "sector_scope": True, "quote": quotes,
             "financial": {"status": "MISSING_COMPARABLE"}, "gaps": ["MISSING_COMPARABLE"]},
            *[
                {"identity": {"ticker": ticker}, "sector_scope": True, "quote": quotes,
                 "financial": {"status": "ELIGIBLE", "growth": Decimal(1), "margin": Decimal(1)}, "gaps": []}
                for ticker in ("B", "A")
            ],
        ]
        after = repair_rows(rows, {"J": reviewed_financial(self.sources["J"])})
        self.assertEqual(after[1:], rows[1:])
        self.assertEqual(rows[0]["gaps"], ["MISSING_COMPARABLE"])
        self.assertEqual(observed(after), 3)
        self.assertEqual(rank(after)["ranking"], ["A", "B"])
        self.assertEqual(rank(after)["equal_weight_names"], ["A", "B", "J"])


if __name__ == "__main__":
    unittest.main()
