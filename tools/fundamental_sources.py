"""Build issuer coverage from historical SEC submissions and cache public company facts."""
import argparse
import csv
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
from io import TextIOWrapper
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zipfile import ZipFile

from tools.database_selection import bars, load_csv, universe
from tools.historical_research_db import CACHE as PREVIOUS_CACHE, LOCAL, ROOT, connect, digest

TASK = 'us-routing-fundamental-leadership-screen-20261118'
WORK = LOCAL / TASK
OUT = ROOT / 'RESULTS' / TASK
PREVIOUS = ROOT / 'RESULTS/us-historical-database-leadership-selection-longrun-20261117'
LIMIT = 231
FORMS = {'10-Q', '10-K', '20-F', '40-F', '6-K', '10-Q/A', '10-K/A', '20-F/A'}
DEFAULT_SUB = ('2022q4.zip', '2023q1.zip', '2025q1.zip')


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    scratch = path.with_suffix('.tmp')
    scratch.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    scratch.replace(path)


def name_key(name):
    words = re.findall(r'[A-Z0-9]+', name.upper().replace('&', ' AND '))
    while words and words[-1] in {'INC', 'INCORPORATED', 'CORP', 'CORPORATION', 'CO', 'COMPANY', 'LTD', 'LIMITED', 'PLC', 'LLC', 'NV', 'SA'}:
        words.pop()
    return ' '.join(words)


def submission_index(paths):
    issuers = defaultdict(dict)
    accepted = {}
    for path in paths:
        with ZipFile(path) as archive, archive.open('sub.txt') as stream:
            for row in csv.DictReader(TextIOWrapper(stream, encoding='utf-8', errors='replace'), delimiter='\t'):
                if row['form'] not in FORMS or not '20160101' <= row['filed'] <= '20251231':
                    continue
                cik = row['cik'].zfill(10)
                key = name_key(row['name'])
                prior = issuers[key].get(cik)
                if not prior or row['filed'] < prior['filed']:
                    issuers[key][cik] = {k: row[k] for k in ('name', 'filed', 'adsh', 'sic')}
                accepted[row['adsh']] = {k: row[k] for k in ('accepted', 'period', 'form', 'filed', 'sic')}
    return issuers, accepted


def period_cutoffs(calendar):
    return {f'{year}Q{q}': max(d for d in calendar if d < f'{year}{q*3-2:02d}01')
            for year in (2024, 2025) for q in (1, 2, 3, 4)}


def identity(issuer, cutoff, issuers):
    matches = issuers.get(name_key(issuer), {})
    if len(matches) != 1:
        return None, 'AMBIGUOUS_ISSUER_NAME' if matches else 'NO_HISTORICAL_CIK'
    cik, metadata = next(iter(matches.items()))
    return (cik, 'HISTORICAL_SUB_UNIQUE_NAME') if metadata['filed'] < cutoff else (None, 'HISTORICAL_NAME_NOT_YET_EVIDENCED')


def inventory():
    existing = LOCAL / 'us-pit-sector-30slot-20261107'
    paths = [existing / name for name in DEFAULT_SUB]
    acquisition = json.loads((WORK / 'sec-acquisition.json').read_bytes())
    paths += [Path(row['path']) for name, row in sorted(acquisition.items())
              if row['status'] == 'AVAILABLE' and not name.endswith('_notes.zip') and name not in DEFAULT_SUB]
    issuers, accepted = submission_index(paths)
    source = json.loads((PREVIOUS / 'SOURCES.json').read_bytes())
    exact = json.loads((PREVIOUS_CACHE / 'issuer-mappings.json').read_bytes())
    source_paths = {sha: Path(path) for _, sha, kind, path in source['database_sources'] if kind == 'financial_context_v2'}
    cache = {m['cik']: str(source_paths[m['sha256']]) for m in exact.values() if m['sha256'] in source_paths}
    eligible = [row for row in load_csv(PREVIOUS / 'SELECTION_FUNNEL.csv') if row['period'] >= '2024Q1' and row['kind'] == 'STOCK']
    catalog = {r['ticker'] for r in load_csv(ROOT / 'RESULTS/us-four-halfyear-ranking-extract-20261113/RANKINGS.csv') if r['type'] == 'ETF'}
    with connect() as db:
        calendar = sorted(bars(db, 'SPY', LIMIT))
        cutoffs = period_cutoffs(calendar)
        masters = {day: universe(db, day, catalog, LIMIT)[0] for day in ('20220927', '20240328', '20241203')}
    rows = []
    for row in eligible:
        period, ticker = row['period'], row['ticker']
        cutoff = cutoffs[period]
        master = masters[max(day for day in masters if day <= cutoff)]
        security = master[ticker]
        cik, provenance = identity(security['name'], cutoff, issuers)
        if ticker in exact:
            pinned = exact[ticker]['cik']
            if cik and cik != pinned:
                cik, provenance = None, 'PIN_AND_SUB_DISAGREE'
            else:
                cik, provenance = pinned, 'REUSED_PREDECESSOR_CIK_PROXY'
        rows.append({**security, 'period': period, 'cutoff': cutoff, 'cik': cik, 'mapping': provenance})
    candidates = sorted({row['cik'] for row in rows if row['cik']})
    for directory in (LOCAL / 'us-m-historical-universe-quality-migration-20261108',
                      LOCAL / 'us-gim-satellite-defense-matched-20261108'):
        for cik in candidates:
            path = directory / f'CIK{cik}.json'
            if path.is_file():
                cache.setdefault(cik, str(path))
    sec_indexes = [{'path': str(path), 'sha256': digest(path)} for path in paths]
    save(WORK / 'inventory.json', {'rows': rows, 'accepted': accepted, 'cache': cache, 'candidates': candidates,
                                   'sec_indexes': sec_indexes, 'cutoffs': cutoffs})
    print('Price-qualified stock-quarter rows:', len(rows), 'Mapped issuers:', len(candidates), 'Cached:', len(cache), flush=True)


