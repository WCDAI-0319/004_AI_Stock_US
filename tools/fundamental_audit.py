"""Read back the completed operating-improvement research and verify source and output boundaries."""
from collections import Counter, defaultdict
from decimal import Decimal
import json
from pathlib import Path

from tools.database_selection import load_csv
from tools.fundamental_leadership import BENCHMARKS, METHODS
from tools.fundamental_metrics import available
from tools.fundamental_sources import LIMIT, OUT, PREVIOUS, WORK, digest, save
from tools.historical_research_db import connect


def audit(source_receipts):
    inventory_path = WORK / 'inventory.json'
    inventory = json.loads(inventory_path.read_bytes())
    source = json.loads(source_receipts.read_bytes())
    summary = json.loads((OUT / 'RUN_SUMMARY.json').read_bytes())
    assert digest(source_receipts) == summary['receipt_sha256']
    summary.update(mapped_historical_issuers=len(inventory['candidates']), source_states=Counter(r['status'] for r in source.values()),
                   original_price_qualified_rows=len(inventory['rows']),
                   actual_source_receipts=len(source),
                   duplicate_issuer_policy='One issuer via CIK, stable historical security ID if CIK unknown')
    scoped = defaultdict(set)
    for row in inventory['rows']:
        scoped[row['period']].add(row['ticker'])
    periods = sorted(scoped)
    assert periods == [f'{y}Q{q}' for y in (2024, 2025) for q in range(1, 5)]
    gates = load_csv(OUT / 'PRICE_GATE.csv')
    assert len(gates) == len(periods) and all(row['verified_membership_difference']=='0' for row in gates)
    with connect() as db:
        max_day, = db.execute("SELECT max(observed_day) FROM observations WHERE kind='price' AND source_id <= ?", (LIMIT,)).fetchone()
    assert max_day == '20251231'
    expected = {(p, method, label, cost) for p in periods for method in METHODS
                for label in ('MARK_CLOSE', 'NEXT_OPEN_EXIT') for cost in ('25', '50')}
    actual = load_csv(OUT / 'EFFECTS.csv')
    assert len(actual) == len(expected)
    assert {(r['period'], r['method'], r['label'], r['commission_bps']) for r in actual} == expected
    for row in actual:
        complete = bool(row['net_proxy'])
        if complete:
            assert int(row['n']) > 0 and row['calculated'] == row['n']
        if row['period'] == '2025Q4' and row['label'] == 'NEXT_OPEN_EXIT':
            assert not complete and not int(row['calculated'])
    selected = defaultdict(list)
    for row in load_csv(OUT / 'TOP20.csv'):
        assert row['ticker'] in scoped[row['period']]
        assert row['observed'] == row['passed'] == 'True'
        assert Decimal(row['relative126']) > 0 and Decimal(row['revenue_yoy']) > 0 and Decimal(row['margin_change']) > 0
        assert available(row['filed'], row, row['cutoff'])[0]
        selected[row['period']].append(row)
    chosen = load_csv(OUT / 'TOP10.csv')
    for period, rows in selected.items():
        assert [int(r['rank']) for r in rows] == list(range(1, len(rows) + 1))
        assert len({r['issuer'] for r in rows}) == len(rows) <= 20
        assert [r['ticker'] for r in rows[:10]] == [r['ticker'] for r in chosen if r['period'] == period]
    assert not any(row['final_choices'] for row in load_csv(OUT / 'USER_CHOICES.csv'))
    account = load_csv(OUT / 'ACCOUNT_PREREQUISITES.csv')
    assert all(row['cagr']=='UNKNOWN' for row in account)
    assert len({r['ticker'] for r in account if r['cohort']=='PREDECESSOR_FIXED_AND_BENCHMARKS'}) == 54
    # Existing frozen account comparison must reproduce previous published quarterly labels.
    before = {(r['period'], r['method'], r['label'], r['commission_bps']): r['net_proxy']
              for r in load_csv(PREVIOUS / 'PAIRED_EFFECTS.csv') if r['period'] in periods}
    matches = 0
    for row in actual:
        if row['method'] in (*BENCHMARKS, 'PRIOR_FIXED'):
            key = (row['period'], 'NEW_M1_B' if row['method']=='PRIOR_FIXED' else row['method'], row['label'], row['commission_bps'])
            assert row['net_proxy'] == before[key], key
            matches += 1
    source_manifest = {'input_sha': '35f089f7ec32e80a22a53f7145b9eb0d39216091', 'database_version_limit': LIMIT,
                       'max_price_day': max_day, 'previous_source_manifest_sha256': digest(PREVIOUS / 'SOURCES.json'),
                       'price_membership_sha256': digest(PREVIOUS / 'SELECTION_FUNNEL.csv'),
                       'inventory_sha256': digest(inventory_path), 'companyfacts_receipt_sha256': digest(source_receipts),
                       'companyfacts_endpoint': 'https://www.sec.gov/search-filings/edgar-application-programming-interfaces',
                       'filing_name_and_clock_sources': inventory['sec_indexes'],
                       'archive_attempts': json.loads((WORK / 'sec-acquisition.json').read_bytes()),
                       'eligible_dates': inventory['cutoffs'], 'benchmark_prior_label_parity_checks': matches,
                       'companyfacts': {cik: {k: v for k, v in r.items() if k not in ('path', 'error')}
                                        for cik, r in source.items()}}
    save(OUT / 'SOURCES.json', source_manifest)
    summary.update(status='PASS_BOUNDED_RESEARCH_RECONCILIATION', historical_price_max=max_day,
                   prior_fixed_and_benchmark_label_parity=matches, top20_rows=sum(map(len, selected.values())),
                   top10_rows=len(chosen), frozen_user_fields_blank=True,
                   adoption='FORMAL_STRATEGY_ADOPTION_NOT_EVALUATED', complete_account_status='UNKNOWN')
    save(OUT / 'AUDIT.json', summary)
    print('PASS artifact audit:', len(actual), 'effects,', matches, 'prior label matches;', len(chosen), 'Top10 rows')


if __name__ == '__main__':
    import sys
    audit(Path(sys.argv[1]))
