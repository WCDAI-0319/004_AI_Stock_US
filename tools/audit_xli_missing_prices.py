"""Audit the eight fixed 2020 XLI price gaps against dated CTA summaries."""

import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import file_digest
import json

from tools.audit_m_quality_migration import rank
from tools.reconcile_us_universe import LOCAL, turnover_proxy

TASK = "us-2020-xli-missing-ohlcv-exits-20261108"
PRIOR = LOCAL / "us-m-historical-universe-quality-migration-20261108" / "migration.json"
PRIOR_SHA = "65604408e3324e2e653e2ed25416492e9318b50d452978b90449358406a33943"
CTA = "https://ftp.nyse.com/cts_summary_files/"
CANDIDATES = {
    "ARNC": "0000004281", "RTN": "0001047122", "UTX": "0000101829",
    "FBHS": "0001519751", "IR": "0001466258", "INFO": "0001598014",
    "NLSN": "0001492633", "KSU": "0000054480",
}
DECISION = date(2020, 1, 30)


def sessions():
    closed = {date(2020, 1, 1), date(2020, 1, 20)}
    days = [date(2019, 12, 31) + timedelta(days=i) for i in range(30)]
    return [d for d in days if d.weekday() < 5 and d not in closed and d < DECISION]


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def cta_rows(path, day):
    """Keep timestamped, separate consolidated and NYSE venue iterations."""
    tapes = {symbol: {"consolidated": {}, "nyse": {}} for symbol in CANDIDATES}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        header = next(stream).split()
        if (header[1], int(header[2]), int(header[5])) != (
            day.strftime("%b"), day.day, day.year
        ) or header[4] != "EST":
            raise ValueError(f"wrong CTA generation date: {path}")
        for row in csv.DictReader(stream):
            symbol = (row["Symbol"] or "").strip()
            if symbol not in tapes or row["instrumentType"] != "Equity":
                continue
            message = row["Msg Cat/Type"]
            if message == "ConsEOD" and row["primaryListingMarketPartiId"] == "NYSE":
                kind = "consolidated"
            elif message == "PartEOD" and row["partiId"] == "NYSE":
                kind = "nyse"
            else:
                continue
            if row["prevClosePriceDate"].strip("_ 0"):
                continue
            time = row["TransTime"].lstrip("_")
            bar = {
                "last": row["lastClosePrice"], "high": row["highPrice"],
                "low": row["lowPrice"], "open": row["openPrice"],
                "volume": int(row["totalVolume"]),
            }
            by_time = tapes[symbol][kind]
            if time in by_time and by_time[time] != bar:
                raise ValueError(f"conflicting CTA iteration: {day}/{symbol}/{kind}/{time}")
            by_time[time] = bar
    return tapes


def grade(tapes):
    """Never fill the tape-wide Open from an exchange or assume prior-close bars."""
    consolidated, nyse = tapes["consolidated"], tapes["nyse"]
    if not consolidated:
        return None
    early, final = min(consolidated), max(consolidated)
    final_bar, early_bar = consolidated[final], consolidated[early]
    venue = nyse.get(final)
    venue_complete = bool(venue and turnover_proxy(venue) is not None
                          and venue["open"]
                          and Decimal(venue["low"]) <= Decimal(venue["open"]) <= Decimal(venue["high"]))
    return {
        "early": early, "final": final,
        "early_turnover": turnover_proxy(early_bar), "final_turnover": turnover_proxy(final_bar),
        "early_last": Decimal(early_bar["last"]), "final_last": Decimal(final_bar["last"]),
        "cons_open_available": bool(final_bar["open"]),
        "nyse_ohlcv_complete": venue_complete,
        "revision_changed": final_bar != early_bar,
    }


