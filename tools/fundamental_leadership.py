"""Run the frozen eight-quarter operating improvement screen using the local research sources."""
import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal as D
from functools import lru_cache
from math import log, sqrt
from pathlib import Path
from statistics import median, stdev

from tools.database_audit import independent_return, window
from tools.database_selection import bars, load_csv
from tools.fundamental_metrics import clustered_groups, normalize_filings, operating_snapshot
from tools.fundamental_sources import LIMIT, OUT, PREVIOUS, WORK, save
from tools.historical_research_db import ROOT, connect, digest
from tools.quality_first import evaluate

BENCHMARKS = ('SPY', 'QQQ', 'SMH')
MAIN = 'OPERATING_AND_MARKET'
METHODS = ('PRICE_MOMENTUM', 'MATCHED_MOMENTUM', 'OPERATING_ONLY', 'MARKET_ONLY', MAIN,
           'INDUSTRY_CLUSTER_MOMENTUM', 'INDUSTRY_CLUSTER', 'MAIN_SECTOR_CAP3', 'PRIOR_FIXED') + BENCHMARKS


def write(name, rows, directory=OUT):
    columns = list(dict.fromkeys(field for row in rows for field in row))
    with (directory / name).open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, columns)
        writer.writeheader()
        writer.writerows(rows)


def returns(prices, prior):
    closes = [float(prices[day][3]) for day in prior]
    return closes[-1] / closes[0] - 1, stdev(log(b / a) for a, b in zip(closes, closes[1:])) * sqrt(252)


def issuer_id(row):
    return row['cik'] or f"SECURITY:{row['source_security_id']}"


def unique_ranked(rows):
    unique = {}
    for row in sorted(rows, key=lambda r: (-r['relative126'], r['ticker'])):
        unique.setdefault(issuer_id(row), row)
    return list(unique.values())


def pick(ranked, cap=None):
    result, groups = [], Counter()
    for row in ranked[:20]:
        if cap and groups[row['coarse_group']] >= cap:
            continue
        groups[row['coarse_group']] += 1
        result.append(row)
        if len(result) == 10:
            break
    return result


def attach_peer_diagnostics(qualified):
    """Use one issuer per historical industry and compare only like reporting bases."""
    peers = defaultdict(list)
    for row in unique_ranked(qualified):
        if row['observed'] and row['industry'] != 'UNKNOWN':
            key = row['industry'], row['period_kind'], row['margin_tag']
            peers[key].append(row)
    summary = {key: (len(group), median(r['revenue_yoy'] for r in group), median(r['margin_change'] for r in group))
               for key, group in peers.items() if len(group) >= 5}
    for row in qualified:
        key = row['industry'], row.get('period_kind'), row.get('margin_tag')
        if row['observed'] and key in summary:
            count, growth, margin = summary[key]
            row.update(peer_issuers=count, revenue_yoy_minus_peer_median=row['revenue_yoy']-growth,
                       margin_change_minus_peer_median=row['margin_change']-margin)


