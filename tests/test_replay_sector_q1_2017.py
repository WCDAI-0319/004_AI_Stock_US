import unittest

from tools.replay_sector_q1_2017 import issuer_name, map_members, score_industries


class SectorReplayTests(unittest.TestCase):
    def test_pre_cutoff_issuer_does_not_resolve_unverified_share_class(self):
        item = {"symbol": "EX", "cik": "0000000001", "filed": "2016-12-29", "accession": "x"}
        names = {issuer_name("Example Inc."): {("EX", item["cik"]): item}}
        links = {"EX": {item["cik"]: item}}
        holdings = {"XLK": ["Example, Inc. Class A (a)"]}
        quotes = {"EX": {"volume": 12}}
        without_class = map_members(holdings, names, links, quotes, {})[0]
        self.assertEqual(without_class["identity_status"], "SHARE_CLASS_NOT_CONFIRMED")
        self.assertEqual(without_class["symbol"], "")
        directory = {"EX": {"directory_class": "COMMON_OR_ORDINARY_NAME_PROXY",
                            "issuer_name": "Example Inc. - Class A Common Stock"}}
        verified = map_members(holdings, names, links, quotes, directory)[0]
        self.assertEqual(verified["symbol"], "EX")

    def test_missing_fundamentals_do_not_become_zero_growth(self):
        known = {"fund": "XLB", "relative_strength": .03, "breadth": .7, "breadth_coverage": .6,
                 "median_revenue_yoy": -.2, "fundamental_coverage": .51}
        unknown = dict(known, fund="XLK", relative_strength=.08, median_revenue_yoy=None,
                       fundamental_coverage=0)
        self.assertEqual([row["fund"] for row in score_industries(
            [known, unknown], {"relative_strength": .4, "median_revenue_yoy": .35, "breadth": .25})],
            ["XLB"])
        self.assertEqual([row["fund"] for row in score_industries(
            [known, unknown], {"relative_strength": .65, "breadth": .35})], ["XLK", "XLB"])


if __name__ == "__main__":
    unittest.main()
