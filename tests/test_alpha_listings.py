import json
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from tools import probe_alpha_listings as probe
from tools.build_market_evidence import create_schema


class AlphaListingsTests(unittest.TestCase):
    def test_cli_with_credential_checks_requested_date_and_state(self):
        raw = (b"symbol,name,exchange,assetType,ipoDate,delistingDate,status\n"
               b"ABC,Example,NASDAQ,Stock,2016-01-04,,Active\n")
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            with closing(sqlite3.connect(work / "market-evidence.sqlite")) as db:
                create_schema(db)
            with (patch.object(probe, "WORK", work),
                  patch.object(probe, "fetch_listings", return_value=(raw, {})) as fetch,
                  patch.dict(os.environ, {"ALPHA_VANTAGE_API_KEY": "local-test-key"}),
                  patch("sys.argv", ["probe", "--date", "20170103", "--state", "active"]),
                  patch("builtins.print")):
                probe.main()
            fetch.assert_called_once_with("20170103", "active", "local-test-key")
            result = next(work.glob("alpha-vantage-evaluation/*/20170103-active.json"))
            self.assertEqual(json.loads(result.read_bytes())["unique_symbols"], 1)
