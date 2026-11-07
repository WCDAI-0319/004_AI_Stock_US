"""Build the official-source evidence panel without inferring eligibility."""

from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import gzip
from hashlib import file_digest
import json
from pathlib import Path
import re
import sqlite3

from tools.reconcile_us_universe import (
    archived_nasdaq_directory,
    cta_consolidated,
    nasdaq_directory,
    positive_bar,
    security_type,
)


LOCAL = Path(__file__).resolve().parents[1] / "DATA/local"
WORK = LOCAL / "us-complete-market-data-20261107"
PRIOR = LOCAL / "us-pit-universe-gap-reconciliation-20261107"
START = "20160101"
END = "20251231"


def session_day(value):
    if not re.fullmatch(r"\d{8}", value) or not START <= value <= END:
        raise ValueError(f"outside the evidence window: {value}")
    datetime.strptime(value, "%Y%m%d")
    return value


def archive_inventory(html, prefix):
    files = {}
    pattern = rf'href="{re.escape(prefix)}\.(\d{{8}})\.csv"[^>]*>[^<]*</a>[^\r\n]*?\s(\d+)\s*$'
    for day, size in re.findall(pattern, html, flags=re.IGNORECASE | re.MULTILINE):
        if START <= day <= END:
            files[session_day(day)] = int(size)
    return files


def create_schema(db):
    db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE source_artifact (
            source_id TEXT PRIMARY KEY, sha256 TEXT NOT NULL,
            relative_path TEXT NOT NULL, kind TEXT NOT NULL
        );
        CREATE TABLE directory_observation (
            session TEXT NOT NULL CHECK (session BETWEEN '20160101' AND '20251231'),
            source_id TEXT NOT NULL REFERENCES source_artifact,
            symbol TEXT NOT NULL, market TEXT, tape TEXT,
            instrument_class TEXT, test_flag TEXT, ipo_flag TEXT,
            trading_status TEXT, observation_window TEXT NOT NULL,
            source_observation_time_et TEXT, stable_security_id TEXT,
            PRIMARY KEY (session, source_id, symbol)
        ) WITHOUT ROWID;
        CREATE TABLE cta_trade_summary (
            session TEXT NOT NULL CHECK (session BETWEEN '20160101' AND '20251231'),
            source_id TEXT NOT NULL REFERENCES source_artifact,
            symbol TEXT NOT NULL, listing_market TEXT,
            summary_high TEXT, summary_low TEXT, summary_last TEXT,
            consolidated_volume INTEGER,
            PRIMARY KEY (session, source_id, symbol)
        ) WITHOUT ROWID;
        CREATE TABLE utp_trading_action (
            session TEXT NOT NULL CHECK (session BETWEEN '20160101' AND '20251231'),
            source_id TEXT NOT NULL REFERENCES source_artifact,
            message_sequence TEXT NOT NULL, symbol TEXT NOT NULL,
            sip_timestamp TEXT NOT NULL, action_timestamp TEXT, action TEXT NOT NULL, reason TEXT,
            PRIMARY KEY (session, source_id, message_sequence, sip_timestamp, symbol)
        ) WITHOUT ROWID;
        CREATE TABLE session_inventory (
            session TEXT PRIMARY KEY, in_spy_proxy_calendar INTEGER NOT NULL,
            cta_eod_index_bytes INTEGER, cta_symbol_index_bytes INTEGER
        ) WITHOUT ROWID;
    """)


def verified_path(path, expected):
    with path.open("rb") as stream:
        actual = file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"source hash differs: {path.name}")
    return path


def spy_proxy_days():
    path = LOCAL / "us-free-ohlcv-proxy-and-universe-20261107/kibot-SPY.csv"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return {session_day(datetime.strptime(row[0], "%m/%d/%Y").strftime("%Y%m%d"))
                for row in csv.reader(stream)}


def add_cta_symbol(db, source, day, path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        db.executemany("""
            INSERT INTO directory_observation
            (session, source_id, symbol, market, tape, instrument_class, test_flag,
             ipo_flag, trading_status, observation_window)
            VALUES (?, ?, ?, ?, 'A_OR_B', ?, ?, ?, ?, 'AFTER_CLOSE')
        """, ((day, source, row["Symbol"].strip(),
               row["PrimaryListingMarketParticipantID"], "CTA_INSTRUMENT_" + row["InstrumentType"],
               row["Test"], row["IPO"], row["HaltReason"].strip() or None)
              for row in rows if row["Symbol"].strip()))


def add_cta_summary(db, source, day, path):
    db.executemany("""
        INSERT INTO cta_trade_summary VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ((day, source, symbol, row["market"], row["high"] or None,
           row["low"] or None, row["last"] or None, row["volume"])
          for symbol, row in cta_consolidated(path).items()))


