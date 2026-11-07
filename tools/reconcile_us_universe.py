"""Build local CTA gap and Nasdaq historical directory evidence for 004."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import gzip
from hashlib import file_digest
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile


LOCAL = Path(__file__).resolve().parents[1] / "DATA/local"
STOOQ = LOCAL / "us-stooq-browser-acquisition-20261107"
OUTPUT = LOCAL / "us-pit-universe-gap-reconciliation-20261107"
CTA_DAY = "20250918"
CTA_DAYS = ("20170103", "20200102", CTA_DAY)
NASDAQ_DAYS = ("20200130", "20251128")
ARCHIVED_NASDAQ = {
    "20170912": "20170912200147",
    "20171215": "20171216211803",
}
SIMPLE = re.compile(r"[A-Z0-9]+")
ETF_SUBTYPES = {"E", "I", "MF"}
VERIFIED_ALIASES = {
    "SPLG": ("SPYM", "2025-10-31", "State Street SPDR Portfolio S&P 500 ETF", "ETF",
             "https://www.ssga.com/us/en/intermediary/library-content/products/fund-docs/etfs/us/information-schedules/ap-notice/notice-to-aps-ticker-fund-name-and-benchmark-index-name-changes-10-31-25.pdf"),
    "FI": ("FISV", "2025-11-11", "Fiserv, Inc.", "COMMON_STOCK",
           "https://www.sec.gov/Archives/edgar/data/798354/000119312525254670/d17957d8k.htm"),
    "MMC": ("MRSH", "2026-01-14", "Marsh & McLennan Companies, Inc.", "COMMON_STOCK",
            "https://www.marsh.com/en/corp/about/news/marsh-mclennan-to-change-nyse-symbol-to-mrsh.html"),
}


def cta_consolidated(path):
    """Keep the last published consolidated equity revision for each symbol."""
    data = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        next(stream)  # File generation date line, followed by the field names.
        rows = csv.DictReader(stream)
        legacy = "MsgType" in rows.fieldnames
        for row in rows:
            if legacy:
                if row["MsgType"] != "Con_EOD" or row["MsgCat"] != "Equity" or row["Suffix"].strip():
                    continue
                symbol = row["Symbol"].strip()
                market = f"CTA_NETWORK_{row['Network'].strip()}_PRIMARY_LISTING_UNKNOWN"
                volume, last, high, low = (row[key] for key in
                    ("TotVolume", "LastPrice", "HighPrice", "LowPrice"))
            else:
                if (row["Msg Cat/Type"] not in {"ConsEOD", "ConsolidatedEODSummary"}
                        or row["instrumentType"] != "Equity"):
                    continue
                symbol = row["Symbol"].strip()
                market = row["primaryListingMarketPartiId"].strip()
                volume, last, high, low = (row[key] for key in
                    ("totalVolume", "lastClosePrice", "highPrice", "lowPrice"))
            if SIMPLE.fullmatch(symbol):
                data[symbol] = {
                    "market": market,
                    "volume": int(volume),
                    "last": last.strip("_ "),
                    "high": high.strip("_ "),
                    "low": low.strip("_ "),
                }
    if not data:
        raise ValueError(f"no CTA consolidated records in {path}")
    return data


def turnover_proxy(record):
    if not record or record["volume"] <= 0:
        return None
    try:
        last, high, low = (Decimal(record[key]) for key in ("last", "high", "low"))
        if all(price.is_finite() for price in (last, high, low)) and 0 < low <= last <= high:
            return last * record["volume"]
    except InvalidOperation:
        pass
    return None


def nasdaq_directory(path):
    """Parse the stock directory through the documented system-hours boundary."""
    directory = {}
    trading_status = {}
    opened = False
    with gzip.open(path, "rb") as stream:
        while True:
            length = int.from_bytes(stream.read(2), "big")
            record = stream.read(length)
            if not length or len(record) != length:
                raise ValueError(f"missing system-hours boundary in {path}")
            if record[:1] == b"S" and record[-1:] == b"O":
                opened = True
            if record[:1] == b"S" and record[-1:] == b"S" and opened:
                break
            if record[:1] == b"H":
                trading_status[record[11:19].decode().strip()] = record[19:20].decode()
            if record[:1] != b"R":
                continue
            if len(record) != 39:
                raise ValueError(f"unexpected directory length in {path}")
            symbol = record[11:19].decode().strip()
            if symbol in directory:
                raise ValueError(f"duplicate directory symbol {symbol} in {path}")
            directory[symbol] = {
                "market": record[19:20].decode(),
                "financial_status": record[20:21].decode(),
                "issue_class": record[26:27].decode(),
                "issue_subtype": record[27:29].decode().strip(),
                "authenticity": record[29:30].decode(),
                "ipo_flag": record[31:32].decode(),
                "etp_flag": record[33:34].decode(),
            }
    for symbol, record in directory.items():
        record["pre_system_trading_action"] = trading_status.get(symbol, "ABSENT")
    return directory


def security_type(record):
    if record["authenticity"] != "P":
        return "TEST_OR_OTHER"
    if record["etp_flag"] == "Y":
        return "ETF_CODE" if record["issue_subtype"] in ETF_SUBTYPES else "ETP_UNRESOLVED"
    if record["issue_class"] in {"C", "O"}:
        return "COMMON_OR_ORDINARY"
    if record["issue_class"] == "A":
        return "ADS"
    return "OTHER_OR_UNRESOLVED"


def archived_nasdaq_directory(path, expected_day):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="|"))
    footer = rows.pop()["Symbol"]
    created = datetime.strptime(footer, "File Creation Time: %m%d%Y%H:%M")
    if created.strftime("%Y%m%d") != expected_day:
        raise ValueError("archived directory date differs from its footer")
    directory = {}
    for row in rows:
        name = row["Security Name"]
        if row["Test Issue"] != "N":
            kind = "TEST_OR_OTHER"
        elif row["ETF"] == "Y":
            kind = "ETF_DIRECTORY_FLAG"
        elif re.search(r"American Depositary|American Depository", name, re.I):
            kind = "ADS_NAME_PROXY"
        elif re.search(r"Common Stock|Ordinary Shares", name, re.I):
            kind = "COMMON_OR_ORDINARY_NAME_PROXY"
        else:
            kind = "OTHER_OR_UNRESOLVED"
        directory[row["Symbol"]] = {
            "market": row["Market Category"],
            "financial_status": row["Financial Status"],
            "issue_class": "UNKNOWN",
            "issue_subtype": "UNKNOWN",
            "authenticity": "P" if row["Test Issue"] == "N" else "T",
            "ipo_flag": "UNKNOWN",
            "etp_flag": row["ETF"],
            "pre_system_trading_action": "UNKNOWN",
            "available_at_et": created.isoformat(),
            "issuer_name": name,
            "directory_class": kind,
        }
    if len(directory) != len(rows):
        raise ValueError("duplicate Nasdaq archive symbol")
    return directory


def positive_bar(fields):
    if len(fields) != 7:
        return "INVALID", ""
    try:
        op, high, low, close, volume = map(Decimal, fields[1:6])
        if not all(value.is_finite() for value in (op, high, low, close, volume)):
            return "INVALID", ""
        if not (0 < low <= min(op, close) <= max(op, close) <= high) or volume < 0:
            return "INVALID", str(volume)
    except InvalidOperation:
        return "INVALID", ""
    return ("POSITIVE" if volume else "ZERO"), str(volume)


def stooq_points(path, targets):
    paths = defaultdict(list)
    points = defaultdict(list)
    aliases = defaultdict(set)
    with ZipFile(path) as archive:
        for member in archive.infolist():
            if member.is_dir():
                continue
            name = PurePosixPath(member.filename)
            ticker = name.name.removesuffix(".us.txt").upper()
            paths[ticker].append(name.as_posix())
            canonical = re.sub(r"[^A-Z0-9]", "", ticker)
            if canonical != ticker and canonical in targets:
                aliases[canonical].add(ticker)
            dates = targets.get(ticker, set()) | targets.get(canonical, set())
            if not dates or not member.file_size:
                continue
            first, last = min(dates), max(dates)
            with archive.open(member) as stream:
                next(stream)
                for line in stream:
                    prefix = line.split(b",", 3)
                    day = prefix[2]
                    if day > last:
                        break
                    if day < first or day not in dates:
                        continue
                    status, volume = positive_bar(prefix[3].decode("ascii").strip().split(","))
                    points[(ticker, day.decode())].append({
                        "member": name.as_posix(), "status": status, "volume": volume,
                    })
    return paths, points, aliases


def gap_reason(exact, candidates, halt, cta_volume):
    if halt:
        return "CTA_HALT_FLAG_AT_SNAPSHOT"
    if candidates:
        return "SYMBOL_FORMAT_ALIAS_UNVERIFIED"
    if exact and all(row["status"] == "ZERO" for row in exact):
        return "STOOQ_ZERO_CTA_TRADED" if cta_volume else "STOOQ_ZERO_CTA_UNVERIFIED"
    if exact:
        return "STOOQ_BAR_REQUIRES_REVIEW"
    if cta_volume:
        return "STOOQ_NO_BAR_CTA_TRADED"
    return "UNKNOWN_NO_SAME_DAY_TRADE_PROOF"


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        columns = dict.fromkeys(key for row in rows for key in row)
        writer = csv.DictWriter(stream, fieldnames=list(columns))
        writer.writeheader()
        writer.writerows(rows)


def checked_recoveries():
    receipts = json.loads((OUTPUT / "kibot-recovery-receipts.json").read_text(encoding="utf-8"))
    recovered = {}
    for receipt in receipts:
        if "error" in receipt:
            continue
        symbol = receipt["symbol"]
        path = OUTPUT / f"kibot-{symbol}.csv"
        with path.open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        if digest != receipt["sha256"]:
            raise ValueError(f"Kibot receipt hash differs for {symbol}")
        with path.open(encoding="utf-8-sig", newline="") as stream:
            records = list(csv.reader(stream))
        if [row[0] for row in records] != ["09/17/2025", "09/18/2025", "09/19/2025"]:
            continue
        if all(positive_bar([""] + row[1:] + [""])[0] == "POSITIVE" for row in records):
            recovered[symbol] = digest
    return recovered


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    audit = json.loads((STOOQ / "archive-audit.json").read_text(encoding="utf-8"))
    with (STOOQ / f"cta-{CTA_DAY}.csv").open(encoding="utf-8-sig", newline="") as stream:
        official = {row["Symbol"].strip(): row for row in csv.DictReader(stream)
                    if row["Test"] == "0" and row["InstrumentType"] == "0"
                    and SIMPLE.fullmatch(row["Symbol"].strip())}
    snapshots = {day: set().union(*map(set, groups.values())) for day, groups
                 in audit["positive_volume_snapshots"].items()}
    missing = sorted(official.keys() - snapshots[CTA_DAY])
    if (len(official), len(missing)) != (6156, 827):
        raise ValueError("fixed CTA denominator or gap set differs from prior audit")
    cta = {day: cta_consolidated(OUTPUT / f"cta-eod-{day}.csv") for day in CTA_DAYS}
    nasdaq = {day: nasdaq_directory(OUTPUT / f"nasdaq-{day}-prefix.gz") for day in NASDAQ_DAYS}
    for day, stamp in ARCHIVED_NASDAQ.items():
        nasdaq[day] = archived_nasdaq_directory(OUTPUT / f"nasdaq-wayback-{stamp}.txt", day)
    recoveries = checked_recoveries()
    targets = defaultdict(set)
    for symbol in missing:
        targets[symbol].add(CTA_DAY.encode())
        if symbol in VERIFIED_ALIASES:
            targets[VERIFIED_ALIASES[symbol][0]].add(CTA_DAY.encode())
    for day, records in nasdaq.items():
        for symbol in records:
            targets[symbol].add(day.encode())
    archive = STOOQ / "d_us_txt.zip"
    with archive.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != audit["archive_sha256"]:
            raise ValueError("Stooq archive differs from the previous verified copy")
    paths, points, aliases = stooq_points(archive, targets)

    gaps = []
    for symbol in missing:
        row = official[symbol]
        traded = cta[CTA_DAY].get(symbol, {})
        volume = traded.get("volume", 0)
        exact = points[(symbol, CTA_DAY)]
        candidates = sorted(alias for alias in aliases[symbol]
                            if any(bar["status"] == "POSITIVE" for bar in points[(alias, CTA_DAY)]))
        halt = row["HaltReason"].strip()
        reason = gap_reason(exact, candidates, halt, volume)
        alias, effective, name, kind, evidence = VERIFIED_ALIASES.get(
            symbol, ("", "", "UNKNOWN", "CTA_ELIGIBLE_EQUITY_SUBTYPE_UNKNOWN", ""),
        )
        turnover = turnover_proxy(traded)
        recovery = "UNKNOWN"
        if volume:
            recovery = "CTA_HLCV_ONLY" if turnover is not None else "CTA_VOLUME_ONLY"
        alias_positive = any(bar["status"] == "POSITIVE" for bar in points[(alias, CTA_DAY)])
        if alias_positive:
            reason, recovery = "VERIFIED_TICKER_CHANGE", "STOOQ_ADJUSTED_ALIAS_BAR"
        if symbol in recoveries:
            recovery = "KIBOT_INTERNAL_OHLCV_SAMPLE"
        gaps.append({
            "date": CTA_DAY, "symbol": symbol, "issuer_name": name,
            "stable_security_id": "UNKNOWN", "cta_listing_market": row["PrimaryListingMarketParticipantID"],
            "instrument_class": kind,
            "cta_ipo_flag": row["IPO"], "cta_halt_flag": halt or "NONE_AT_SNAPSHOT",
            "stooq_file_exists": bool(paths[symbol]), "stooq_same_day_rows": len(exact),
            "stooq_volume": "|".join(bar["volume"] for bar in exact) or "UNKNOWN",
            "stooq_ohlcv_status": "|".join(bar["status"] for bar in exact) or "ABSENT",
            "candidate_alias_unverified": "|".join(candidates),
            "verified_alias": alias,
            "alias_effective_date": effective,
            "alias_source": evidence,
            "alias_stooq_positive_bar": alias_positive,
            "kibot_sample_sha256": recoveries.get(symbol, ""),
            "cta_reported_volume": volume if traded else "UNKNOWN",
            "cta_reported_turnover_proxy": str(turnover) if turnover is not None else "UNKNOWN",
            "reason": reason, "recovery": recovery,
            "ranking_impact": "POSSIBLE" if volume or candidates else "UNKNOWN",
        })
    write_csv(OUTPUT / "cta-ab-827-gaps.csv", gaps)

    directory_rows = [
        {
            "date": CTA_DAY, "source": "CTA_EOD_SYMBOL_FILE", "symbol": symbol,
            "stable_security_id": "UNKNOWN", "lifecycle_effective_from": "UNKNOWN",
            "lifecycle_effective_to": "UNKNOWN", "tape": "A_OR_B",
            "class": "CTA_EQUITY_SUBTYPE_UNKNOWN",
            "market": row["PrimaryListingMarketParticipantID"],
            "financial_status": row["FinancialStatusIndicator"],
            "ipo_flag": row["IPO"], "halt_reason": row["HaltReason"].strip(),
            "available_at_et": "EOD_EXACT_TIME_UNKNOWN",
            "positive_stooq_exact_symbol": symbol in snapshots[CTA_DAY],
        }
        for symbol, row in sorted(official.items())
    ]
    snapshot_counts = []
    for day, records in nasdaq.items():
        counts = defaultdict(Counter)
        source = "NASDAQ_DIRECTORY_WAYBACK" if day in ARCHIVED_NASDAQ else "NASDAQ_ITCH_OPENING_DIRECTORY"
        for symbol, record in sorted(records.items()):
            kind = record.get("directory_class") or security_type(record)
            positive = any(bar["status"] == "POSITIVE" for bar in points[(symbol, day)])
            if record["market"] in {"G", "Q", "S"}:
                tape = "C"
            else:
                tape = "A_OR_B_OR_UNKNOWN"
            key = tape, record["market"], kind
            counts[key]["directory_symbols"] += 1
            counts[key]["positive_stooq_symbols"] += positive
            if day not in ARCHIVED_NASDAQ:
                trading = record["pre_system_trading_action"] == "T"
                counts[key]["pre_system_trading_symbols"] += trading
                counts[key]["positive_stooq_and_pre_system_trading"] += positive and trading
            directory_rows.append({
                "date": day, "source": source, "symbol": symbol,
                "stable_security_id": "UNKNOWN", "lifecycle_effective_from": "UNKNOWN",
                "lifecycle_effective_to": "UNKNOWN", "tape": tape, "class": kind, **record,
                "positive_stooq_exact_symbol": positive,
            })
        for (tape, market, kind), values in sorted(counts.items()):
            snapshot_counts.append({
                "date": day, "source": source,
                "tape": tape, "listing_market": market, "class": kind, **values,
                "eligible_security_days": "UNKNOWN",
            })
    for day, records in cta.items():
        by_market = defaultdict(Counter)
        for symbol, record in records.items():
            if record["volume"] > 0:
                counts = by_market[record["market"]]
                counts["cta_positive_volume_symbols"] += 1
                counts["positive_stooq_symbols"] += symbol in snapshots[day]
        for market, values in sorted(by_market.items()):
            snapshot_counts.append({
                "date": day, "source": "CTA_EOD_POSITIVE_TRADES", "tape": "A_OR_B",
                "listing_market": market, "class": "CTA_EQUITY_SUBTYPE_UNKNOWN",
                **values, "eligible_security_days": "UNKNOWN",
            })
    write_csv(OUTPUT / "historical-directory-snapshots.csv", directory_rows)
    write_csv(OUTPUT / "historical-coverage.csv", snapshot_counts)

    ranked = []
    for symbol in official:
        turnover = turnover_proxy(cta[CTA_DAY].get(symbol))
        if turnover is not None:
            ranked.append((turnover, symbol))
    ranked.sort(key=lambda row: (-row[0], row[1]))
    top100 = {symbol for _, symbol in ranked[:100]}
    liquidity_bands = Counter()
    for row in gaps:
        value = row["cta_reported_turnover_proxy"]
        if value == "UNKNOWN":
            liquidity_bands["UNKNOWN"] += 1
            continue
        amount = Decimal(value)
        for ceiling, label in ((1_000_000, "BELOW_1M"), (10_000_000, "1M_TO_10M"),
                               (100_000_000, "10M_TO_100M"), (Decimal("Infinity"), "AT_LEAST_100M")):
            if amount < ceiling:
                liquidity_bands[label] += 1
                break
    top100_gaps = [row for row in gaps if row["symbol"] in top100]
    summary = {
        "fixed_cta_denominator": len(official), "fixed_cta_matched": len(official) - len(gaps),
        "gap_reasons": dict(Counter(row["reason"] for row in gaps)),
        "stooq_exact_file_present_in_gaps": sum(row["stooq_file_exists"] for row in gaps),
        "cta_positive_volume_in_gaps": sum(row["cta_reported_volume"] not in (0, "UNKNOWN") for row in gaps),
        "official_full_universe_2017_2025": "UNKNOWN",
        "nasdaq_2017_directory_dates": list(ARCHIVED_NASDAQ),
        "gap_recovery_status": dict(Counter(row["recovery"] for row in gaps)),
        "gap_turnover_proxy_bands_usd": dict(liquidity_bands),
        "turnover_proxy_ranking": {
            "rankable_symbols_in_fixed_denominator": len(ranked),
            "top_100_missing_exact_stooq": len(top100_gaps),
            "top_100_gap_recovery_status": dict(Counter(row["recovery"] for row in top100_gaps)),
        },
        "full_universe_research_ready": "RESTRICTED_UNIVERSE_ONLY",
        "yearly_research_coverage": {
            str(year): dict.fromkeys(
                ("eligible_security_days", "stooq_valid_bar_days", "missing_bar_days",
                 "identity_verified_days", "listing_days", "delisting_days", "halt_days"), "UNKNOWN",
            )
            for year in range(2017, 2026)
        },
    }
    (OUTPUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
