"""Fetch and audit fixed historical reference and unadjusted bar samples."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from tools.build_market_evidence import WORK, session_day


API = "https://api.massive.com"
REFERENCE = "/v3/reference/tickers"
DATES = (
    "20160104", "20170103", "20200828", "20200831", "20220608",
    "20220609", "20230309", "20230313", "20230328", "20250918", "20251231",
)
SAMPLES = {"AAPL", "FB", "META", "QQQ", "SBNY", "SPY"}


def safe_endpoint(url, expected_path):
    parts = urlsplit(url)
    if (parts.scheme, parts.netloc, parts.path) != ("https", "api.massive.com", expected_path):
        raise ValueError("unexpected Massive request destination")
    query = [(key, value) for key, value in parse_qsl(parts.query)
             if key.casefold() != "apikey"]
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), ""))


def fetch(url, expected_path, api_key, directory, name):
    url = safe_endpoint(url, expected_path)
    request = Request(url, headers={"Accept": "application/json"})
    request.add_unredirected_header("Authorization", f"Bearer {api_key}")
    with urlopen(request, timeout=40) as response:
        if response.url != url:
            raise ValueError("Massive response redirected")
        data = response.read(12_000_001)
    if len(data) > 12_000_000:
        raise ValueError("Massive sample response exceeds the size limit")
    payload = json.loads(data)
    if payload.get("status") != "OK" or not isinstance(payload.get("results"), list):
        raise ValueError("Massive did not return a successful list response")
    (directory / name).write_bytes(data)
    return payload, {
        "url": url, "sha256": sha256(data).hexdigest(), "file": name,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
    }


def index_rows(rows, ticker_field):
    by_symbol = {}
    for row in rows:
        ticker = row[ticker_field]
        if not ticker or ticker in by_symbol:
            raise ValueError("missing or duplicated ticker in one session")
        by_symbol[ticker] = row
    return by_symbol


def valid_bar(row):
    try:
        op, hi, lo, close, volume = (Decimal(str(row[key])) for key in ("o", "h", "l", "c", "v"))
        return (all(value.is_finite() for value in (op, hi, lo, close, volume))
                and 0 < lo <= min(op, close) <= max(op, close) <= hi and volume > 0)
    except (InvalidOperation, KeyError):
        return False


def reference_rows(day, api_key, directory):
    query = urlencode({"market": "stocks", "date": day, "active": "true", "limit": 1000})
    url = f"{API}{REFERENCE}?{query}"
    visited = set()
    rows, receipts = [], []
    while url:
        url = safe_endpoint(url, REFERENCE)
        if url in visited or len(visited) >= 100:
            raise ValueError("Massive reference pagination did not terminate normally")
        visited.add(url)
        payload, receipt = fetch(url, REFERENCE, api_key, directory, f"reference-{len(visited):02}.json")
        rows.extend(payload["results"])
        receipts.append(receipt)
        url = payload.get("next_url")
    if not rows:
        raise ValueError("Massive returned an empty reference session")
    return index_rows(rows, "ticker"), receipts


def compare_session(day, api_key, directory):
    date = datetime.strptime(session_day(day), "%Y%m%d").date().isoformat()
    path = f"/v2/aggs/grouped/locale/us/market/stocks/{date}"
    # Check price entitlement before downloading all reference pages for the session.
    payload, receipt = fetch(f"{API}{path}?adjusted=false&include_otc=false",
                             path, api_key, directory, "unadjusted-bars.json")
    if (payload.get("adjusted") is not False or not payload["results"]
            or payload.get("resultsCount") != len(payload["results"])):
        raise ValueError("Massive bars are adjusted, empty or incomplete")
    bars = index_rows(payload["results"], "T")
    positive = {symbol for symbol, bar in bars.items() if not bar.get("otc") and valid_bar(bar)}
    reference, receipts = reference_rows(date, api_key, directory)
    joined = reference.keys() & positive
    report = {
        "session": date, "reference_symbols": len(reference), "positive_bars": len(positive),
        "exact_symbol_matches": len(joined),
        "positive_bars_absent_from_reference": len(positive - reference.keys()),
        "reference_without_positive_bar": len(reference.keys() - positive),
        "reference_without_type": sum(not row.get("type") for row in reference.values()),
        "reference_without_primary_exchange": sum(not row.get("primary_exchange") for row in reference.values()),
        "reference_without_figi": sum(not (row.get("share_class_figi") or row.get("composite_figi"))
                                      for row in reference.values()),
        "samples": {symbol: {"reference": reference.get(symbol), "bar": bars.get(symbol)}
                    for symbol in sorted(SAMPLES)},
        "receipts": [receipt, *receipts], "admission": "PENDING_INDEPENDENT_VALIDATION",
    }
    (directory / "coverage.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return {key: value for key, value in report.items() if key not in {"samples", "receipts"}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", choices=DATES, action="append", help="Default runs the fixed sample set")
    args = parser.parse_args()
    api_key = os.environ.get("MASSIVE_API_KEY") or os.environ.get("POLYGON_API_KEY")
    if not api_key:
        parser.exit(2, "Massive historical entitlement could not be checked: no configured credential.\n")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    for day in args.date or DATES:
        directory = WORK / "massive-evaluation" / stamp / day
        directory.mkdir(parents=True, exist_ok=False)
        try:
            print(json.dumps(compare_session(day, api_key, directory)), flush=True)
        except HTTPError as error:
            parser.exit(2, f"Massive historical request for {day} returned HTTP {error.code}.\n")
        except (URLError, TimeoutError):
            parser.exit(2, f"Massive historical request for {day} could not be completed.\n")
        except (ValueError, KeyError, TypeError):
            parser.exit(2, f"Massive historical response for {day} failed validation.\n")


if __name__ == "__main__":
    main()