def add_nasdaq(db, source, day, path, archived):
    records = archived_nasdaq_directory(path, day) if archived else nasdaq_directory(path)
    db.executemany("""
        INSERT INTO directory_observation
        (session, source_id, symbol, market, tape, instrument_class, test_flag, ipo_flag,
         trading_status, observation_window, source_observation_time_et)
        VALUES (?, ?, ?, ?, 'C', ?, ?, ?, ?, ?, ?)
    """, ((day, source, symbol, row["market"],
           row["directory_class"] if archived else security_type(row),
           row["authenticity"], row["ipo_flag"], row["pre_system_trading_action"],
           "DIRECTORY_FILE_TIME" if archived else "BEFORE_SYSTEM_HOURS", row.get("available_at_et"))
          for symbol, row in records.items() if row["market"] in {"G", "Q", "S"}))


def add_nyse_master(db, source, day, path):
    """Load documented identity fields only from a dated NYSE Group sample."""
    # Only ASCII identifier and code fields are used. Preserve other bytes on read.
    with path.open(encoding="latin-1", newline="") as stream:
        rows = list(csv.reader(stream, delimiter="|"))
    if not rows or any(len(row) < 121 or not row[0].strip().isdigit() for row in rows):
        raise ValueError(f"unexpected NYSE Group Equity layout in {path.name}")
    db.executemany("""
        INSERT INTO directory_observation
        (session, source_id, symbol, market, tape, instrument_class, test_flag,
         trading_status, observation_window, stable_security_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'START_OF_DAY_SAMPLE', ?)
    """, ((day, source, row[2].strip(), row[11],
           "C" if row[11] == "Q" else "A_OR_B" if row[11] in {"N", "A", "P", "Z", "V"} else None,
           "NYSE_TYPE_" + row[8], row[9], row[120].strip() or None,
           "NYSE_GROUP:" + row[0].strip())
          for row in rows if row[2].strip()))


def add_otherlisted(db, source, path):
    data = path.read_bytes()
    if data.startswith(b"\x1f\x8b"):
        data = gzip.decompress(data)
    rows = list(csv.DictReader(data.removeprefix(b"\xef\xbb\xbf").decode("latin-1").splitlines(),
                               delimiter="|"))
    created = datetime.strptime(rows.pop()["ACT Symbol"], "File Creation Time: %m%d%Y%H:%M")
    day = session_day(created.strftime("%Y%m%d"))
    db.executemany("""
        INSERT INTO directory_observation
        (session, source_id, symbol, market, tape, instrument_class, test_flag,
         observation_window, source_observation_time_et)
        VALUES (?, ?, ?, ?, 'A_OR_B', ?, ?, 'DIRECTORY_FILE_TIME', ?)
    """, ((day, source, row["CQS Symbol"].strip(), row["Exchange"],
           "ETF_DIRECTORY_FLAG" if row["ETF"] == "Y" else "OTHER_OR_UNRESOLVED",
           row["Test Issue"], created.isoformat())
          for row in rows if row["CQS Symbol"].strip()))


