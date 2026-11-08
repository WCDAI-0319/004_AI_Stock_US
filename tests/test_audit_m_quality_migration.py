import unittest
from decimal import Decimal as D

from tools.audit_m_quality_migration import fund_results, holdings, normalized, rank


def row(ticker, growth, margin, *, sessions=20, status="ELIGIBLE", scope=True):
    return dict(name=ticker,identity={"ticker":ticker},sector_scope=scope,
                quote={"sessions":sessions,"adjusted_close":D(20),"turnover_proxy":D(12_000_000) if sessions==20 else None},
                financial={"status":status,"growth":D(growth),"margin":D(margin)},gaps=[])


class HistoricalMigrationTest(unittest.TestCase):
    def test_reported_common_stock_counts(self):
        self.assertEqual([len(r) for r in holdings().values()],[68,69,28,68,79,31])

    def test_identity_keeps_issuer_stem_and_collapses_orthography(self):
        self.assertEqual(normalized("The Southern Co."),normalized("Southern Co/The"))
        self.assertNotEqual(normalized("GE Vernova Inc"),normalized("General Electric Co."))

    def test_same_score_tie_and_missing_quote_materiality(self):
        rows=[row("A",".2",".1"),row("B",".1",".2"),row("C",".3",".3",sessions=0),
              row("D",".9",".9",status="NONPOSITIVE_FCF"),row("E",".9",".9",scope=None)]
        self.assertEqual(rank(rows)["ranking"],["A","B"])
        info=fund_results(rows,"XLK")
        self.assertEqual(info["quote_gap_flip"],["C"])
        self.assertEqual(info["observed"],3)
        self.assertEqual(info["candidate_denominator"],5)
        self.assertFalse(info["proxy_gate_80"])
        self.assertEqual(info["raw_observed"],0)
