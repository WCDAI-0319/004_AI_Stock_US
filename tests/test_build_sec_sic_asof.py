"""Synthetic SEC SUB tests; not a replacement for true SEC ZIP coverage audit."""
import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'CODE'))
from build_sec_sic_asof import extract, asof, parse_accepted


class SecSicAsOfTests(unittest.TestCase):
    def test_fractional_seconds_do_not_leak_past_cutoff(self):
        rows = [
            {"cik": "0000000001", "accepted_at_et": "2025-03-10 09:30:00.0"},
            {"cik": "0000000001", "accepted_at_et": "2025-03-10 09:30:00.1"},
        ]
        self.assertEqual(asof(rows, "2025-03-10 09:30:00"), rows[:1])
        self.assertEqual(parse_accepted(rows[1]["accepted_at_et"]).microsecond, 100000)

    def test_historical_asof_no_future_and_null_sic(self):
        with tempfile.TemporaryDirectory() as temp:
            z = Path(temp) / '2017q1.zip'
            data = io.StringIO()
            fields = ['adsh', 'cik', 'name', 'sic', 'form', 'filed', 'accepted']
            w = csv.DictWriter(data, delimiter='\t', fieldnames=fields, lineterminator='\n')
            w.writeheader()
            w.writerows([
                {'adsh':'0001045810-17-000001','cik':'1045810','name':'Company A','sic':'3674','form':'10-K','filed':'20170102','accepted':'2017-01-02 17:31:00.0'},
                {'adsh':'0001045810-17-000002','cik':'1045810','name':'Company A','sic':'2834','form':'10-Q','filed':'20170301','accepted':'2017-03-01 11:00:00'},
                {'adsh':'0000000001-17-000003','cik':'59478','name':'Company B','sic':'','form':'10-K','filed':'20170103','accepted':'2017-01-03 13:00:00'},
                {'adsh':'0000000001-17-000004','cik':'555','name':'Company C','sic':'9999','form':'4','filed':'20170102','accepted':'2017-01-02 10:00:00'},
            ])
            with ZipFile(z, 'w') as f:
                f.writestr('sub.txt', data.getvalue())
            all_rows = extract([str(z)], '2017-12-31 23:59:59')
            self.assertEqual(len(all_rows), 3)
            prior = asof(all_rows, '2017-02-01 09:00:00')
            self.assertEqual([r['sic'] for r in prior], ['', '3674'])
            later = asof(all_rows, '2017-03-02 09:00:00')
            self.assertEqual([r['sic'] for r in later], ['', '2834'])
            self.assertEqual(later[0]['pit_status'], 'SIC_MISSING')
            self.assertEqual(later[1]['cik'], '0001045810')
            self.assertIn('000104581017000002', later[1]['edgar_filing_url'])


if __name__ == '__main__':
    unittest.main()