def add_utp_admin(db, source, day, path):
    issues = []
    actions = []
    count = 0
    end_seen = False
    with gzip.open(path, "rt", encoding="ascii", newline="") as stream:
        columns = next(stream).rstrip("\r\n").split("|")
        for line in stream:
            prefix = line.split("|", 4)
            if prefix[0] == "END":
                if prefix[1] != day or int(prefix[2]) != count or stream.readline():
                    raise ValueError("UTP sample footer does not match its session or message count")
                end_seen = True
                break
            count += 1
            kind = prefix[2:4]
            if kind == ["A", "B"]:
                issues.append((day, source, prefix[1].strip(), prefix[0]))
            if kind == ["A", "H"]:
                row = dict(zip(columns, line.rstrip("\r\n").split("|")))
                actions.append((day, source, row["Message Sequence Number"], row["Symbol"].strip(),
                                row["Timestamp"], row["Trading Action Timestamp"].strip() or None,
                                row["Trading Action Code"], row["Trading Action Reason"].strip() or None))
    if not end_seen:
        raise ValueError("missing UTP sample footer")
    db.executemany("""
        INSERT INTO directory_observation
        (session, source_id, symbol, tape, instrument_class,
         observation_window, source_observation_time_et)
        VALUES (?, ?, ?, 'C', 'UTP_TYPE_NOT_IN_SAMPLE',
                'UTP_ISSUE_DIRECTORY_MESSAGE', ?)
    """, issues)
    db.executemany("INSERT INTO utp_trading_action VALUES (?, ?, ?, ?, ?, ?, ?, ?)", actions)


def record_source(db, name, receipt, kind, default_dir):
    path = LOCAL / receipt["reuse_path"] if "reuse_path" in receipt else default_dir / name
    path = verified_path(path, receipt["sha256"])
    db.execute("INSERT INTO source_artifact VALUES (?, ?, ?, ?)",
               (name, receipt["sha256"], path.relative_to(LOCAL).as_posix(), kind))
    return path


def load_sources(db):
    receipts = json.loads((WORK / "download-receipts.json").read_bytes())
    for filename in ("nyse-reference-receipts.json", "master-joins-receipts.json"):
        path = WORK / filename
        if path.exists():
            receipts.update(json.loads(path.read_bytes()))
    for name, receipt in json.loads((PRIOR / "source-receipts.json").read_bytes()).items():
        if re.fullmatch(r"nasdaq-\d{8}-prefix\.gz", name) and "sha256" in receipt:
            receipts[name] = {**receipt, "reuse_path": f"{PRIOR.name}/{name}"}
    for name, receipt in sorted(receipts.items()):
        match = re.fullmatch(r"(cta-symbol|cta-eod|nasdaq|nyse-security-master)-(\d{8})(?:\.csv|-prefix\.gz|\.txt)", name)
        if not match or "sha256" not in receipt:
            continue
        kind, day = match.groups()
        day = session_day(day)
        path = record_source(db, name, receipt, kind, WORK / "raw")
        if kind == "cta-symbol":
            add_cta_symbol(db, name, day, path)
        elif kind == "cta-eod":
            add_cta_summary(db, name, day, path)
        elif kind == "nyse-security-master":
            add_nyse_master(db, name, day, path)
        else:
            add_nasdaq(db, name, day, path, archived=False)
    for stamp, receipt in sorted(json.loads((PRIOR / "nasdaq-wayback-receipts.json").read_bytes()).items()):
        day = datetime.strptime(receipt["creation_line"].split(": ", 1)[1].split("|", 1)[0],
                                "%m%d%Y%H:%M").strftime("%Y%m%d")
        name = f"nasdaq-wayback-{stamp}.txt"
        path = record_source(db, name, receipt, "nasdaq-archived-directory", PRIOR)
        add_nasdaq(db, name, session_day(day), path, archived=True)
    for name, receipt in json.loads((WORK / "additional-receipts.json").read_bytes()).items():
        if re.fullmatch(r"otherlisted-\d{14}\.txt", name) and "sha256" in receipt:
            path = record_source(db, name, receipt, "nasdaq-archived-otherlisted", WORK / "raw")
            add_otherlisted(db, name, path)
    for name, receipt in json.loads((WORK / "taq-utp-full-receipt.json").read_bytes()).items():
        if "sha256" in receipt:
            day = session_day(name.removesuffix(".gz").rsplit("_", 1)[1])
            path = record_source(db, name, receipt, "utp-admin", WORK / "raw")
            add_utp_admin(db, name, day, path)


