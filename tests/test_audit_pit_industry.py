import unittest
from datetime import date

from tools.audit_pit_industry import grade, issuer_candidates


class PitIndustryTests(unittest.TestCase):
    def test_reused_ticker_and_same_day_filing(self):
        rows = [
            {"symbol": "FI", "cik": "old", "filed": date(2020, 1, 3), "accession": "first"},
            {"symbol": "FI", "cik": "new", "filed": date(2020, 1, 6), "accession": "second"},
        ]
        row = {"symbol": "FI", "class": "COMMON_OR_ORDINARY", "market": "N"}
        sic = {"old": {"sic": "1389"}, "new": {"sic": "7389"}}
        issuer, classification, state = grade(row, issuer_candidates(rows, date(2020, 1, 6)), sic)
        self.assertEqual((issuer["cik"], classification["sic"], state),
                         ("old", "1389", "ISSUER_SIC_CANDIDATE"))
        self.assertEqual(grade(row, issuer_candidates(rows, date(2020, 1, 7)), sic),
                         ({}, {}, "AMBIGUOUS_TICKER_CIK"))

    def test_etf_and_unknown_class_do_not_become_listed_common_stock(self):
        candidates = {"X": {"issuer": {"cik": "issuer"}}}
        sic = {"issuer": {"sic": "3674"}}
        for kind, status in (("ETF_CODE", "ETF_NEEDS_DATED_FUND_EVIDENCE"),
                             ("CTA_UNCLASSIFIED", "ISSUER_SIC_CANDIDATE_TYPE_UNKNOWN")):
            with self.subTest(kind=kind):
                row = {"symbol": "X", "class": kind, "market": "P"}
                self.assertEqual(grade(row, candidates, sic)[2], status)


if __name__ == "__main__":
    unittest.main()
