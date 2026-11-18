"""Compare explicit business dimensions from the available as-filed SEC quarterly datasets."""
from collections import defaultdict
import csv
from datetime import date
from io import TextIOWrapper
import json
from math import isfinite
from pathlib import Path
from zipfile import ZipFile

from tools.fundamental_metrics import BACKLOG, REV, MARGIN, available
from tools.fundamental_sources import digest

DIMENSIONS = {'BusinessSegments', 'ProductOrService'}
SEGMENT_TAGS = {*REV, *MARGIN, BACKLOG}


def dimension_label(text):
    attributes = [item.split('=', 1) for item in text.split(';') if '=' in item]
    if len(attributes) != 1 or attributes[0][0] not in DIMENSIONS:
        return None
    dim, name = attributes[0]
    if not name or name in ('Other', 'AllOther', 'Total', 'Consolidated', 'OperatingSegments'):
        return None
    return f'{dim}={name}'


def load_segments(path, indexed):
    filings = {}
    with ZipFile(path) as archive:
        with archive.open('sub.txt') as stream:
            for row in csv.DictReader(TextIOWrapper(stream, encoding='utf-8', errors='replace'), delimiter='\t'):
                cik = row['cik'].zfill(10)
                if cik in indexed and row['form'] in ('10-K', '10-Q', '20-F', '40-F', '6-K') and row['filed'] <= '20250930':
                    filings[row['adsh']] = dict(cik=cik, filed=row['filed'], period=row['period'], accepted=row['accepted'])
        data = defaultdict(lambda: defaultdict(set))
        with archive.open('num.txt') as stream:
            columns = stream.readline().decode('utf-8').strip().split('\t')
            indices = [columns.index(x) for x in ('adsh', 'tag', 'version', 'ddate', 'qtrs', 'uom', 'segments', 'coreg', 'value')]
            last_column = max(indices)
            for raw in stream:
                line = raw.decode('utf-8', errors='replace').split('\t', 10)
                if len(line) <= last_column or line[0] not in filings or line[1] not in SEGMENT_TAGS:
                    continue
                accession, tag, version, day, qtrs, unit, dims, coreg, value = [line[i] for i in indices]
                group = dimension_label(dims)
                if not group or coreg or not value or len(unit) != 3 or not unit.isupper():
                    continue
                amount = float(value)
                if isfinite(amount):
                    data[accession][(group, tag, version, qtrs, unit, day)].add(amount)
    return filings, data


def segment_evidence(path, indexed):
    filings, data = load_segments(path, indexed)
    records = []
    for accession, facts in data.items():
        report = filings[accession]
        for group, tag, version, duration, unit, day in sorted(facts):
            if tag not in REV or duration not in ('1', '2', '3', '4') or day != report['period']:
                continue
            prefix = group, tag, version, duration, unit
            old = str(int(day[:4])-1) + day[4:]
            current, prior = facts[prefix + (day,)], facts.get(prefix + (old,), set())
            if len(current) != 1 or len(prior) != 1 or min(next(iter(current)), next(iter(prior))) <= 0:
                continue
            rev, previous_rev = next(iter(current)), next(iter(prior))
            delta, margin_tag = None, ''
            for metric in MARGIN:
                key = group, metric, version, duration, unit
                values = facts.get(key + (day,), set()), facts.get(key + (old,), set())
                if all(len(value) == 1 for value in values):
                    delta = next(iter(values[0]))/rev - next(iter(values[1]))/previous_rev
                    margin_tag = metric
                    break
            backlog = tuple(facts.get((group, BACKLOG, version, '0', unit, d), set()) for d in (day, old))
            backlog_growth = None
            if all(len(v) == 1 for v in backlog):
                now, before = (next(iter(v)) for v in backlog)
                if now >= 0 and before > 0:
                    backlog_growth = now / before - 1
            records.append({**report, 'accession': accession, 'group': group, 'duration_quarters': duration,
                            'unit': unit, 'revenue_tag': tag, 'revenue_yoy': rev/previous_rev-1,
                            'margin_tag': margin_tag, 'margin_change': delta, 'source': path.name,
                            'rpo_yoy_diagnostic_only': backlog_growth})
    return records


def use_segments(panel, inventory):
    from tools.fundamental_leadership import write

    names = set(inventory['candidates'])
    observations = []
    for source in inventory['sec_indexes']:
        path = Path(source['path'])
        if digest(path) != source['sha256']:
            raise ValueError(f'Historical FSDS bytes changed: {path.name}')
        observations.extend(segment_evidence(path, names))
    eligible = defaultdict(dict)
    for row in panel:
        if row['cik']:
            eligible[row['period']].setdefault(row['cik'], row)
    details, counts = [], []
    for period, universe in sorted(eligible.items()):
        cutoff = inventory['cutoffs'][period]
        limit = date.fromisoformat(cutoff)
        latest = {}
        for obs in observations:
            if obs['cik'] not in universe or not available(obs['filed'], obs, cutoff)[0]:
                continue
            if (limit - date.fromisoformat(obs['filed'])).days > 150:
                continue
            key = obs['cik'], obs['group']
            candidate = obs['filed'], -int(obs['duration_quarters']), -REV.index(obs['revenue_tag'])
            if key not in latest or candidate > latest[key][0]:
                latest[key] = candidate, obs
        for _, obs in latest.values():
            row = universe[obs['cik']]
            details.append({'period_label': period, 'decision_cutoff': cutoff, 'ticker': row['ticker'],
                            **obs, 'market_confirmed': row['market'],
                            'both_pass': obs['margin_change'] is not None and obs['margin_change'] > 0 and obs['revenue_yoy'] > 0 and row['market'],
                            'scope': 'DIMENSION_CASE_ONLY_INCOMPLETE_HISTORICAL_MEMBERSHIP_DENOMINATOR'})
        members = defaultdict(list)
        for _, obs in latest.values():
            members[obs['group']].append(obs)
        for group, group_rows in sorted(members.items()):
            pass_count = sum(r['margin_change'] is not None and r['margin_change'] > 0 and r['revenue_yoy'] > 0
                             and universe[r['cik']]['market'] for r in group_rows)
            counts.append({'period_label': period, 'group': group, 'issuer_samples': len(group_rows),
                           'joint_pass': pass_count, 'marketwide_group_denominator': 'UNKNOWN',
                           'verified_leadership': 'UNKNOWN'})
    if details:
        write('SEGMENT_EVIDENCE.csv', sorted(details, key=lambda r: (r['period_label'], r['ticker'], r['group'])))
        write('SEGMENT_GROUPS.csv', counts)
    return {'historic_segment_periods': sorted({row['period_label'] for row in details}),
            'historic_segment_rows': len(details), 'marketwide_business_clusters': 'UNKNOWN'}