def candidate_gap_check(db):
    """Audit explicitly requested DoltHub price rows without admitting the feed."""
    receipt_path = WORK / "dolt-sql-asof-receipts.json"
    if not receipt_path.exists():
        return {"status": "NOT_RUN"}
    ref = json.loads((WORK / "dolt-pin.source").read_bytes())["rows"][0]["commit_hash"]
    with (PRIOR / "cta-ab-827-gaps.csv").open(encoding="utf-8", newline="") as stream:
        gaps = {row["symbol"]: row["reason"] for row in csv.DictReader(stream)}
    receipts = json.loads(receipt_path.read_bytes())
    counts = Counter()
    seen = set()
    for key, receipt in sorted(receipts.items()):
        if not key.startswith("20250918-gaps-") or "sha256" not in receipt:
            continue
        path = verified_path(WORK / f"dolt-pinned-{key}.json", receipt["sha256"])
        response = json.loads(path.read_bytes())
        if (response["query_execution_status"] != "Success"
                or f"AS OF '{ref}'" not in response["sql_query"]):
            raise ValueError(f"unexpected DoltHub response version: {path.name}")
        for row in response["rows"]:
            symbol = row["act_symbol"]
            if row["date"] != "2025-09-18" or symbol not in gaps or symbol in seen:
                raise ValueError(f"unexpected DoltHub candidate: {symbol}")
            seen.add(symbol)
            price = [row[key] for key in ("open", "high", "low", "close", "volume")]
            state, _ = positive_bar([""] + price + [""])
            counts[state] += 1
            if state != "POSITIVE":
                continue
            if gaps[symbol] == "STOOQ_NO_BAR_CTA_TRADED":
                counts["confirmed_stooq_gap_with_positive_candidate"] += 1
            cta = db.execute("""
                SELECT summary_high, summary_low, summary_last, consolidated_volume
                FROM cta_trade_summary WHERE session='20250918' AND symbol=?
                  AND consolidated_volume>0
            """, (symbol,)).fetchone()
            if cta is None:
                continue
            counts["with_cta_positive_trade"] += 1
            try:
                matches = tuple(Decimal(a) == Decimal(b) for a, b in zip(price[1:], cta))
            except (TypeError, InvalidOperation):
                continue
            counts["exact_last_and_volume"] += matches[2] and matches[3]
            counts["exact_hlcv"] += all(matches)
    return {"status": "EVALUATION_ONLY", "commit_ref": ref,
            "fixed_gap_size": len(gaps), "received": len(seen), **counts}


