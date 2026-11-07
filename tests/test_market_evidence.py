import sqlite3
import unittest

from tools.build_market_evidence import archive_inventory, create_schema, session_day


class MarketEvidenceTests(unittest.TestCase):
    def test_session_cutoff(self):
        self.assertEqual(session_day("20160104"), "20160104")
        self.assertEqual(session_day("20251231"), "20251231")
        for day in ("20151231", "20260201", "20250230", "2025-12-31"):
            with self.subTest(day=day), self.assertRaises(ValueError):
                session_day(day)

    def test_inventory_counts_anchors_once_and_excludes_future(self):
        index = """
        <a href="CTA.Summary.EODSUM.20170103.csv">CTA.Summary.EODSUM.20170103.csv</a> 35
        <a href="CTA.Summary.EODSUM.20260102.csv">CTA.Summary.EODSUM.20260102.csv</a> 45
        <a href="CTA.Summary.EODSUM.20251231.csv">CTA.Summary.EODSUM.20251231.csv</a> 99
        """
        self.assertEqual(archive_inventory(index, "CTA.Summary.EODSUM"),
                         {"20170103": 35, "20251231": 99})

    def test_same_symbol_from_two_sources_does_not_create_stable_identity(self):
        with sqlite3.connect(":memory:") as db:
            create_schema(db)
            db.executemany("INSERT INTO source_artifact VALUES (?, ?, ?, ?)",
                           [("a", "hash1", "local/a", "CTA_SYMBOL"),
                            ("b", "hash2", "local/b", "NASDAQ_DIRECTORY")])
            db.executemany(
                """INSERT INTO directory_observation (session, source_id, symbol, observation_window)
                   VALUES (?, ?, ?, ?)""",
                [("20250918", "a", "ABC", "AFTER_CLOSE"),
                 ("20250918", "b", "ABC", "BEFORE_SYSTEM_HOURS")],
            )
            self.assertEqual(db.execute(
                "SELECT count(*), count(stable_security_id) FROM directory_observation"
            ).fetchone(), (2, 0))
