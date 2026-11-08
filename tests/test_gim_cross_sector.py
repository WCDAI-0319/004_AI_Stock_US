import unittest
from datetime import date
from decimal import Decimal as D

from tools.replay_gim_cross_sector import fund_weight, issuer_gate, issuer_rollup, monitored_state, quality_cap, selected_filings


class CrossSector(unittest.TestCase):
    event = {"id": "base", "published": "2025-01-10", "state": "confirmed", "review_by": "2025-01-31"}
    update = {"event": "base", "id": "close", "supersedes": "base", "published": "2025-05-13",
              "state": "closed", "review_by": "2025-05-14"}

    def test_update_is_idempotent_and_only_applies_after_public_date(self):
        updates = [self.update, self.update]
        self.assertEqual(monitored_state(self.event, updates, date(2025, 1, 10)), "NOT_YET_KNOWN")
        self.assertEqual(monitored_state(self.event, updates, date(2025, 1, 13)), "CONFIRMED")
        self.assertEqual(monitored_state(self.event, updates, date(2025, 5, 13)), "STALE")
        self.assertEqual(monitored_state(self.event, updates, date(2025, 5, 14)), "CLOSED")

    def test_conflict_network_and_expiry_do_not_become_clearance(self):
        bad = dict(self.update, supersedes="unknown")
        day = date(2025, 5, 14)
        self.assertEqual(monitored_state(self.event, [bad], day), "CONFLICT")
        self.assertEqual(monitored_state(self.event, [self.update, bad], day), "CONFLICT")
        failed = monitored_state(self.event, [], date(2025, 1, 13), source_available=False)
        self.assertEqual(failed, "SOURCE_UNAVAILABLE")
        self.assertEqual(issuer_gate(self.event, failed), "unknown")
        self.assertEqual(issuer_gate(self.event, "STALE"), "unknown")
        self.assertIsNone(issuer_gate(dict(self.event, state="monitor"), "STALE"))

    def test_fund_mapping_keeps_unknown_zero_stale_and_positive_separate(self):
        snapshot = {"published": "2024-11-27", "as_of": "2024-09-30", "assets": 100,
                    "holdings": {"NVDA": [1, 5], "CEG": [0, 0]}}
        day = date(2025, 1, 13)
        self.assertEqual(fund_weight(snapshot, "NVDA", day), ("KNOWN_WEIGHT", D(".05")))
        self.assertEqual(fund_weight(snapshot, "CEG", day), ("KNOWN_ZERO", D(0)))
        self.assertEqual(fund_weight(snapshot, "CEG", date(2024, 11, 27)), ("UNKNOWN", None))
        self.assertEqual(fund_weight(snapshot, "NVDA", date(2025, 5, 14)), ("STALE", None))
        self.assertEqual(fund_weight(snapshot, "MISSING", day), ("UNKNOWN", None))

    def test_sampling_keeps_disclosure_control_and_earnings_fallback(self):
        def row(day, number, *items):
            return {"form": "8-K", "filingDate": day, "accessionNumber": number, "items": set(items)}
        event = row("2024-05-01", "2", "8.01")
        earnings = row("2024-05-08", "3", "2.02")
        control = row("2024-06-01", "4", "7.01")
        mixed = row("2024-01-02", "1", "8.01", "2.02")
        self.assertEqual(selected_filings([earnings, mixed, control, event]), ("2", "4"))
        self.assertEqual(selected_filings([earnings, mixed, event]), ("2", "3"))

    def test_quality_requires_both_weak_revenue_and_margin(self):
        self.assertEqual(quality_cap({"current": [90, 20, 8, 1], "prior": [100, 30, 8, 1]}), D(".06"))
        self.assertIsNone(quality_cap({"current": [110, 20, 8, 1], "prior": [100, 30, 8, 1]}))

    def test_closure_does_not_clear_a_distinct_event_for_same_issuer(self):
        closed = dict(self.event, issuer="NVDA")
        open_event = dict(self.event, id="other", issuer="NVDA", published="2025-04-15", review_by="2025-05-28")
        day = date(2025, 5, 14)
        self.assertEqual(issuer_rollup([closed], [self.update], "NVDA", day), "NO_ACTIVE_ISSUER_CAP")
        self.assertEqual(issuer_rollup([closed, open_event], [self.update], "NVDA", day), "KEEP_ISSUER_CAP")
