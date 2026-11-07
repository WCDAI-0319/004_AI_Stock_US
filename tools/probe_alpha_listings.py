"""Check dated Alpha Vantage listings against 004's exchange observations."""

import argparse
from collections import Counter
from contextlib import closing
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
import json
import os
import sqlite3
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from tools.build_market_evidence import WORK, session_day


ENDPOINT = "https://www.alphavantage.co/query"
DATES = ("20170103", "20240328", "20251128")
EXPECTED_FIELDS = {"symbol", "name", "exchange", "assetType", "ipoDate", "delistingDate", "status"}


def parse_listings(raw):
    reader = csv.DictReader(StringIO(raw.decode("utf-8-sig")))
    if not EXPECTED_FIELDS <= set(reader.fieldnames or ()):
        raise ValueError("the provider did not return its listing CSV")
    rows = list(reader)
    if not rows or any(not row.get("symbol") or None in row or None in row.values() for row in rows):
        raise ValueError("listing rows are empty or malformed")
    return rows


def compare(db, day, rows):
    date = datetime.strptime(session_day(day), "%Y%m%d").date().isoformat()
    symbols = {row["symbol"] for row in rows}
    evidence = db.execute("""
        SELECT source_id, count(DISTINCT symbol) FROM directory_observation
        WHERE session = ? GROUP BY source_id ORDER BY source_id
    """, (day,)).fetchall()
    counts = [
        {"source": source, "reference_symbols": count,
         "exact_symbol_matches": sum(symbol in symbols for symbol, in db.execute("""
            SELECT DISTINCT symbol FROM directory_observation
            WHERE session = ? AND source_id = ?
         """, (day, source)))}
        for source, count in evidence
    ]
    # CTA positive-volume summaries are trade evidence, not a listing denominator.
    traded = {symbol for symbol, in db.execute("""
        SELECT DISTINCT symbol FROM cta_trade_summary WHERE session = ? AND consolidated_volume > 0
    """, (day,))}
    return {
        "rows": len(rows), "unique_symbols": len(symbols),
        "by_asset_type": dict(Counter(row["assetType"] for row in rows)),
        "by_exchange": dict(Counter(row["exchange"] for row in rows)),
        "by_status": dict(Counter(row["status"] for row in rows)),
        "ipo_after_requested_date": sum(
            row["ipoDate"] > date for row in rows if len(row["ipoDate"]) == 10
        ),
        "delisting_on_or_before_requested_date": sum(
            row["delistingDate"] <= date for row in rows if len(row["delistingDate"]) == 10
        ),
        "directory_comparisons": counts,
        "cta_positive_volume_symbols": len(traded),
        "cta_positive_volume_exact_symbol_matches": len(traded & symbols),
    }


def fetch_listings(day, state, api_key):
    day = datetime.strptime(session_day(day), "%Y%m%d").date().isoformat()
    params = {"function": "LISTING_STATUS", "date": day, "state": state}
    query = urlencode({**params, "apikey": api_key})
    with urlopen(f"{ENDPOINT}?{query}", timeout=30) as response:
        raw = response.read(8_000_001)
    if len(raw) > 8_000_000:
        raise ValueError("listing response exceeds the size limit")
    return raw, {
        "url": f"{ENDPOINT}?{urlencode(params)}",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "sha256": sha256(raw).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=session_day, action="append")
    parser.add_argument("--state", choices=("active", "delisted"), action="append")
    args = parser.parse_args()
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY") or os.getenv("ALPHAVANTAGE_API_KEY")
    if not api_key:
        parser.exit(2, "No local Alpha Vantage API credential is configured.\n")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = WORK / "alpha-vantage-evaluation" / stamp
    directory.mkdir(parents=True, exist_ok=False)
    db_path = (WORK / "market-evidence.sqlite").resolve().as_uri()
    with closing(sqlite3.connect(f"{db_path}?mode=ro", uri=True)) as db:
        for day in args.date or DATES:
            for state in args.state or ("active", "delisted"):
                label = f"{day}-{state}"
                try:
                    raw, receipt = fetch_listings(day, state, api_key)
                    rows = parse_listings(raw)
                except HTTPError as error:
                    parser.exit(2, f"Alpha Vantage {label} returned HTTP {error.code}.\n")
                except (URLError, TimeoutError, ValueError):
                    parser.exit(2, f"Alpha Vantage {label} did not return a usable listing file.\n")
                result = compare(db, day, rows)
                (directory / f"{label}.csv").write_bytes(raw)
                (directory / f"{label}.json").write_text(json.dumps(
                    {"receipt": receipt, **result}, indent=2,
                ) + "\n", encoding="utf-8")
                print(json.dumps({"sample": label, **result}), flush=True)


if __name__ == "__main__":
    main()