def main():
    work = LOCAL / TASK
    if digest(PRIOR) != PRIOR_SHA:
        raise ValueError("predecessor audit hash mismatch")
    previous = json.loads(PRIOR.read_text(encoding="utf-8"))["dates"][str(DECISION)]["XLI"]["dynamic"]
    rows = previous["rows"]
    missing = {r["identity"]["ticker"]: r for r in rows if "QUOTE20_MISSING" in r["gaps"]}
    if {t: r["identity"]["cik"] for t, r in missing.items()} != CANDIDATES:
        raise ValueError("different historical candidates")
    if any(r["identity"]["venue"] != "N" for r in missing.values()):
        raise ValueError("candidate does not match NYSE directory")
    days = sessions()
    results, files = {}, {}
    for day in days:
        name = f"CTA.Summary.EODSUM.{day:%Y%m%d}.csv"
        path = work / name
        if not path.is_file():
            files[str(day)] = {"url": CTA + name, "status": "NOT_DOWNLOADED"}
            continue
        files[str(day)] = {"url": CTA + name, "sha256": digest(path), "bytes": path.stat().st_size}
        results[day] = {t: grade(tape) for t, tape in cta_rows(path, day).items()}

    for row in rows:
        for section, keys in (
            ("financial", ("growth", "margin")), ("quote", ("adjusted_close", "turnover_proxy"))
        ):
            for key in keys:
                if row[section] and row[section].get(key) is not None:
                    row[section][key] = Decimal(row[section][key])
    evidence, added, early_added = {}, [], []
    for ticker, row in missing.items():
        obs = {d: by_ticker[ticker] for d, by_ticker in results.items() if by_ticker[ticker]}
        complete = all(d in obs and obs[d]["final_turnover"] is not None for d in days)
        early_complete = all(d in obs and obs[d]["early_turnover"] is not None for d in days)
        final_price = obs[days[-1]]["final_last"] >= 5 if complete else None
        final_liquid = sum(o["final_turnover"] for o in obs.values()) >= len(days) * 10_000_000 if complete else None
        early_eligible = (
            obs[days[-1]]["early_last"] >= 5
            and sum(o["early_turnover"] for o in obs.values()) >= len(days) * 10_000_000
        ) if early_complete else None
        status = row["financial"]["status"] if row["financial"] else "UNKNOWN"
        evidence[ticker] = {
            "cik": CANDIDATES[ticker], "directory_accession": row["identity"]["accession"],
            "original_financial_status": status,
            "consolidated_hlcv_sessions": sum(o["final_turnover"] is not None for o in obs.values()),
            "consolidated_open_sessions": sum(o["cons_open_available"] for o in obs.values()),
            "nyse_only_ohlcv_sessions": sum(o["nyse_ohlcv_complete"] for o in obs.values()),
            "same_day_revisions_changed": sum(o["revision_changed"] for o in obs.values()),
            "first_and_final_edition_times_et": {str(d): [o["early"], o["final"]] for d, o in obs.items()},
            "price_at_least_usd_5": final_price,
            "average_close_times_volume_at_least_usd_10m": final_liquid,
            "early_edition_passes_both": early_eligible,
        }
        if final_price and final_liquid:
            added.append(ticker)
        if early_eligible:
            early_added.append(ticker)

    baseline = rank(rows)
    if baseline["ranking"] != previous["base"]["ranking"]:
        raise ValueError("predecessor M ranks changed before insertion")
    updated = rank(rows, added=added)
    newly_observed = sum(
        item["consolidated_hlcv_sessions"] == len(days)
        and item["original_financial_status"] in {"ELIGIBLE", "NONPOSITIVE_FCF"}
        for item in evidence.values()
    )
    observed = previous["observed"] + newly_observed
    output = {
        "decision": str(DECISION), "sessions": [str(d) for d in days],
        "predecessor_local_sha256": PRIOR_SHA, "source_files": files,
        "symbols": evidence, "predecessor_coverage": previous["observed"],
        "mixed_coverage": observed, "cohort_denominator": previous["candidate_denominator"],
        "baseline_rank": baseline["ranking"], "mixed_rank": updated["ranking"],
        "mixed_scores": updated["scores"], "early_edition_rank": rank(rows, added=early_added)["ranking"],
        "all_consolidated_ohlcv_admission": "NOT_EVALUATED_OUTSIDE_EIGHT_AND_CONSOLIDATED_OPEN_MISSING",
    }
    (work / "CTA_AUDIT.json").write_bytes((json.dumps(output, indent=2, sort_keys=True) + "\n").encode())
    print(f"{len(results)}/{len(days)} files; mixed coverage {observed}/{previous['candidate_denominator']}; "
          f"rank leader {updated['winner']}")


if __name__ == "__main__":
    main()
