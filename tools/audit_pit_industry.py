"""Audit issuer-level SIC joins for four actual US market snapshots."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from itertools import chain
from datetime import date, datetime, timedelta
from pathlib import Path
from zipfile import ZipFile

from CODE.build_sec_sic_asof import asof, extract
from tools.reconcile_us_universe import cta_consolidated

LOCAL = Path(__file__).resolve().parents[1] / "DATA/local"
FSDS = ("2016q4", "2017q1", "2019q4", "2020q1", "2022q4", "2023q1", "2025q1")
PILOTS = {
    "20170912": (("2017q2", "2017q3"), "NASDAQ_DIRECTORY_WAYBACK"),
    "20200130": (("2019q4", "2020q1"), "NASDAQ_ITCH_OPENING_DIRECTORY"),
    "20230313": (("2022q4", "2023q1"), "CTA_POSITIVE_VOLUME"),
    "20251128": (("2025q3", "2025q4"), "NASDAQ_ITCH_OPENING_DIRECTORY"),
}
COMMON = {"COMMON_OR_ORDINARY", "COMMON_OR_ORDINARY_NAME_PROXY", "ADS", "ADS_NAME_PROXY"}
ETF = {"ETF_CODE", "ETF_DIRECTORY_FLAG"}
VENUES = {"N", "Q", "G", "S"}


def insider_rows(path):
    with ZipFile(path) as archive:
        member, = (name for name in archive.namelist() if name.lower() == "submission.tsv")
        with archive.open(member) as stream:
            rows = csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig"), delimiter="\t")
            required = {"ISSUERTRADINGSYMBOL", "ISSUERCIK", "ISSUERNAME", "FILING_DATE", "ACCESSION_NUMBER"}
            if not required <= set(rows.fieldnames or []):
                raise ValueError(f"missing Form 345 columns in {path}")
            for row in rows:
                symbol = row["ISSUERTRADINGSYMBOL"].strip().upper()
                cik = row["ISSUERCIK"].strip()
                if (re.fullmatch(r"[A-Z][A-Z0-9.-]{0,13}", symbol) and symbol != "NONE"
                        and cik.isascii() and cik.isdigit() and 0 < int(cik) < 10**10):
                    yield {
                        "symbol": symbol, "cik": cik.zfill(10), "issuer": row["ISSUERNAME"].strip(),
                        "filed": datetime.strptime(row["FILING_DATE"], "%d-%b-%Y").date(),
                        "accession": row["ACCESSION_NUMBER"],
                    }


def issuer_candidates(rows, decision):
    """A form with only a filing date is available from the next date."""
    recent = defaultdict(dict)
    for row in rows:
        if not decision - timedelta(days=120) <= row["filed"] < decision:
            continue
        records = recent[row["symbol"]]
        older = records.get(row["cik"])
        if older is None or (row["filed"], row["accession"]) > (older["filed"], older["accession"]):
            records[row["cik"]] = row
    return recent


def grade(row, candidates, observed):
    """Even a unique CIK never certifies the listed class or lifecycle."""
    symbol = row["symbol"]
    kind = row["class"]
    options = candidates.get(symbol, {})
    if kind in ETF:
        return {}, {}, "ETF_NEEDS_DATED_FUND_EVIDENCE"
    if kind not in COMMON and kind != "CTA_UNCLASSIFIED":
        return {}, {}, "OUT_OF_PILOT_SECURITY_TYPES"
    if kind in COMMON and row["market"] not in VENUES:
        return {}, {}, "OUT_OF_PILOT_VENUES"
    if not options:
        return {}, {}, "NO_PRE_CUTOFF_TICKER_CIK"
    if len(options) != 1:
        return {}, {}, "AMBIGUOUS_TICKER_CIK"
    issuer, = options.values()
    sic = observed.get(issuer["cik"], {})
    if not sic.get("sic"):
        return issuer, sic, "NO_RECENT_SIC"
    return issuer, sic, "ISSUER_SIC_CANDIDATE" if kind in COMMON else "ISSUER_SIC_CANDIDATE_TYPE_UNKNOWN"


def market_rows(path, cta_path):
    rows = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            day = row["date"]
            if day in PILOTS and row["source"] == PILOTS[day][1]:
                if row["symbol"] in rows[day]:
                    raise ValueError(f"duplicate snapshot symbol {row['symbol']} on {day}")
                rows[day][row["symbol"]] = row
    for symbol, quote in cta_consolidated(cta_path).items():
        if quote["volume"] > 0:
            rows["20230313"][symbol] = {
                "symbol": symbol, "class": "CTA_UNCLASSIFIED", "market": quote["market"],
            }
    return rows


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run(source_dir, directory, cta, out):
    fiscal_archives = [source_dir / f"{quarter}.zip" for quarter in FSDS]
    form_archives = {q: source_dir / f"{q}_form345.zip" for quarters, _ in PILOTS.values() for q in quarters}
    observations = extract(fiscal_archives, "2025-12-31 23:59:59.999999")
    securities = market_rows(directory, cta)
    audit, coverage = [], []
    for day, (quarters, source) in PILOTS.items():
        decision = datetime.strptime(day, "%Y%m%d").date()
        previous = decision - timedelta(days=1)
        cutoff = f"{previous} 23:59:59.999999"
        fresh = decision - timedelta(days=370)
        selected = {row["cik"]: row for row in asof(observations, cutoff)
                    if row["accepted_at_et"][:10] >= fresh.isoformat()}
        identity = issuer_candidates(chain.from_iterable(insider_rows(form_archives[q]) for q in quarters), decision)
        counts = Counter()
        for symbol, row in sorted(securities[day].items()):
            kind = row["class"]
            issuer, sic, status = grade(row, identity, selected)
            counts[status] += 1
            counts["STOCK_OR_ADS_DENOMINATOR"] += kind in COMMON and row["market"] in VENUES
            counts["STOCK_OR_ADS_UNIQUE_CIK"] += bool(issuer) and kind in COMMON and row["market"] in VENUES
            counts["ETF_DIRECTORY_DENOMINATOR"] += kind in ETF
            audit.append({
                "research_asof": decision, "snapshot_source": source, "ticker_asof": symbol,
                "venue_source_code": row["market"], "security_type_evidence": kind,
                "issuer_cik_candidate": issuer.get("cik", ""), "issuer_filed_date": issuer.get("filed", ""),
                "issuer_form_accession": issuer.get("accession", ""),
                "sic_observed": sic.get("sic", ""), "sic_accepted_et": sic.get("accepted_at_et", ""),
                "sic_source_accession": sic.get("accession", ""),
                "join_status": status, "eligible_for_formal_ranking": "UNKNOWN",
            })
        coverage.append({
            "research_asof": decision, "snapshot_source": source, "snapshot_rows": len(securities[day]),
            "classified_common_or_ads_venue_denominator": counts["STOCK_OR_ADS_DENOMINATOR"] if source != "CTA_POSITIVE_VOLUME" else "",
            "common_or_ads_unique_issuer_link": counts["STOCK_OR_ADS_UNIQUE_CIK"] if source != "CTA_POSITIVE_VOLUME" else "",
            "common_or_ads_issuer_sic_candidates": counts["ISSUER_SIC_CANDIDATE"] if source != "CTA_POSITIVE_VOLUME" else "",
            "cta_unclassified_issuer_sic_candidates": counts["ISSUER_SIC_CANDIDATE_TYPE_UNKNOWN"] if source == "CTA_POSITIVE_VOLUME" else "",
            "ambiguous_ticker_cik": counts["AMBIGUOUS_TICKER_CIK"],
            "etf_directory_flags_or_codes": counts["ETF_DIRECTORY_DENOMINATOR"] if source != "CTA_POSITIVE_VOLUME" else "",
            "formal_universe_denominator": "UNKNOWN",
        })
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "COVERAGE.csv", coverage)
    write_csv(out / "CANDIDATE_ELIGIBILITY_AUDIT.csv", audit)
    summaries = {}
    for path in fiscal_archives:
        rows = [row for row in observations if row["source_zip"] == path.name]
        by_cik = defaultdict(set)
        for row in rows:
            if row["sic"]:
                by_cik[row["cik"]].add(row["sic"])
        summaries[path.name] = {
            "selected_filing_rows": len(rows), "unique_ciks": len({row["cik"] for row in rows}),
            "missing_sic_rows": sum(not row["sic"] for row in rows),
            "ciks_with_multiple_nonblank_sics": sum(len(codes) > 1 for codes in by_cik.values()),
        }
    receipts = {}
    for path in (*fiscal_archives, *form_archives.values(), directory, cta):
        receipts[path.name] = {"bytes": path.stat().st_size, "sha256": sha(path)}
    manifest = {
        "source_files": receipts, "sec_sic_zip_statistics": summaries,
        "sec_filing_rows": len(observations), "sec_distinct_ciks": len({row["cik"] for row in observations}),
        "sic_missing_rows": sum(not row["sic"] for row in observations),
        "outputs": {name: sha(out / name) for name in ("COVERAGE.csv", "CANDIDATE_ELIGIBILITY_AUDIT.csv")},
    }
    (out / "PILOT_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return coverage, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sec_dir", type=Path)
    parser.add_argument("directory_snapshots", type=Path)
    parser.add_argument("cta_20230313", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    for path in (args.sec_dir, args.directory_snapshots, args.cta_20230313, args.out):
        if not path.resolve().is_relative_to(LOCAL.resolve()):
            parser.error("source files and row-level outputs must stay in DATA/local")
    run(args.sec_dir, args.directory_snapshots, args.cta_20230313, args.out)
    print((args.out / "COVERAGE.csv").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
