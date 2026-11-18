import unittest

from tools.fundamental_metrics import operating_snapshot, clustered_groups
from tools.fundamental_sources import identity


def filing(accession, filed, revenue, income):
    def facts(tag, current, prior):
        return {'units': {'USD': [
            dict(accn=accession, filed=filed, form='10-Q', start='2024-01-01', end='2024-03-31', val=current),
            dict(accn=accession, filed=filed, form='10-Q', start='2023-01-01', end='2023-03-31', val=prior),
        ]}}
    return {'Revenues': facts('Revenues', revenue, 100), 'GrossProfit': facts('GrossProfit', income, 30)}


class OperatingEvidenceTest(unittest.TestCase):
    def test_optional_gross_margin_bridge_does_not_change_the_original_screen(self):
        data = filing('accepted', '2024-05-06', 120, 42)
        data['CostOfRevenue'] = data.pop('GrossProfit')
        data['CostOfRevenue']['units']['USD'][0]['val'] = 78
        data['CostOfRevenue']['units']['USD'][1]['val'] = 70
        source = {'facts': {'us-gaap': data}}
        self.assertEqual(operating_snapshot(source, '20240628', {})['status'], 'NO_COMPARABLE_REVENUE_AND_MARGIN')
        bridged = operating_snapshot(source, '20240628', {}, derive_gross=True)
        self.assertAlmostEqual(bridged['margin_change'], .05)
        self.assertEqual(bridged['margin_derivation'], 'REVENUE_MINUS_CostOfRevenue')
        self.assertTrue(bridged['improves'])

    def test_name_mapping_has_no_filing_day_lookahead_or_collision(self):
        index = {'ALPHA': {'001': {'filed': '20240930'}}}
        self.assertIsNone(identity('Alpha Inc.', '20240930', index)[0])
        self.assertEqual(identity('Alpha Inc.', '20241001', index)[0], '001')
        index['ALPHA']['002'] = {'filed': '20230501'}
        self.assertEqual(identity('Alpha Inc.', '20241001', index)[1], 'AMBIGUOUS_ISSUER_NAME')

    def test_uses_only_available_filing_and_same_period_margin(self):
        old = filing('old', '2024-05-06', 120, 42)
        later = filing('late', '2024-06-28', 60, 5)
        for tag in old:
            old[tag]['units']['USD'].extend(later[tag]['units']['USD'])
        src = {'facts': {'us-gaap': old}}
        chosen = operating_snapshot(src, '20240628', {})
        self.assertEqual(chosen['accession'], 'old')
        self.assertAlmostEqual(chosen['revenue_yoy'], .20)
        self.assertAlmostEqual(chosen['margin_change'], .05)
        self.assertTrue(chosen['improves'])
        self.assertEqual(operating_snapshot(src, '20240628', {'late': {'accepted': '2024-06-28 15:50:00.0', 'period': '20240331'}})['accession'], 'late')
        self.assertEqual(operating_snapshot(src, '20240628', {'late': {'accepted': '20240628161000', 'period': '20240331'}})['accession'], 'old')

    def test_small_or_incomplete_group_is_not_called_a_leader(self):
        rows = [{'issuer': str(i), 'industry': 'A' if i < 4 else 'B', 'observed': True, 'passed': i < 4}
                for i in range(14)]
        self.assertFalse(clustered_groups(rows)['A']['cluster'])
        self.assertFalse(clustered_groups(rows)['B']['cluster'])


if __name__ == '__main__':
    unittest.main()
