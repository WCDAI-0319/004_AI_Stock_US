from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.audit_xli_missing_prices import cta_rows, grade, sessions


class XliMissingPricesTest(unittest.TestCase):
    def test_prior_20_completed_sessions(self):
        days = sessions()
        self.assertEqual((len(days), days[0], days[-1]), (20, date(2019, 12, 31), date(2020, 1, 29)))
        self.assertNotIn(date(2020, 1, 1), days)
        self.assertNotIn(date(2020, 1, 20), days)

    def test_venue_open_is_not_consolidated_and_final_iteration_is_selected(self):
        content = (
            "Wed Jan 29 20:44:27 EST 2020 prod\n"
            "Msg Cat/Type,TransTime,Symbol,instrumentType,partiId,prevClosePriceDate,"
            "lastClosePrice,highPrice,lowPrice,openPrice,totalVolume,primaryListingMarketPartiId\n"
            "ConsEOD,_20:04:00.000,RTN,Equity,NYSE,_,20,21,19,,120,NYSE\n"
            "PartEOD,_20:04:00.000,RTN,Equity,NYSE,_,20,21,19,19.5,50,\n"
            "ConsEOD,_16:15:00.000,RTN,Equity,NYSE,_,20,21,19,,100,NYSE\n"
            "ConsEOD,_20:05:00.000,RTN,Equity,NYSE,20200128,20,21,19,,140,NYSE\n"
        )
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "eod.csv"
            path.write_text(content, encoding="utf-8")
            evidence = grade(cta_rows(path, date(2020, 1, 29))["RTN"])
            with self.assertRaises(ValueError):
                cta_rows(path, date(2020, 1, 28))
        self.assertEqual(evidence["final_turnover"], Decimal(2400))
        self.assertEqual(evidence["early_turnover"], Decimal(2000))
        self.assertFalse(evidence["cons_open_available"])
        self.assertTrue(evidence["nyse_ohlcv_complete"])


if __name__ == "__main__":
    unittest.main()
