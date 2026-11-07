"""Audit Stooq's US daily ZIP locally without loading prices outside 2016–2025."""

import argparse
from collections import Counter, defaultdict
from datetime import date
from hashlib import file_digest
import json
from math import isfinite
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


FIRST = b"20160101"
LAST = b"20251231"
HEADER = b"<TICKER>,<PER>,<DATE>,<TIME>,<OPEN>,<HIGH>,<LOW>,<CLOSE>,<VOL>,<OPENINT>"
SAMPLES = frozenset("QQQ SPY QQQM SGOV TSLA TWTR ATVI SBNY FB META".split())
SNAPSHOTS = (b"20170103", b"20200102", b"20250918")
LOCAL_DATA = Path(__file__).resolve().parents[1] / "DATA/local"


def audit(path, calendar):
    sessions = {day.isoformat().replace("-", "").encode("ascii") for day in calendar}
    categories = Counter()
    files_by_year = defaultdict(Counter)
    counts = Counter()
    raw_symbols = Counter()
    snapshots = {day.decode(): defaultdict(list) for day in SNAPSHOTS}
    samples = defaultdict(list)
    with path.open("rb") as stream:
        sha256 = file_digest(stream, "sha256").hexdigest()
    with ZipFile(path) as archive:
        for item in archive.infolist():
            if item.is_dir():
                continue
            name = PurePosixPath(item.filename)
            if name.parts[:3] != ("data", "daily", "us") or not name.name.endswith(".us.txt"):
                raise ValueError(f"Unexpected member {name}")
            category = name.parts[3]
            symbol = name.name[:-7].upper()
            expected_ticker = f"{symbol}.US".encode("ascii")
            categories[category] += 1
            raw_symbols[symbol] += 1
            dates = set()
            last_day = b""
            sample_closes = {}
            # Continue streaming the member to EOF for ZIP CRC. Ignore all
            # other fields as soon as its date falls outside the research window.
            with archive.open(item) as rows:
                header = rows.readline().strip()
                if item.file_size == 0:
                    counts["empty_members"] += 1
                    continue
                if header != HEADER:
                    raise ValueError(f"Unexpected columns in {name}")
                for line in rows:
                    prefix = line.split(b",", 3)
                    if len(prefix) != 4 or len(prefix[2]) != 8 or not prefix[2].isdigit():
                        raise ValueError(f"Invalid date field in {name}")
                    day = prefix[2]
                    if not FIRST <= day <= LAST:
                        continue
                    counts["rows"] += 1
                    if day in dates:
                        counts["duplicate_member_dates"] += 1
                    if day < last_day:
                        counts["out_of_order_rows"] += 1
                    last_day = day
                    dates.add(day)
                    if day not in sessions:
                        counts["off_calendar_rows"] += 1
                    parts = prefix[3].rstrip().split(b",")
                    if prefix[0] != expected_ticker or prefix[1] != b"D" or len(parts) != 7:
                        counts["invalid_shape_rows"] += 1
                        continue
                    try:
                        opening, high, low, close, volume = map(float, parts[1:6])
                    except ValueError:
                        counts["invalid_ohlcv_rows"] += 1
                        continue
                    if (
                        not all(map(isfinite, (opening, high, low, close, volume)))
                        or not 0 < low <= min(opening, close) <= max(opening, close) <= high
                        or volume < 0
                    ):
                        counts["invalid_ohlcv_rows"] += 1
                        continue
                    if volume == 0:
                        counts["zero_volume_rows"] += 1
                    elif day in SNAPSHOTS:
                        snapshots[day.decode()][category].append(symbol)
                    if symbol in SAMPLES:
                        sample_closes[day.decode()] = parts[4].decode("ascii")
            if dates:
                for year in {day[:4].decode() for day in dates}:
                    files_by_year[year][category] += 1
            if symbol in SAMPLES:
                samples[symbol].append({
                    "category": category,
                    "first": min(dates).decode() if dates else None,
                    "last": max(dates).decode() if dates else None,
                    "sessions": len(dates),
                    "closes": sample_closes,
                })
    return {
        "archive_bytes": path.stat().st_size,
        "archive_sha256": sha256,
        "crc_all_members_read": True,
        "file_categories": dict(categories),
        "repeated_ticker_files": {symbol: count for symbol, count in raw_symbols.items() if count > 1},
        "counts": dict(counts),
        "files_by_year": dict(sorted(files_by_year.items())),
        "positive_volume_snapshots": snapshots,
        "samples": samples,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("calendar", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not all(path.resolve().is_relative_to(LOCAL_DATA.resolve())
               for path in (args.archive, args.calendar, args.output)):
        parser.error("archive, calendar and output must be under DATA/local")
    calendar = [date.fromisoformat(line) for line in
                args.calendar.read_text(encoding="utf-8-sig").splitlines()]
    if (not calendar or calendar != sorted(set(calendar))
            or calendar[0] < date(2016, 1, 1) or calendar[-1] > date(2025, 12, 31)):
        parser.error("expected unique ordered sessions in 2016–2025")
    result = audit(args.archive, calendar)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"CRC read passed for {sum(result['file_categories'].values())} data members")
    print(json.dumps(result["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
