import copy
import json
import unittest

from tools.audit_xli_odfl import RESULT, odfl_financial


class ODFLComparableTest(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((RESULT / "SOURCES.json").read_bytes())["filing"]

    def test_same_filing_operating_cash_less_gross_capex(self):
        result = odfl_financial(self.source)
        self.assertEqual(result["fcf_usd"], 690_582_000)
        self.assertEqual(result["status"], "ELIGIBLE")
        self.assertLess(result["growth"], 0)

    def test_nonpositive_fcf_is_observed_but_excluded(self):
        self.source["fields"]["cfo"]["displayed_signed"][0] = "369258"
        result = odfl_financial(self.source)
        self.assertEqual(result["fcf_usd"], 0)
        self.assertEqual(result["status"], "NONPOSITIVE_FCF")

    def test_rejects_late_or_wrong_filing_and_identity(self):
        for field, value in (
            ("acceptanceDateTime", "2025-11-28T14:30:00+00:00"),
            ("accessionNumber", "0001193125-25-268416"),
            ("cik", "0000052988"),
            ("ticker", "J"),
        ):
            with self.subTest(field=field):
                filing = copy.deepcopy(self.source)
                filing[field] = value
                with self.assertRaises(ValueError):
                    odfl_financial(filing)

    def test_rejects_mixed_period_scope_and_sale_proceeds(self):
        for field, key, value in (
            ("revenue", "periods", [["2025-07-01", "2025-09-30"], ["2024-07-01", "2024-09-30"]]),
            ("revenue", "scope", "CONTINUING_OPERATIONS"),
            ("capex", "tag", "us-gaap:ProceedsFromSaleOfPropertyPlantAndEquipment"),
            ("cfo", "tag", "us-gaap:NetCashProvidedByUsedInInvestingActivities"),
            ("cfo", "unit", "EUR"),
        ):
            with self.subTest(field=field, key=key):
                filing = copy.deepcopy(self.source)
                filing["fields"][field][key] = value
                with self.assertRaises(ValueError):
                    odfl_financial(filing)

    def test_saved_replay_changes_one_input_and_preserves_prior_results(self):
        result = json.loads((RESULT / "AUDIT.json").read_bytes())
        self.assertEqual(result["changed_financial_inputs"], ["ODFL"])
        self.assertEqual(result["mixed_coverage"], [75, 76])
        self.assertEqual(result["before"]["winner"], "PAYX")
        self.assertEqual(result["after"]["ranking"][49], "ODFL")
        self.assertEqual(result["odfl_rank"], 50)
        self.assertEqual(result["after"]["ranking"][:5], result["before"]["ranking"][:5])
        self.assertEqual(result["after"]["eligible_price"], result["before"]["eligible_price"])
        self.assertEqual(result["odfl"]["fcf_usd"], str(odfl_financial(self.source)["fcf_usd"]))
        self.assertEqual(result["unresolved"], ["DAY", "J", "URI"])
        self.assertEqual(result["prior_2020_j_fcf_usd"], -502_413_000)
        self.assertIsNone(result["prior_2025_j_fcf_margin"])