def run(research_snapshot):
    inventory = json.loads((WORK / 'inventory.json').read_bytes())
    receipts = json.loads(research_snapshot.read_bytes())
    # Cache normalized filings per issuer; never store opening/closing bar values in published CSVs.
    available_sources = {cik: row for cik, row in receipts.items() if 'path' in row}
    financial = {}
    for cik, receipt in sorted(available_sources.items()):
        path = Path(receipt['path'])
        if digest(path) != receipt['sha256']:
            raise ValueError(f'Company facts bytes changed for {cik}')
        original = json.loads(path.read_bytes())
        financial[cik] = normalize_filings(original, inventory['accepted'])
    print('Verified financial originals:', len(financial), flush=True)
    by_period = defaultdict(list)
    for row in inventory['rows']:
        by_period[row['period']].append(row)
    fixed = defaultdict(list)
    prior = load_csv(PREVIOUS / 'TOP10.csv')
    for row in prior:
        fixed[row['period']].append(row['ticker'])
    data = {'coverage': [], 'groups': [], 'effects': [], 'risk': [], 'top20': [], 'top10': [],
            'method_lists': [], 'panel': [], 'user_choices': []}
    with connect() as db:
        @lru_cache(maxsize=2600)
        def quotes(ticker):
            return {d: bar for d, bar in bars(db, ticker, LIMIT).items() if d >= '20230101'}
        cal = sorted(quotes('SPY'))
        for period, rows in sorted(by_period.items()):
            entry, mark, end, days = window(period, cal)
            cut = inventory['cutoffs'][period]
            i = cal.index(cut)
            prior_days = cal[i-126:i+1]
            spy_return, _ = returns(quotes('SPY'), prior_days)
            qualified = []
            for row in rows:
                ticker = row['ticker']
                prices = quotes(ticker)
                momentum, vol = returns(prices, prior_days)
                adv = sum(prices[d][3] * prices[d][4] for d in prior_days[-20:]) / 20
                facts = financial.get(row['cik'])
                if facts is not None:
                    report = operating_snapshot(facts, cut)
                else:
                    report = {'status': row['mapping'] if not row['cik'] else receipts.get(row['cik'], {}).get('status', 'NO_COMPANYFACTS_RECEIPT')}
                observed = report['status'] == 'OBSERVED'
                market = momentum > 0 and momentum > spy_return
                qualified.append({**row, **report, 'observed': observed, 'market': market,
                                  'passed': observed and report['improves'] and market,
                                  'issuer': issuer_id(row), 'return126': momentum, 'relative126': momentum - spy_return,
                                  'annual_vol126': vol, 'adv20_adjusted_proxy': adv,
                                  'product_segment': 'NOT_VERIFIED_FOR_RANKING', 'valuation': 'UNKNOWN_NO_RAW_PRICE_SHARE_BASIS'})
            attach_peer_diagnostics(qualified)
            clusters = clustered_groups(unique_ranked(qualified))
            for group, counts in sorted(clusters.items()):
                data['groups'].append({'period': period, 'industry': group, **counts,
                                       'evidence': 'HISTORICAL_MASTER_INDUSTRY_PROXY', 'verified_business_leadership': 'UNKNOWN'})
            observed = [r for r in qualified if r['observed']]
            improvements = [r for r in observed if r['improves']]
            confirmed = [r for r in observed if r['market']]
            both = [r for r in observed if r['passed']]
            ranks = {k: unique_ranked(v) for k, v in (
                ('PRICE_MOMENTUM', qualified), ('MATCHED_MOMENTUM', observed), ('OPERATING_ONLY', improvements),
                ('MARKET_ONLY', confirmed), (MAIN, both),
                ('INDUSTRY_CLUSTER_MOMENTUM', [r for r in observed if clusters[r['industry']]['cluster']]),
                ('INDUSTRY_CLUSTER', [r for r in both if clusters[r['industry']]['cluster']]), ('MAIN_SECTOR_CAP3', both))}
            chosen = {method: pick(pool, cap=3 if method == 'MAIN_SECTOR_CAP3' else None) for method, pool in ranks.items()}
            main_ranks = {row['ticker']: n for n, row in enumerate(ranks[MAIN], 1)}
            main_ten = {row['ticker'] for row in chosen[MAIN]}
            stats = Counter(r['status'] for r in qualified)
            data['coverage'].append({'period': period, 'cutoff': cut, 'price_qualified_stock': len(rows), 'mapped_stock': sum(bool(r['cik']) for r in rows),
                                     'comparable_operating': len(observed), 'operating_improved': len(improvements),
                                     'market_confirmed_matched': len(confirmed), 'both_pass': len(both),
                                     'accepted_clock_observable': sum(r['clock']=='SEC_ACCEPTED_BEFORE_1600_ET' for r in observed),
                                     'like_basis_peer_observable': sum('peer_issuers' in r for r in observed),
                                     'valuation_observable': 0,
                                     'industry_proxy_clusters': sum(r['cluster'] for r in clusters.values()),
                                     'verified_product_clusters': 'UNKNOWN', 'all_financial_status_counts': json.dumps(stats, sort_keys=True)})
            for row in qualified:
                rank = main_ranks.get(row['ticker'])
                if rank is not None:
                    reason = 'RESEARCH_TOP10' if rank <= 10 else 'TOP20_ONLY' if rank <= 20 else 'LOWER_RANK'
                elif not row['observed']:
                    reason = 'FINANCIAL_EVIDENCE_UNAVAILABLE'
                elif not row['passed']:
                    reason = 'OPERATING_OR_MARKET_GATE_FAILED'
                else:
                    reason = 'DUPLICATE_ISSUER_SHARE_CLASS'
                detail = {**row, 'rank': rank, 'reason': reason, 'industry_proxy_cluster': clusters[row['industry']]['cluster']}
                data['panel'].append(detail)
                if rank and rank <= 20:
                    data['top20'].append(detail)
                if row['ticker'] in main_ten:
                    data['top10'].append(detail)
            data['user_choices'].append({'period': period, 'final_choices': ''})
            evaluation_window = {'entry': entry, 'mark': mark, 'exit': end}
            for method in METHODS:
                picks = chosen[method] if method in chosen else []
                names = [r['ticker'] for r in picks] if method in chosen else fixed[period] if method == 'PRIOR_FIXED' else [method]
                inputs = []
                for n, ticker in enumerate(names, 1):
                    portfolio_quote = quotes(ticker)
                    inputs.append({'entry_open': portfolio_quote[entry][0] if entry in portfolio_quote else None,
                                   'mark_close': portfolio_quote[mark][3] if mark in portfolio_quote else None,
                                   'exit_open': portfolio_quote[end][0] if end in portfolio_quote else None})
                    data['method_lists'].append({'period': period, 'method': method, 'rank': n, 'ticker': ticker})
                for cost in (25, 50):
                    calculated = evaluate(method, period, inputs, evaluation_window, cost)
                    for result in calculated:
                        if result['net_proxy'] is None:
                            continue
                        exit_day = mark if result['label'] == 'MARK_CLOSE' else end
                        field = 'mark_close' if result['label'] == 'MARK_CLOSE' else 'exit_open'
                        check = sum(independent_return(r['entry_open'], r[field], exit_day, cost) for r in inputs) / len(inputs)
                        assert abs(check - result['net_proxy']) < D('1e-24')
                    data['effects'].extend(calculated)
                full_path = bool(names) and all(all(day in quotes(ticker) for day in days) for ticker in names)
                mdd, peak = D(0), D(1)
                if full_path:
                    for day in days:
                        nav = sum(quotes(ticker)[day][3] / quotes(ticker)[entry][0] for ticker in names) / len(names)
                        peak = max(peak, nav)
                        mdd = min(mdd, nav / peak - 1)
                previous_names = {r['ticker'] for r in data['method_lists'] if r['method'] == method and r['period'] < period
                                  and r['period'] == previous_period(period)}
                categories = Counter(r['coarse_group'] for r in picks)
                next_names = set(names)
                turnover = (sum(abs((1 / len(previous_names) if t in previous_names else 0)
                                    - (1 / len(next_names) if t in next_names else 0))
                                for t in previous_names | next_names) / 2
                            if previous_names and next_names else None)
                data['risk'].append({'period': period, 'method': method, 'positions': len(names),
                                     'new_names': len(set(names)-previous_names) if period != '2024Q1' else None,
                                     'equal_weight_target_turnover_proxy': turnover,
                                     'max_sector_names': max(categories.values()) if categories else None,
                                     'quarter_close_proxy_mdd': mdd if full_path else None, 'complete_path': full_path})
            print(period, len(qualified), len(observed), len(both), flush=True)
    assert data['top20'] and data['top10'] and len(data['coverage']) == 8
    assert all(r['net_proxy'] is None for r in data['effects'] if r['period'] == '2025Q4' and r['label'] == 'NEXT_OPEN_EXIT')
    for key in ('top20', 'top10'):
        data[key].sort(key=lambda r: (r['period'], r['rank']))
    for key in data:
        write(key.upper() + '.csv', data[key], WORK if key == 'panel' else OUT)
    from tools.fundamental_segments import use_segments
    segment_summary = use_segments(data['panel'], inventory)
    save(OUT / 'RUN_SUMMARY.json', {'receipt_file': research_snapshot.name, 'receipt_sha256': digest(research_snapshot),
                                  'verified_financial_originals': len(financial), 'coverage_quarters': len(data['coverage']),
                                  'reconciled_effects': sum(r['net_proxy'] is not None for r in data['effects']),
                                  'unknown_effects': sum(r['net_proxy'] is None for r in data['effects']), **segment_summary})
    return data


