"""Read the eight-quarter output, explain historical cases and verify account prerequisites."""
import argparse
from collections import Counter, defaultdict
from datetime import date
import json
from pathlib import Path

from tools.database_audit import window
from tools.database_selection import bars, load_csv
from tools.fundamental_rights import raw_days, raw_evaluation
from tools.quarterly_mixed_research import (BENCHMARKS, LIMIT, LOCAL, OUT, PERIODS, PREVIOUS, PREVIOUS_TASK,
                                           PRIMARY, ROOT, WORK, connect, digest, save, write)

THEMES = ("AI", "SEMICONDUCTORS", "POWER", "WEIGHT_LOSS", "ONCOLOGY")
FOCUS = ("QQQ", "SMH", "SPCX", "LLY", "ETN")
ALT = "MIXED_CLASS_NORMALIZED"
REPAIR = "MIXED_COST_REPAIR"


def historical_examples():
    sources = load_csv(OUT / "ISSUER_EVIDENCE.csv")
    assert all(r["published"] <= "20251231" for r in sources)
    coverage = {r["period"]: r["cutoff"] for r in load_csv(OUT / "COVERAGE.csv")}
    funnel = load_csv(WORK / "FULL_FUNNEL.csv")
    lookup = {(r["period"], r["ticker"]): r for r in funnel}
    candidate_rows = []
    for row in funnel:
        cutoff = coverage[row["period"]]
        theme = row["theme"]
        tags = set(row["tags"].split(";"))
        labels = set()
        if theme == "AI_SOFTWARE" or "AI_SOFTWARE" in tags:
            labels.add("AI")
        if theme == "SEMICONDUCTOR" or "SEMICONDUCTOR" in tags:
            labels.add("SEMICONDUCTORS")
        if theme in ("POWER", "UTILITIES") or "POWER" in tags:
            labels.add("POWER")
        issued = [s for s in sources if s["ticker"] == row["ticker"] and s["cik"] == row["cik"] and s["published"] < cutoff]
        labels.update(s["theme"] for s in issued)
        for label in sorted(labels):
            notes = [s for s in issued if s["theme"] == label]
            candidate_rows.append({**row, "diagnostic_theme": label,
                                   "theme_evidence_basis": "DATED_ISSUER_OR_REGULATOR_SAMPLE" if notes else "HISTORICAL_EXPOSURE_CLASSIFICATION_PROXY",
                                   "business_evidence_types": ";".join(sorted({s["kind"] for s in notes})),
                                   "latest_business_evidence_date": max((s["published"] for s in notes), default=None)})
    # A public issuer example with no matching historical panel row remains visible.
    for p, cutoff in coverage.items():
        for s in sources:
            if s["published"] >= cutoff:
                continue
            row = lookup.get((p, s["ticker"]))
            if row and row["cik"] == s["cik"]:
                continue
            candidate_rows.append({"period": p, "ticker": s["ticker"], "kind": "STOCK", "cik": s["cik"],
                                   "diagnostic_theme": s["theme"], "theme_evidence_basis": "DATED_ISSUER_OR_REGULATOR_SAMPLE",
                                   "business_evidence_types": s["kind"], "latest_business_evidence_date": s["published"],
                                   "stage": "ISSUER_CIK_OR_PRICE_SCOPE_UNVERIFIED"})
    focus = []
    for p in PERIODS:
        for ticker in FOCUS:
            row = lookup.get((p, ticker))
            if row:
                focus.append({**row, "cutoff": coverage[p]})
            else:
                stage = "SPCX_NOT_LISTED_IN_HISTORICAL_WINDOW" if ticker == "SPCX" else "HISTORICAL_PRICE_SCOPE_OR_IDENTITY_UNVERIFIED"
                focus.append({"period": p, "ticker": ticker, "cutoff": coverage[p], "stage": stage})
    counts = []
    for p in PERIODS:
        for label in THEMES:
            dedup = {r["ticker"]: r for r in candidate_rows if r["period"] == p and r["diagnostic_theme"] == label}
            rows = list(dedup.values())
            counts.append({"period": p, "theme": label, "observed_candidate_or_identity_examples": len(rows),
                           "eligible_ranked": sum(bool(r.get("rank")) for r in rows),
                           "issuer_document_examples": sum(r["theme_evidence_basis"] == "DATED_ISSUER_OR_REGULATOR_SAMPLE" for r in rows),
                           "primary_top20": sum(bool(r.get("rank")) and int(r["rank"]) <= 20 for r in rows),
                           "primary_top10": sum(r["stage"] == "TOP10" for r in rows),
                           "class_normalized_top10": sum(bool(r.get("class_normalized_rank")) and int(r["class_normalized_rank"]) <= 10 for r in rows),
                           "true_full_market_theme_denominator": "UNKNOWN"})
    write("FOCUS_DIAGNOSTICS.csv", focus)
    write("THEME_CANDIDATES.csv", candidate_rows)
    write("THEME_COVERAGE.csv", counts)