def cached_receipt(cik, path, status):
    content = path.read_bytes()
    if str(json.loads(content)['cik']).zfill(10) != cik:
        raise ValueError('CIK differs from mapped issuer')
    return {'status': status, 'path': str(path), 'sha256': hashlib.sha256(content).hexdigest(), 'bytes': len(content)}


def fetch(cik, cache):
    url = f'https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json'
    path = WORK / 'companyfacts' / f'CIK{cik}.json'
    try:
        if cik in cache:
            return {'url': url, **cached_receipt(cik, Path(cache[cik]), 'REUSED_LOCAL')}
        if path.exists():
            return {'url': url, **cached_receipt(cik, path, 'HTTP_200_LOCAL_CACHE')}
        request = Request(url, headers={'User-Agent': '004 Historical Research/1.0', 'Accept': 'application/json'})
        with urlopen(request, timeout=15) as response:
            content = response.read()
        if str(json.loads(content)['cik']).zfill(10) != cik:
            raise ValueError('CIK differs from mapped issuer')
        scratch = path.with_suffix('.tmp')
        scratch.write_bytes(content)
        scratch.replace(path)
        return {'url': url, 'status': 'HTTP_200', 'path': str(path), 'bytes': len(content),
                'sha256': hashlib.sha256(content).hexdigest(), 'utc': datetime.now(timezone.utc).isoformat()}
    except HTTPError as exc:
        return {'url': url, 'status': f'HTTP_{exc.code}', 'utc': datetime.now(timezone.utc).isoformat()}
    except (OSError, ValueError) as exc:
        return {'url': url, 'status': 'UNAVAILABLE', 'error': str(exc)}


def acquire(max_requests=None):
    data = json.loads((WORK / 'inventory.json').read_bytes())
    receipt = WORK / 'companyfacts-receipts.json'
    results = json.loads(receipt.read_bytes()) if receipt.exists() else {}
    (WORK / 'companyfacts').mkdir(exist_ok=True)
    pending = [cik for cik in data['candidates'] if cik not in results]
    denied = any(row['status'] in ('HTTP_403', 'HTTP_429') for row in results.values())
    cached = [cik for cik in pending if cik in data['cache']]
    for cik in cached:
        results[cik] = fetch(cik, data['cache'])
    pending = [cik for cik in pending if cik not in results]
    if max_requests is not None:
        pending = pending[:max_requests]
    # Four starts per second or slower, with no automatic retries of access denials.
    with ThreadPoolExecutor(max_workers=4) as pool:
        for offset in range(0, len(pending), 4):
            if denied:
                break
            start = time.monotonic()
            batch = pending[offset:offset + 4]
            for cik, row in zip(batch, pool.map(lambda cik: fetch(cik, data['cache']), batch)):
                results[cik] = row
                denied |= row['status'] in ('HTTP_403', 'HTTP_429')
            if offset % 40 == 0 or denied:
                print('Financial source receipts:', len(results), 'access denied:', denied, flush=True)
                save(receipt, results)
            time.sleep(max(0, 1 - (time.monotonic() - start)))
    save(receipt, results)
    print('Acquisition completed:', len(results), '/', len(data['candidates']), 'access denied:', denied, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory-only', action='store_true')
    parser.add_argument('--acquire-existing-inventory', action='store_true')
    parser.add_argument('--max-requests', type=int)
    args = parser.parse_args()
    if not args.acquire_existing_inventory:
        inventory()
    if not args.inventory_only:
        acquire(args.max_requests)
