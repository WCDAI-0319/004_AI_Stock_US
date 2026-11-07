"""Check whether Alpaca can serve dated, original-symbol SIP samples."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from tools.build_market_evidence import LOCAL, session_day
from tools.reconcile_us_universe import positive_bar


OUTPUT = LOCAL / "us-research-data-ready-20261107" / "alpaca"
API = "https://data.alpaca.markets/v2/stocks/bars"
SAMPLES = (
    ("2016-01-04", {"AAPL", "SPY"}, set()),
    ("2017-09-27", {"AAPL", "BABA", "SPY"}, {"ROKU"}),
    ("2017-09-28", {"AAPL", "BABA", "ROKU", "SPY"}, set()),
    ("2020-08-28", {"AAPL", "SPY"}, set()),
    ("2020-08-31", {"AAPL", "SPY"}, set()),
    ("2020-10-12", {"QQQ", "SPY"}, {"QQQM"}),
    ("2020-10-13", {"QQQ", "QQQM", "SPY"}, set()),
    ("2022-06-08", {"FB", "SPY"}, {"META"}),
    ("2022-06-09", {"META", "SPY"}, {"FB"}),
    ("2023-03-09", {"SIVB", "SBNY", "SPY"}, set()),
    ("2025-11-10", {"FI", "SPY"}, {"FISV"}),
    ("2025-11-11", {"FISV", "SPY"}, {"FI"}),
    ("2025-12-31", {"QQQ", "SPY"}, set()),
)


def request_url(day, symbols):
    session_day(day.replace("-", ""))
    if datetime.strptime(day, "%Y-%m-%d").date().isoformat() != day:
        raise ValueError("Alpaca requires a canonical date")
    # The exchange's midnight bar label is 04:00Z or 05:00Z.
    query = urlencode({"symbols": ",".join(sorted(symbols)), "timeframe": "1Day",
                       "start": f"{day}T00:00:00Z", "end": f"{day}T12:00:00Z",
                       "adjustment": "raw", "asof": "-", "feed": "sip", "limit": 100})
    return f"{API}?{query}"


def summarize(day, expected, negative_controls, payload):
    if payload.get("next_page_token"):
        raise ValueError("sample response was incomplete")
    bars = payload["bars"]
    if not isinstance(bars, dict) or bars.keys() - expected - negative_controls:
        raise ValueError("sample response has an invalid symbol mapping")
    positive = set()
    for symbol, rows in bars.items():
        if len(rows) != 1:
            raise ValueError(f"{symbol} does not have exactly one returned bar")
        row = rows[0]
        if row["t"] not in {f"{day}T04:00:00Z", f"{day}T05:00:00Z"}:
            raise ValueError(f"{symbol} returned an out-of-scope daily bar")
        fields = [day, *(str(row[field]) for field in ("o", "h", "l", "c", "v")), symbol]
        if positive_bar(fields)[0] != "POSITIVE":
            raise ValueError(f"{symbol} returned invalid or non-positive-volume OHLCV")
        positive.add(symbol)
    return {"positive_symbols": sorted(positive), "missing_expected": sorted(expected - positive),
            "present_unexpected": sorted(negative_controls & positive)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--anonymous", action="store_true", help="Check only the public access boundary")
    mode.add_argument("--local-use-authorized", action="store_true",
                      help="Use existing credentials after confirming local storage rights")
    args = parser.parse_args()
    headers = {"Accept": "application/json"}
    if args.local_use_authorized:
        key = os.environ.get("APCA_API_KEY_ID")
        secret = os.environ.get("APCA_API_SECRET_KEY")
        if not key or not secret:
            parser.exit(2, "Alpaca historical-data credentials are unavailable.\n")
    stamp = datetime.now(timezone.utc)
    directory = OUTPUT / stamp.strftime("%Y%m%dT%H%M%S%fZ")
    directory.mkdir(parents=True)
    receipts = []
    failed = False
    samples = SAMPLES[:1] if args.anonymous else SAMPLES
    try:
        for day, expected, negative_controls in samples:
            url = request_url(day, expected | negative_controls)
            entry = {"session": day, "url": url, "authenticated": args.local_use_authorized}
            receipts.append(entry)
            request = Request(url, headers=headers)
            if args.local_use_authorized:
                request.add_unredirected_header("APCA-API-KEY-ID", key)
                request.add_unredirected_header("APCA-API-SECRET-KEY", secret)
            try:
                with urlopen(request, timeout=20) as response:
                    if response.url != url:
                        raise ValueError("unexpected Alpaca redirect")
                    entry["http_status"] = response.status
                    if args.anonymous:
                        break
                    raw = response.read(100_001)
                if len(raw) > 100_000:
                    raise ValueError("sample response exceeds size limit")
                entry["sha256"] = sha256(raw).hexdigest()
                (directory / f"{day}.json").write_bytes(raw)
                entry.update(summarize(day, expected, negative_controls, json.loads(raw)))
                failed |= bool(entry["missing_expected"] or entry["present_unexpected"])
            except HTTPError as error:
                entry["http_status"] = error.code
                failed = True
                break
            except (URLError, TimeoutError, ValueError, KeyError, TypeError) as error:
                entry["error_type"] = type(error).__name__
                failed = True
                break
    finally:
        result = {"retrieved_at_utc": stamp.isoformat(), "requests": receipts}
        (directory / "receipt.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result))
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
