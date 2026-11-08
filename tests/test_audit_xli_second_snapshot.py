"""Regression tests for as-filed scope, span and historical identity checks."""

from copy import deepcopy
from decimal import Decimal
import json
import unittest

from tools.audit_xli_sec_comparables import RESULT as OLD_RESULT, reviewed_financial
from tools.audit_xli_second_snapshot import RESULT, checked_financial


class XliSecondSnapshotTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = json.loads((RESULT / "SOURCES.json").read_bytes())["issuers"]

    def check(self, symbol, source=None, identity=None):
        source = self.sources[symbol] if source is None else source
        return checked_financial(symbol, identity or {
            "cik": self.sources[symbol]["cik"],
            "mapping": "DATED_ALIAS" if symbol == "JBHT" else "UNIQUE_NAME",
        }, source)

    def test_original_2020_and_independent_2025_j(self):
        j = json.loads((OLD_RESULT / "SOURCES.json").read_bytes())["issuer_sources"]["J"]
        self.assertEqual(reviewed_financial(j)["fcf_usd"], Decimal("-502413000"))
        self.assertEqual(reviewed_financial(j)["status"], "NONPOSITIVE_FCF")
        later = self.check("J")
        self.assertEqual(later["fcf_usd"], Decimal("607472000"))
        self.assertEqual(later["status"], "MISSING_COMPARABLE")
        self.assertIsNone(later["margin"])

    def test_original_statement_tags_and_cash_sign(self):
        expected = {
            "AME": 1144248000, "CPRT": 427211000, "ITW": 1849000000,
            "SNA": 751100000, "JBHT": 696311000, "HWM": 901000000,
            "ADP": 595600000, "BA": -2252000000,
        }
        for symbol, fcf in expected.items():
            with self.subTest(symbol=symbol):
                self.assertEqual(self.check(symbol)["fcf_usd"], Decimal(fcf))
        self.assertEqual(self.check("SNA")["values_usd"]["revenue"][0], Decimal("3816200000"))
        self.assertEqual(self.check("BA")["status"], "NONPOSITIVE_FCF")

    def test_reject_quarter_in_ytd_and_wrong_comparative_year(self):
        source = deepcopy(self.sources["AME"])
        source["fields"]["revenue"]["periods"][0] = ["2025-07-01", "2025-09-30"]
        with self.assertRaises(ValueError):
            self.check("AME", source)
        source = deepcopy(self.sources["J"])
        source["prior_period"] = ["2022-10-01", "2023-09-29"]
        with self.assertRaises(ValueError):
            self.check("J", source)
        source = deepcopy(self.sources["J"])
        source["current_period"][0] = "2024-09-21"
        with self.assertRaises(ValueError):
            self.check("J", source)

    def test_reject_investing_cash_or_narrower_revenue(self):
        source = deepcopy(self.sources["J"])
        source["fields"]["cfo"]["tag"] = "us-gaap:ProceedsFromDivestitureOfBusinesses"
        with self.assertRaises(ValueError):
            self.check("J", source)
        source = deepcopy(self.sources["SNA"])
        source["fields"]["revenue"]["tag"] = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
        with self.assertRaises(ValueError):
            self.check("SNA", source)

    def test_reject_same_ticker_other_cik_alias_loss_and_late_filing(self):
        with self.assertRaises(ValueError):
            self.check("HWM", identity={"cik": "0001790982", "mapping": "UNIQUE_NAME"})
        with self.assertRaises(ValueError):
            self.check("JBHT", identity={"cik": "0000728535", "mapping": "UNIQUE_NAME"})
        source = deepcopy(self.sources["ADP"])
        source["acceptanceDateTime"] = "2025-11-28T14:30:01Z"
        with self.assertRaises(ValueError):
            self.check("ADP", source)


if __name__ == "__main__":
    unittest.main()
