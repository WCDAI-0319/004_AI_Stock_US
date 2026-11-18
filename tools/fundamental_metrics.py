"""Operating comparisons from historical filing contexts, without missing-value imputation."""
from collections import defaultdict
from datetime import date
from math import isfinite

from tools.fundamental_sources import FORMS

REV = ('RevenueFromContractWithCustomerExcludingAssessedTax', 'Revenues', 'SalesRevenueNet', 'Revenue',
       'RevenueFromContractWithCustomerIncludingAssessedTax', 'RegulatedAndUnregulatedOperatingRevenue')
MARGIN = ('GrossProfit', 'OperatingIncomeLoss', 'ProfitLossFromOperatingActivities')
BACKLOG = 'RevenueRemainingPerformanceObligation'


def available(filed, clock, cutoff):
    accepted = clock.get('accepted', '').split('.', 1)[0].replace('-', '').replace(':', '').replace(' ', '')
    if accepted.isdigit() and len(accepted) == 14:
        return accepted < cutoff + '160000' and filed <= cutoff, 'SEC_ACCEPTED_BEFORE_1600_ET'
    return filed < cutoff, 'FILED_DAY_STRICTLY_BEFORE_CUTOFF'


def normalize_filings(payload, clocks):
    filings = defaultdict(lambda: defaultdict(set))
    info = {}
    for taxonomy in ('us-gaap', 'ifrs-full'):
        tags = payload.get('facts', {}).get(taxonomy, {})
        for tag in REV + MARGIN + (BACKLOG,):
            for unit, values in tags.get(tag, {}).get('units', {}).items():
                if len(unit) != 3 or not unit.isupper():
                    continue
                for row in values:
                    filed = row.get('filed', '').replace('-', '')
                    form = row.get('form')
                    if not '20220101' <= filed <= '20251231' or form not in FORMS:
                        continue
                    accession = row['accn']
                    start, end = row.get('start'), row.get('end')
                    amount = float(row['val'])
                    if not end or not isfinite(amount):
                        continue
                    filings[accession][(taxonomy, tag, unit, start, end)].add(amount)
                    info[accession] = (filed, form, clocks.get(accession, {}))
    return [(accn, *info[accn], facts) for accn, facts in filings.items()]


def pair(facts, taxonomy, tag, unit, current, prior):
    values = [facts.get((taxonomy, tag, unit, *period), set()) for period in (current, prior)]
    if all(len(value) == 1 for value in values):
        return tuple(next(iter(value)) for value in values)
    return None


def same_period(current, prior):
    start, end, old_start, old_end = [date.fromisoformat(day) for day in (*current, *prior)]
    return 350 <= (end - old_end).days <= 380 and abs((end - start).days - (old_end - old_start).days) <= 8


def comparable_operating(facts, filed, clock):
    end_cap = clock.get('period', filed)
    end_cap = min(end_cap, filed) if end_cap else filed
    pairs = defaultdict(set)
    for taxonomy, tag, unit, start, end in facts:
        if tag in REV and start and end.replace('-', '') <= end_cap:
            pairs[taxonomy, tag, unit].add((start, end))
    if not pairs:
        return None, 'NO_ENTITY_REVENUE'
    latest_end = max(end for periods in pairs.values() for _, end in periods)
    results = []
    for (taxonomy, rev_tag, unit), periods in pairs.items():
        for current in sorted(periods):
            start, end = current
            duration = (date.fromisoformat(end) - date.fromisoformat(start)).days
            if end != latest_end or not 70 <= duration <= 380:
                continue
            matches = [prior for prior in periods if same_period(current, prior)]
            if len(matches) != 1:
                continue
            revenue = pair(facts, taxonomy, rev_tag, unit, current, matches[0])
            if revenue is None or min(revenue) <= 0:
                continue
            for margin_tag in MARGIN:
                earnings = pair(facts, taxonomy, margin_tag, unit, current, matches[0])
                if earnings is None:
                    continue
                growth = revenue[0] / revenue[1] - 1
                margin = earnings[0] / revenue[0]
                delta = margin - earnings[1] / revenue[1]
                kind = 'ANNUAL' if duration >= 330 else 'QUARTER' if duration <= 110 else 'YTD_OR_INTERIM'
                result = {'revenue_yoy': growth, 'margin': margin, 'margin_change': delta,
                          'period_start': start, 'period_end': end, 'prior_period_end': matches[0][1],
                          'period_kind': kind, 'unit': unit, 'revenue_tag': rev_tag, 'margin_tag': margin_tag,
                          'improves': growth > 0 and delta > 0, 'evidence': 'ISSUER_CONSOLIDATED'}
                backlog = pair(facts, taxonomy, BACKLOG, unit, (None, end), (None, matches[0][1]))
                if backlog and backlog[1] > 0 and backlog[0] >= 0:
                    result['rpo_yoy_diagnostic_only'] = backlog[0] / backlog[1] - 1
                results.append(((duration, MARGIN.index(margin_tag), REV.index(rev_tag), taxonomy, unit), result))
                break
    if not results:
        return None, 'NO_COMPARABLE_REVENUE_AND_MARGIN'
    _, result = min(results, key=lambda item: item[0])
    return result, 'OBSERVED'


def operating_snapshot(source, cutoff, clocks=None):
    """Use the newest visible filing with revenue contexts; do not backfill an incomplete margin."""
    filings = normalize_filings(source, clocks or {}) if isinstance(source, dict) else source
    observable = []
    for accession, filed, form, clock, facts in filings:
        visible, basis = available(filed, clock, cutoff)
        if visible and any(key[1] in REV for key in facts):
            observable.append((filed, clock.get('accepted', ''), accession, form, clock, basis, facts))
    if not observable:
        return {'status': 'NO_ASOF_REVENUE_FILING'}
    filed, _, accession, form, clock, basis, facts = max(observable, key=lambda row: row[:3])
    base = {'filed': filed, 'accepted': clock.get('accepted', ''), 'accession': accession, 'form': form, 'clock': basis}
    cut_date = date(int(cutoff[:4]), int(cutoff[4:6]), int(cutoff[6:]))
    filed_date = date(int(filed[:4]), int(filed[4:6]), int(filed[6:]))
    if (cut_date - filed_date).days > 150:
        return {**base, 'status': 'STALE_150D'}
    result, status = comparable_operating(facts, filed, clock)
    return {**base, 'status': status, **(result or {})}


def clustered_groups(rows):
    unique = {}
    for row in rows:
        unique.setdefault(row['issuer'], row)
    groups = defaultdict(list)
    for row in unique.values():
        groups[row['industry']].append(row)
    comparable = [row for row in unique.values() if row['observed']]
    market = sum(row['passed'] for row in comparable) / len(comparable) if comparable else None
    result = {}
    for group, members in groups.items():
        observed = [row for row in members if row['observed']]
        passed = sum(row['passed'] for row in observed)
        coverage = len(observed) / len(members)
        rate = passed / len(observed) if observed else None
        qualifies = bool(group != 'UNKNOWN' and len(observed) >= 5 and coverage >= .5 and rate >= market + .10)
        result[group] = dict(issuers=len(members), observed=len(observed), passed=passed,
                             coverage=coverage, market_rate=market, pass_rate=rate, cluster=qualifies)
    return result
