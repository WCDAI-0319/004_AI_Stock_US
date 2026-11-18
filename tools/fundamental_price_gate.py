"""Separate historical IPO warm-up from other missing quotes and verify the reused stock universe."""
import json
from collections import Counter, defaultdict
from decimal import Decimal

from tools.database_selection import bars, load_csv, universe
from tools.fundamental_leadership import write
from tools.fundamental_sources import LIMIT, ROOT, WORK
from tools.historical_research_db import connect


def run():
    inventory = json.loads((WORK / 'inventory.json').read_bytes())
    expected = defaultdict(set)
    for row in inventory['rows']:
        expected[row['period']].add(row['ticker'])
    catalog = {r['ticker'] for r in load_csv(ROOT / 'RESULTS/us-four-halfyear-ranking-extract-20261113/RANKINGS.csv') if r['type'] == 'ETF'}
    with connect() as db:
        cal = sorted(bars(db, 'SPY', LIMIT))
        masters = {stamp: universe(db, stamp, catalog, LIMIT)[0] for stamp in ('20220927', '20240328', '20241203')}
        by_ticker = defaultdict(list)
        for period, cutoff in sorted(inventory['cutoffs'].items()):
            anchor = cal.index(cutoff)
            stamp = max(s for s in masters if s <= cutoff)
            prior = cal[anchor-126:anchor+1]
            for ticker, row in masters[stamp].items():
                if row['kind'] == 'STOCK':
                    by_ticker[ticker].append((period, cutoff, prior, row['ipo'].replace('-', '')))
        counts, verified = defaultdict(Counter), defaultdict(set)
        rejected_ipo = []
        for ticker, memberships in sorted(by_ticker.items()):
            history = bars(db, ticker, LIMIT)
            for period, cutoff, prior, ipo in memberships:
                valid_ipo_format = len(ipo) == 8 and ipo.isdigit()
                in_warmup = valid_ipo_format and prior[0] < ipo <= cutoff
                if any(d not in history for d in prior):
                    stage = 'MASTER_IPO_IN_127_DAY_WARMUP' if in_warmup else 'MISSING_127_BARS_OTHER_OR_IPO_DATE_UNKNOWN'
                elif history[cutoff][3] < Decimal('5'):
                    stage = 'ADJUSTED_PRICE_BELOW_5'
                elif sum(history[d][3]*history[d][4] for d in prior[-20:])/20 < Decimal('10000000'):
                    stage = 'ADJUSTED_TURNOVER_BELOW_10M'
                elif valid_ipo_format and ipo > cutoff:
                    stage = 'IPO_AFTER_CUTOFF'
                else:
                    stage = 'PRICE_QUALIFIED'
                    verified[period].add(ticker)
                    if in_warmup:
                        # A dated field can describe a split, relisting, or issuer reorganization.
                        # Preserve the original cohort and surface the identity discrepancy.
                        counts[period]['ADVISORY_MASTER_DATE_WITH_127_VALID_BARS'] += 1
                        rejected_ipo.append({'period': period, 'ticker': ticker, 'ipo_master_field': ipo,
                                             'stage': 'MASTER_DATE_WITH_PRIOR_VALID_BARS_IDENTITY_REVIEW'})
                counts[period][stage] += 1
                if stage in ('IPO_AFTER_CUTOFF', 'MASTER_IPO_IN_127_DAY_WARMUP'):
                    rejected_ipo.append({'period': period, 'ticker': ticker, 'ipo_master_field': ipo, 'stage': stage})
    # No signed exchange-lifecycle evidence is added here. Any disagreement must stay visible.
    rows = []
    for period, stages in sorted(counts.items()):
        mismatch = expected[period] ^ verified[period]
        rows.append({'period': period, **dict(stages), 'verified_membership_difference': len(mismatch),
                     'difference_names': ';'.join(sorted(mismatch)), 'evidence': 'DATED_MASTER_IPO_AND_VALID_BARS'})
    write('PRICE_GATE.csv', rows)
    if rejected_ipo:
        write('IPO_WARMUP.csv', rejected_ipo)
    print('Compared price eligibility in 8 quarters. Differences:', sum(row['verified_membership_difference'] for row in rows))


if __name__ == '__main__':
    run()