def previous_period(period):
    year, q = period.split('Q')
    return f'{int(year)-1}Q4' if q == '1' else f'{year}Q{int(q)-1}'


def contrasts(effects):
    lookup = {(r['period'], r['method'], r['label'], r['commission_bps']): r['net_proxy'] for r in effects}
    periods = sorted({r['period'] for r in effects})
    pairs = [(MAIN, x) for x in METHODS if x != MAIN] + [('OPERATING_ONLY', 'MATCHED_MOMENTUM'),
            ('MARKET_ONLY', 'MATCHED_MOMENTUM'), ('INDUSTRY_CLUSTER_MOMENTUM', 'MATCHED_MOMENTUM'),
            ('INDUSTRY_CLUSTER', 'INDUSTRY_CLUSTER_MOMENTUM')]
    comparison = []
    for label in ('MARK_CLOSE', 'NEXT_OPEN_EXIT'):
        for cost in (25, 50):
            for left, right in pairs:
                diffs = []
                for period in periods:
                    lvalue, rvalue = [lookup[period, method, label, cost] for method in (left, right)]
                    if None not in (lvalue, rvalue):
                        diffs.append(lvalue-rvalue)
                comparison.append({'left': left, 'right': right, 'label': label, 'commission_bps': cost,
                                   'paired': len(diffs), 'wins': sum(d > 0 for d in diffs),
                                   'mean_difference': sum(diffs) / len(diffs) if diffs else None,
                                   'median_difference': median(diffs) if diffs else None,
                                   'worst_difference': min(diffs) if diffs else None})
    interaction = []
    for period in periods:
        for label in ('MARK_CLOSE', 'NEXT_OPEN_EXIT'):
            for cost in (25, 50):
                base, operating, market, joint = [lookup[period, method, label, cost] for method in
                                                   ('MATCHED_MOMENTUM', 'OPERATING_ONLY', 'MARKET_ONLY', MAIN)]
                interaction.append({'period': period, 'label': label, 'commission_bps': cost,
                                    'interaction': joint-operating-market+base if None not in (base, operating, market, joint) else None})
    write('CONTRASTS.csv', comparison)
    write('FACTORIAL_INTERACTION.csv', interaction)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-receipts', type=Path, required=True)
    args = parser.parse_args()
    data = run(args.source_receipts)
    contrasts(data['effects'])
