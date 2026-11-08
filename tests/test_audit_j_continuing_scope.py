import copy
import json
import unittest

from tools.audit_j_continuing_scope import ROOT, SOURCE_FILE, audit


class JacobsScopeTest(unittest.TestCase):
    def setUp(self):
        self.sources = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))

    def test_consolidated_cfo_and_zero_discontinued_capex_do_not_admit_fy2025(self):
        result = audit(self.sources, ROOT)
        current = result["years"]["2025"]
        self.assertEqual(current["consolidated_fcf_usd_thousands"], 607472)
        self.assertEqual(current["continuing_capex_usd_thousands"], 79232)
        self.assertIsNone(current["continuing_cfo_usd_thousands"])
        self.assertIsNone(current["continuing_fcf_usd_thousands"])
        self.assertIsNone(current["continuing_fcf_margin"])
        self.assertEqual(result["status"], "DECISION_READY_LIMITED")

    def test_comparative_evidence_and_rounded_current_sensitivity(self):
        result = audit(self.sources, ROOT)
        prior = result["years"]["2024"]
        self.assertEqual(prior["continuing_cfo_usd_thousands"], 825728)
        self.assertEqual(prior["continuing_capex_usd_thousands"], 108047)
        self.assertEqual(prior["continuing_fcf_usd_thousands"], 717681)
        self.assertEqual(prior["implied_discontinued_cfo_usd_thousands"], 228945)
        self.assertEqual(result["fy2025_sensitivity_only"]["fcf_usd_thousands_bounds"], [607446, 607546])

    def test_rejects_late_wrong_identity_or_mismatched_period(self):
        for field, value in (
            ("available_at_or_before_utc", "2025-11-28T14:30:00Z"),
            ("cik", "0000000001"),
            ("currency", "EUR"),
            ("period", ["2023-10-01", "2024-09-27"]),
        ):
            with self.subTest(field=field):
                evidence = copy.deepcopy(self.sources)
                evidence["fy2024_issuer_bridge"][field] = value
                with self.assertRaises(ValueError):
                    audit(evidence, ROOT)

    def test_excludes_investing_and_financing_receipts(self):
        baseline = audit(self.sources, ROOT)
        self.sources["sec_10k"]["years"]["2025"]["asset_disposals_investing"] = 999999
        self.sources["sec_10k"]["years"]["2025"]["spin_distribution_financing"] = 999999
        self.assertEqual(audit(self.sources, ROOT), baseline)

    def test_published_2020_and_2025_results_remain_intact(self):
        prior = audit(self.sources, ROOT)["published_baseline_parity"]
        self.assertEqual(prior["2020"]["j_fcf_usd"], -502413000)
        self.assertEqual(prior["2020"]["coverage"], [69, 69])
        self.assertEqual(prior["2025"]["coverage"], [75, 79])
        self.assertEqual(prior["2025"]["top_five"], ["PAYX", "UBER", "TDG", "GE", "ROL"])
        self.assertFalse(prior["2025"]["j_ranked"])
