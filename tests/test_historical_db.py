import unittest,tempfile
from pathlib import Path
from tools.historical_research_db import connect,ingest,price_members
from zipfile import ZipFile
class DatabaseTests(unittest.TestCase):
    def test_pinned_price_version_survives_a_later_source_update(self):
        from tools.database_selection import bars
        from decimal import Decimal
        with tempfile.TemporaryDirectory() as folder:
            c=connect(Path(folder)/'db');p=Path(folder)/'source'
            for version in (1,2):
                p.write_text(str(version))
                value={'ticker':'X','o':str(version),'h':str(version),'l':str(version),'c':str(version),'v':'100'}
                self.assertEqual(ingest(c,p,'price',lambda _:[('X:20250101','20250101',value)])['status'],'IMPORTED')
            self.assertEqual(bars(c,'X',1)['20250101'][0],Decimal(1))
            self.assertEqual(bars(c,'X')['20250101'][0],Decimal(2));c.close()
    def test_changed_bytes_cannot_bypass_pin_even_on_a_noop(self):
        from tools.historical_research_db import digest
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'source';p.write_text('v1');pin=digest(p);c=connect(Path(folder)/'db')
            self.assertEqual(ingest(c,p,'test',lambda _:iter([('a','20250101',{})]),pin)['status'],'IMPORTED')
            self.assertEqual(ingest(c,p,'test',lambda _:iter(()),'0'*64)['status'],'FAILED_RETAIN_PREVIOUS')
            self.assertEqual(c.execute('SELECT count(*) FROM observations').fetchone()[0],1);c.close()
    def test_invalid_member_is_recorded_without_dropping_valid_peer(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'prices.zip'
            with ZipFile(p,'w') as z:
                z.writestr('bad.us.txt','invalid header')
                z.writestr('ok.us.txt','<TICKER>,<PER>,<DATE>,<TIME>,<OPEN>,<HIGH>,<LOW>,<CLOSE>,<VOL>\nOK.US,D,20250102,0,1,2,1,2,3\nOK.US,D,20260102,0,999,999,999,999,999\n')
            r=list(price_members(p,{'BAD','OK'},set()))
            self.assertEqual(r[0][2]['issue'],'INVALID_PRICE_HEADER');self.assertEqual(r[1][1],'20250102');self.assertEqual(len(r),2)
    def test_noop_does_not_execute_producer_and_bad_update_retains_history(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'source';p.write_text('v1');c=connect(Path(folder)/'test.sqlite')
            self.assertEqual(ingest(c,p,'test',lambda _:iter([('x','20240101',{'v':1})]))['status'],'IMPORTED')
            def fail(_):raise ValueError('partial source unavailable')
            self.assertEqual(ingest(c,p,'test',fail)['status'],'NOOP')
            p.write_text('v2');self.assertEqual(ingest(c,p,'test',fail)['status'],'FAILED_RETAIN_PREVIOUS')
            self.assertEqual(c.execute('SELECT count(*) FROM observations').fetchone()[0],1)
            self.assertEqual(ingest(c,p,'test',lambda _:iter([('x','20240101',{'v':2})]))['status'],'IMPORTED')
            self.assertEqual(c.execute('SELECT count(*) FROM sources').fetchone()[0],2);c.close()
