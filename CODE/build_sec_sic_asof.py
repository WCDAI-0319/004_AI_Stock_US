"""Build filing-time SEC SIC observations from official Financial Statement ZIPs.

Only reports EDGAR filing-time SIC. It does not infer historical tickers,
exchange eligibility, ETF classification, or the true effective date of a SIC change.
"""
import argparse
import csv
import io
import json
import re
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

FORMS = {'10-K', '10-K/A', '10-Q', '10-Q/A', '20-F', '20-F/A', '40-F', '40-F/A'}
FIELDS = ('cik', 'company_name', 'sic', 'accepted_at_et', 'filing_date', 'form',
          'accession', 'source_zip', 'edgar_filing_url', 'pit_status')


def parse_accepted(value):
    # The SEC ZIP emits fractional seconds (often ".0"). Preserve precision
    # for as-of comparisons and keep the source timezone convention (ET).
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:\.\d{1,6})?", value):
        raise ValueError(f"Invalid SEC accepted timestamp: {value}")
    return datetime.fromisoformat(value)


def parse_zip(path):
    with ZipFile(path) as z:
        candidates = [n for n in z.namelist() if n.rsplit('/', 1)[-1].lower() in ('sub.txt', 'sub.tsv')]
        if len(candidates) != 1:
            raise ValueError(f'Expected single SUB file in {path}, got {candidates}')
        with z.open(candidates[0]) as f:
            rows = csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig', newline=''), delimiter='\t')
            required = {'adsh', 'cik', 'name', 'sic', 'form', 'filed', 'accepted'}
            if not required.issubset(rows.fieldnames or []):
                raise ValueError(f'Missing official SUB columns: {required - set(rows.fieldnames or [])}')
            for row in rows:
                if row['form'] not in FORMS:
                    continue
                accepted = row['accepted'].strip()
                dt = parse_accepted(accepted)
                cik = row['cik'].strip().zfill(10)
                sic = row['sic'].strip()
                if sic and (not sic.isdigit() or len(sic) > 4):
                    raise ValueError(f'Invalid SIC: {sic}')
                accession = row['adsh'].strip()
                yield {
                    'cik': cik, 'company_name': row['name'].strip(),
                    'sic': sic.zfill(4) if sic else '', 'accepted_at_et': dt.isoformat(sep=' '),
                    'filing_date': row['filed'].strip(), 'form': row['form'],
                    'accession': accession, 'source_zip': Path(path).name,
                    'edgar_filing_url': f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace("-", "")}/{accession}-index.html',
                    'pit_status': 'FILING_TIME_SIC_OBSERVED' if sic else 'SIC_MISSING',
                }


def extract(paths, cutoff):
    # Include only filings accepted at or before the cutoff, never after.
    d = parse_accepted(cutoff)
    distinct = {}
    for p in paths:
        for row in parse_zip(p):
            if parse_accepted(row['accepted_at_et']) <= d:
                key = row['accession']
                if key in distinct and distinct[key] != row:
                    raise ValueError(f'Conflicting duplicate accession: {key}')
                distinct[key] = row
    return sorted(distinct.values(), key=lambda x: (x['cik'], x['accepted_at_et'], x['accession']))


def asof(observations, asof_et):
    t = parse_accepted(asof_et)
    current = {}
    for r in observations:
        if parse_accepted(r['accepted_at_et']) <= t:
            current[r['cik']] = r
    return sorted(current.values(), key=lambda r: r['cik'])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--zip', action='append', required=True, help='SEC YYYYqN.zip, repeated')
    p.add_argument('--cutoff', default='2025-12-31 23:59:59', help='ET YYYY-MM-DD HH:MM:SS')
    p.add_argument('--asof', help='If set, retain latest filing per CIK accepted by this ET time')
    p.add_argument('--out', required=True, help='output CSV')
    args = p.parse_args()
    observations = extract(args.zip, args.cutoff)
    rows = asof(observations, args.asof) if args.asof else observations
    with open(args.out, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({'rows': len(rows), 'ciks': len({r['cik'] for r in rows}),
                      'missing_sic': sum(not r['sic'] for r in rows),
                      'source_zip_count': len(args.zip), 'asof': args.asof,
                      'disclaimer': 'CIK/SIC only; SEC quarterly SUB excludes some issuers; ticker/ETF/PIT membership NOT verified'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