def report_counts(db):
    years = defaultdict(dict)
    for row in db.execute("""
        SELECT substr(session, 1, 4), sum(in_spy_proxy_calendar),
               count(cta_eod_index_bytes), count(cta_symbol_index_bytes)
        FROM session_inventory GROUP BY 1 ORDER BY 1
    """):
        years[row[0]].update(dict(zip(
            ("spy_proxy_sessions", "cta_eod_index_files", "cta_symbol_index_files"), row[1:],
        )))
    for table, key in (("cta_trade_summary", "cta_eod"), ("directory_observation", "directory")):
        for year, sessions, rows in db.execute(f"""
            SELECT substr(session, 1, 4), count(DISTINCT session), count(*)
            FROM {table} GROUP BY 1 ORDER BY 1
        """):
            years[year].update({f"{key}_loaded_sessions": sessions, f"{key}_rows": rows})
    return {
        "full_universe_research_ready": False,
        "full_daily_eligibility_and_identity_coverage": "UNKNOWN",
        "years": years,
        "cta_eod_index_extra_vs_spy_proxy": [row[0] for row in db.execute("""
            SELECT session FROM session_inventory
            WHERE cta_eod_index_bytes IS NOT NULL AND NOT in_spy_proxy_calendar ORDER BY session
        """)],
        "cta_eod_index_missing_vs_spy_proxy": [row[0] for row in db.execute("""
            SELECT session FROM session_inventory
            WHERE cta_eod_index_bytes IS NULL AND in_spy_proxy_calendar ORDER BY session
        """)],
        "cta_eod_index_total_bytes": db.execute("SELECT sum(cta_eod_index_bytes) FROM session_inventory").fetchone()[0],
        "directory_by_tape": {tape: {"sessions": sessions, "rows": rows}
                              for tape, sessions, rows in db.execute("""
                                  SELECT tape, count(DISTINCT session), count(*)
                                  FROM directory_observation GROUP BY tape
                              """)},
        "nyse_master_by_day_market_type": [dict(zip(
            ("session", "market", "type", "reference_rows", "cta_same_day_positive_exact_symbol"), row,
        )) for row in db.execute("""
            SELECT d.session, d.market, d.instrument_class, count(*),
                   CASE WHEN d.tape='A_OR_B' AND EXISTS (
                       SELECT 1 FROM cta_trade_summary day WHERE day.session=d.session
                   ) THEN count(t.symbol) END
            FROM directory_observation d
            LEFT JOIN cta_trade_summary t
              ON d.session=t.session AND d.symbol=t.symbol AND d.tape='A_OR_B'
              AND t.consolidated_volume>0
            WHERE d.observation_window='START_OF_DAY_SAMPLE' AND d.test_flag='N'
            GROUP BY d.session, d.market, d.instrument_class ORDER BY 1, 2, 3
        """)],
        "nyse_master_sessions_with_cta_trade_evidence": [row[0] for row in db.execute("""
            SELECT DISTINCT session FROM directory_observation
            WHERE observation_window='START_OF_DAY_SAMPLE'
              AND session IN (SELECT session FROM cta_trade_summary)
            ORDER BY session
        """)],
        "utp_trading_actions": [dict(zip(("session", "messages", "symbols"), row))
                                for row in db.execute("""
                                    SELECT session, count(*), count(DISTINCT symbol)
                                    FROM utp_trading_action GROUP BY session ORDER BY session
                                """)],
        "dolt_gap_sample": candidate_gap_check(db),
    }


def main():
    discovery = json.loads((WORK / "discovery-receipts.json").read_bytes())
    indices = {}
    for name, prefix in (("cta-eod-index", "CTA.Summary.EODSUM"),
                         ("cta-symbol-index", "CTA.Symbol.File")):
        path = verified_path(WORK / f"{name}.source", discovery[name]["sha256"])
        indices[name] = archive_inventory(path.read_text(encoding="utf-8"), prefix)
        if not indices[name]:
            raise ValueError(f"empty archive index: {name}")
    eod, symbol = indices.values()
    sessions = spy_proxy_days()
    with (WORK / "market-evidence.tmp.sqlite").open("xb"):
        pass
    pending = WORK / "market-evidence.tmp.sqlite"
    db = sqlite3.connect(pending)
    try:
        with db:
            create_schema(db)
            db.executemany("INSERT INTO session_inventory VALUES (?, ?, ?, ?)", (
                (day, day in sessions, eod.get(day), symbol.get(day))
                for day in sorted(sessions | eod.keys() | symbol.keys())
            ))
            load_sources(db)
            result = report_counts(db)
            if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("evidence database failed integrity check")
    except BaseException:
        db.close()
        pending.unlink()
        raise
    db.close()
    pending.replace(WORK / "market-evidence.sqlite")
    (WORK / "evidence-coverage.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