def rights(download=False):
    picks = [r for r in load_csv(OUT / "SELECTIONS.csv") if r["method"] in (PRIMARY, ALT, REPAIR, *BENCHMARKS)]
    names = {r["ticker"] for r in picks}
    directory = WORK / "kibot-evaluation"
    directory.mkdir(exist_ok=True)
    receipt_path = directory / "receipts.json"
    prior = json.loads((LOCAL / PREVIOUS_TASK / "kibot-evaluation" / "receipts.json").read_bytes())
    prior = {t: r for t, r in prior.items() if t in names and r.get("status") == "AVAILABLE_EVALUATION_ONLY"}
    if not receipt_path.exists():
        save("receipts.json", prior, directory)
    if download:
        raw_evaluation(names, directory)
    receipts = json.loads(receipt_path.read_bytes())
    dates = {}
    for t in sorted(names):
        r = receipts.get(t, {})
        if r.get("status") == "AVAILABLE_EVALUATION_ONLY":
            path = Path(r["path"])
            assert digest(path) == r["sha256"], t
            dates[t] = set(raw_days(path.read_bytes()))
    actions = defaultdict(list)
    for r in load_csv(PREVIOUS / "ISSUER_ACTION_SAMPLES.csv"):
        actions[r["ticker"]].append(r)
    manifest = json.loads((ROOT / "DATA/SOURCE_MANIFEST.json").read_bytes())
    for component in manifest["datasets"]:
        p = ROOT / component["local_path"]
        assert digest(p) == component["sha256"]
        for item in load_csv(p):
            if "2024-01-01" <= item["ex_date"] <= "2025-12-31":
                actions[component["symbol"]].append({"event": "CASH_DISTRIBUTION", "ex_or_effective_date": item["ex_date"]})
    with connect() as db:
        calendar = sorted(bars(db, "SPY", LIMIT))
    rows = []
    for r in picks:
        entry, mark, exit_day, days = window(r["period"], calendar)
        source_days = dates.get(r["ticker"], set())
        known_actions = actions[r["ticker"]]
        rows.append({**r, "entry_day": entry, "mark_day": mark, "next_open_day": exit_day,
                     "entry_regular_way_settlement_lag": 1 if date.fromisoformat(entry) >= date(2024, 5, 28) else 2,
                     "broker_cash_available_by_next_order": "UNKNOWN",
                     "raw_eval_status": receipts.get(r["ticker"], {}).get("status", "UNKNOWN"),
                     "raw_eval_days_covered": sum(d in source_days for d in days), "required_days": len(days),
                     "raw_eval_entry_covered": entry in source_days,
                     "raw_eval_next_open_covered": exit_day in source_days if exit_day else "UNKNOWN_2026",
                     "documented_issuer_cash_events": sum(a["event"] == "CASH_DISTRIBUTION" for a in known_actions),
                     "documented_share_action_examples": ";".join(a["event"] + " " + a["ex_or_effective_date"] for a in known_actions
                                                                  if a["event"] != "CASH_DISTRIBUTION"),
                     "certified_execution_price": "UNKNOWN", "complete_split_and_share_basis": "UNKNOWN",
                     "complete_cash_entitlements_and_posting": "UNKNOWN", "account_cagr": "UNKNOWN"})
    main_names = {r["ticker"] for r in picks if r["method"] in (PRIMARY, *BENCHMARKS)}
    summary = {"combined_distinct_names": len(names), "main_and_benchmark_distinct_names": len(main_names),
               "main_and_benchmark_raw_available": len(main_names & dates.keys()), "raw_available": len(dates),
               "reused_predecessor_raw": len(prior), "new_valid_raw": len(dates.keys() - prior.keys()),
               "checked_security_quarters": len(rows), "full_raw_date_paths": sum(r["raw_eval_days_covered"] == r["required_days"] for r in rows),
               "raw_provider": "Kibot documented guest evaluation only; raw samples retained locally",
               "verified_complete_account_inputs": 0, "account_cagr": "UNKNOWN",
               "raw_receipt_sha256": digest(receipt_path)}
    write("ACCOUNT_PREREQUISITES.csv", rows)
    save("RIGHTS_AUDIT.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--download", action="store_true")
    args = cli.parse_args()
    historical_examples()
    rights(args.download)
