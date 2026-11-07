import unittest
from urllib.parse import parse_qs, urlsplit

from tools.probe_alpaca_history import request_url, summarize


class AlpacaHistoryProbeTests(unittest.TestCase):
    def test_explicit_raw_sip_and_original_symbol_at_cutoff(self):
        query = parse_qs(urlsplit(request_url("2025-12-31", {"SPY", "FISV"})).query)
        self.assertEqual(query["feed"], ["sip"])
        self.assertEqual(query["adjustment"], ["raw"])
        self.assertEqual(query["asof"], ["-"])
        self.assertEqual(query["end"], ["2025-12-31T12:00:00Z"])
        with self.assertRaises(ValueError):
            request_url("2026-01-02", {"SPY"})

    def test_missing_and_unexpected_bars_are_reported_separately(self):
        bar = {"t": "2022-06-08T04:00:00Z", "o": 8, "h": 11, "l": 7, "c": 9, "v": 100}
        payload = {"bars": {"FB": [bar], "META": [bar]}, "next_page_token": None}
        result = summarize("2022-06-08", {"FB", "SPY"}, {"META"}, payload)
        self.assertEqual(result["missing_expected"], ["SPY"])
        self.assertEqual(result["present_unexpected"], ["META"])
        with self.assertRaises(ValueError):
            summarize("2022-06-08", {"FB"}, set(), {**payload, "next_page_token": "partial"})
