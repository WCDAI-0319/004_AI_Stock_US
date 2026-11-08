import unittest
from datetime import date
from decimal import Decimal as D

from CODE.gim_satellite_inputs import REVENUE
from tools.audit_m_satellite_pool import quarter_growth, samples


class SatelliteAuditTest(unittest.TestCase):
    def test_acceleration_uses_distinct_quarters_available_before_decision(self):
        tag = REVENUE[0]
        def record(filed,start,end,previous_start,previous_end,now,before):
            f,s,e,ps,pe = map(date.fromisoformat,(filed,start,end,previous_start,previous_end))
            return f,"10-Q",{(tag,s,e):{D(now)},(tag,ps,pe):{D(before)}}
        records = {
            "q1":record("2020-05-01","2020-01-01","2020-03-31","2019-01-01","2019-03-31",110,100),
            "q2":record("2020-08-01","2020-04-01","2020-06-30","2019-04-01","2019-06-30",125,100),
        }
        self.assertEqual(quarter_growth(records,date(2020,8,1))["accession"],"q1")
        row = quarter_growth(records,date(2020,8,2))
        self.assertEqual((row["growth"],row["acceleration"],row["previous_accession"]),
                         (D(".25"),D(".15"),"q1"))

    def test_dated_issuer_candidates_deduplicate_share_classes(self):
        row = dict(research_asof="2020-01-30",sic_observed="3674",join_status="ISSUER_SIC_CANDIDATE",
                   security_type_evidence="COMMON_OR_ORDINARY",issuer_filed_date="2020-01-29",
                   sic_accepted_et="2019-10-30 12:00:00",issuer_cik_candidate="0000000001")
        result = samples([{**row,"ticker_asof":"B"},{**row,"ticker_asof":"A"}])
        self.assertEqual(result["2020-01-30","semiconductors"]["0000000001"]["ticker_asof"],"A")
        with self.assertRaisesRegex(ValueError,"same-day"):
            samples([{**row,"ticker_asof":"A","issuer_filed_date":"2020-01-30"}])
