"""Check a normalized, date-limited QQQ/SPY OHLCV export against session dates."""

import argparse
import csv
import hashlib
import io
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path


COLUMNS = ["date", "symbol", "open", "high", "low", "close", "volume"]
FIRST = date(2016, 1, 1)
LAST = date(2025, 12, 31)


def check_rows(stream, sessions):
    if not sessions or min(sessions) < FIRST or max(sessions) > LAST:
        raise ValueError("expected sessions must be within 2016 warmup–2025")
    expected = {(day, symbol) for day in sessions for symbol in ("QQQ", "SPY")}
    seen = set()
    reader = csv.DictReader(stream)
    if reader.fieldnames != COLUMNS:
        raise ValueError("expected " + ",".join(COLUMNS))
    for row in reader:
        try:
            day = date.fromisoformat(row["date"])
            key = (day, row["symbol"])
            if key not in expected or key in seen:
                raise ValueError("unexpected or duplicate symbol/session")
            if None in row or any(value is None for value in row.values()):
                raise ValueError("wrong column count")
            op, hi, lo, cl = (Decimal(row[field]) for field in COLUMNS[2:6])
            if not all(value.is_finite() and value > 0 for value in (op, hi, lo, cl)):
                raise ValueError("invalid price")
            if not (lo <= min(op, cl) <= max(op, cl) <= hi) or int(row["volume"]) <= 0:
                raise ValueError("invalid OHLC or volume")
            seen.add(key)
        except (ValueError, TypeError, InvalidOperation) as exc:
            raise ValueError(f"row {reader.line_num}: {exc}") from exc
    if expected != seen:
        raise ValueError(f"missing {len(expected - seen)} expected symbol/session rows")
    return len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bars", type=Path)
    parser.add_argument("sessions", type=Path, help="verified session dates, one ISO date per line")
    args = parser.parse_args()
    try:
        session_list = [date.fromisoformat(line) for line in
                        args.sessions.read_text(encoding="utf-8-sig").splitlines()]
        if session_list != sorted(set(session_list)):
            raise ValueError("sessions must be unique and increasing")
        payload = args.bars.read_bytes()
        count = check_rows(io.StringIO(payload.decode("utf-8-sig")), set(session_list))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"BLOCKED: {exc}\n")
    print(f"PASS structure only: rows={count}, first={session_list[0]}, last={session_list[-1]}")
    print(f"normalized_sha256={hashlib.sha256(payload).hexdigest()}")


if __name__ == "__main__":
    main()
