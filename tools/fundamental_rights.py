"""Local evaluation of raw price and entitlement prerequisites for fixed eight-quarter portfolios."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal
from http.cookiejar import CookieJar
from io import StringIO
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener

from tools.database_audit import window
from tools.database_selection import bars, load_csv
from tools.fundamental_leadership import BENCHMARKS, write
from tools.fundamental_sources import LIMIT, OUT, PREVIOUS, WORK, save
from tools.historical_research_db import ROOT, connect, digest

URL = 'https://api.kibot.com/?'
RIGHTS = 'https://www.kibot.com/license.html'


def raw_days(content):
    dates = []
    for fields in csv.reader(StringIO(content.decode('ascii'))):
        if len(fields) != 6:
            raise ValueError('Response is not a six-column daily bar')
        day = datetime.strptime(fields[0], '%m/%d/%Y').strftime('%Y%m%d')
        if not '20240101' <= day <= '20251231':
            raise ValueError('Response exceeded the requested historical boundary')
        open_, high, low, close, volume = map(Decimal, fields[1:])
        if not 0 < low <= min(open_, close) <= max(open_, close) <= high or volume <= 0:
            continue
        dates.append(day)
    if not dates or dates != sorted(set(dates)):
        raise ValueError('Missing or unordered valid daily bars')
    return dates


def raw_evaluation(tickers):
    directory = WORK / 'kibot-evaluation'
    directory.mkdir(exist_ok=True)
    receipt = directory / 'receipts.json'
    outcomes = json.loads(receipt.read_bytes()) if receipt.exists() else {}
    pending = sorted(set(tickers) - outcomes.keys())
    blocked = {'GUEST_LOGIN_DENIED', 'GUEST_ACCESS_DENIED', 'HTTP_401', 'HTTP_402', 'HTTP_403', 'HTTP_429'}
    if not pending or any(row['status'] in blocked for row in outcomes.values()):
        return outcomes
    opener = build_opener(HTTPCookieProcessor(CookieJar()))
    try:
        with opener.open(URL + urlencode({'action': 'login', 'user': 'guest', 'password': 'guest'}), timeout=15) as login:
            acknowledgement = login.read(128).decode('ascii', 'replace')
            if not (login.status == 200 and acknowledgement.startswith('200')):
                raise ValueError('Kibot public guest login was not acknowledged')
    except (ValueError, OSError) as exc:
        outcomes['__guest_login__'] = {'status': 'GUEST_LOGIN_DENIED', 'error': str(exc), 'rights': RIGHTS}
        save(receipt, outcomes)
        return outcomes
    for ticker in pending:
        params = {'action': 'history', 'symbol': ticker, 'interval': 'daily', 'unadjusted': '1',
                  'startdate': '01/01/2024', 'enddate': '12/31/2025'}
        url = URL + urlencode(params)
        try:
            with opener.open(url, timeout=15) as response:
                content = response.read()
            if content[:3] in (b'401', b'402', b'403', b'429'):
                outcomes[ticker] = {'status': 'GUEST_ACCESS_DENIED', 'url': url, 'rights': RIGHTS}
                break
            days = raw_days(content)
            path = directory / f'{ticker}.csv'
            path.write_bytes(content)
            outcomes[ticker] = {'status': 'AVAILABLE_EVALUATION_ONLY', 'path': str(path), 'sha256': digest(path),
                                'url': url, 'rights': RIGHTS, 'valid_days': len(days)}
        except HTTPError as exc:
            outcomes[ticker] = {'status': f'HTTP_{exc.code}', 'url': url}
            if exc.code in (401, 402, 403, 429):
                break
        except (ValueError, OSError, ArithmeticError) as exc:
            outcomes[ticker] = {'status': 'INVALID_OR_ABSENT', 'error': str(exc), 'url': url}
        save(receipt, outcomes)
    save(receipt, outcomes)
    print('Kibot raw evaluation receipts:', dict(Counter(r['status'] for r in outcomes.values())), flush=True)
    return outcomes


def audit(fixed_only=False, download=False):
    prior = load_csv(PREVIOUS / 'TOP10.csv')
    periods = sorted({r['period'] for r in prior})
    prior += [{'period': p, 'ticker': t} for p in periods for t in BENCHMARKS]
    prior_names = {r['ticker'] for r in prior}
    assert len(prior_names) == 54
    current = [] if fixed_only else load_csv(OUT / 'TOP10.csv')
    symbols = prior_names | {r['ticker'] for r in current}
    receipts = WORK / 'kibot-evaluation/receipts.json'
    prices = raw_evaluation(symbols) if download else json.loads(receipts.read_bytes()) if receipts.exists() else {}
    with connect() as db:
        cal = sorted(bars(db, 'SPY', LIMIT))
        assert cal[-1] == '20251231'
        dates = {}
        for ticker, price in prices.items():
            if price['status'] == 'AVAILABLE_EVALUATION_ONLY':
                path = Path(price['path'])
                if digest(path) != price['sha256']:
                    raise ValueError(f'Kibot cache SHA mismatch: {ticker}')
                dates[ticker] = set(raw_days(path.read_bytes()))
    distributions = {}
    manifest = json.loads((ROOT / 'DATA/SOURCE_MANIFEST.json').read_bytes())
    for source in manifest['datasets']:
        path = ROOT / source['local_path']
        if digest(path) != source['sha256']:
            raise ValueError(f"Issuer distribution SHA mismatch: {source['symbol']}")
        distributions[source['symbol']] = sum('2024-01-01' <= r['ex_date'] <= '2025-12-31' for r in load_csv(path))
    events = load_csv(OUT / 'ISSUER_ACTION_SAMPLES.csv')
    distributions['SMH'] = sum(r['ticker']=='SMH' and r['event']=='CASH_DISTRIBUTION' for r in events)
    actions = {r['ticker']: f"{r['event']} {r['ex_or_effective_date']} {r['gross_per_share_usd_or_ratio']}"
               for r in events if r['event'] != 'CASH_DISTRIBUTION'}
    cases = [('PREDECESSOR_FIXED_AND_BENCHMARKS', prior), ('NEW_OPERATING_TOP10', current)]
    result = []
    for stage, members in cases:
        for row in members:
            period, ticker = row['period'], row['ticker']
            entry, mark, end, days = window(period, cal)
            supplied = dates.get(ticker, set())
            result.append({'cohort': stage, 'period': period, 'ticker': ticker, 'raw_eval_status': prices.get(ticker, {}).get('status', 'UNKNOWN_NOT_RETRIEVED'),
                           'eval_raw_days_present': sum(d in supplied for d in days), 'expected_days': len(days),
                           'eval_entry_open_available': entry in supplied, 'eval_exit_open_available': end in supplied if end else 'UNKNOWN_SEALED',
                           'issuer_cash_events_2024_2025': distributions.get(ticker), 'complete_cash_entitlements': 'UNKNOWN',
                           'documented_split_or_spinoff': actions.get(ticker, ''),
                           'complete_split_share_history': 'UNKNOWN', 'verified_execution_price': 'UNKNOWN',
                           'account_gate': 'BLOCKED_RAW_EXECUTION_AND_COMPLETE_ENTITLEMENTS', 'cagr': 'UNKNOWN'})
    write('ACCOUNT_PREREQUISITES.csv', result, WORK if fixed_only else OUT)
    save((WORK if fixed_only else OUT) / 'RIGHTS_AUDIT.json', {'prior_fixed_unique_symbols': len(prior_names),
         'combined_unique_symbols': len(symbols), 'symbol_eval_raw_available': len(symbols & dates.keys()),
         'prior_fixed_eval_raw_available': len(prior_names & dates.keys()),
         'stock_quarter_prerequisite_rows': len(result), 'admitted_complete_account_inputs': 0,
         'prior_full_quarter_raw_paths_in_guest_evaluation': sum(r['expected_days'] == r['eval_raw_days_present'] for r in result if r['cohort'].startswith('PREDECESSOR')),
         'verified_issuer_cash_component_counts': distributions, 'provider_evaluation_rights': RIGHTS,
         'raw_eval_source_sha256': {ticker: prices[ticker]['sha256'] for ticker in sorted(symbols & dates.keys())}})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixed-only', action='store_true')
    parser.add_argument('--download', action='store_true')
    args = parser.parse_args()
    audit(args.fixed_only, args.download)
