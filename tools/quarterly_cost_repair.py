"""Apply a like-for-like revenue minus cost bridge to the previously unobservable stock rows."""
from collections import Counter
import json
from pathlib import Path

from tools.fundamental_metrics import normalize_filings, operating_snapshot
from tools.fundamental_sources import WORK
from tools.historical_research_db import digest


def repair(panel):
    source = WORK / "frozen-companyfacts-receipts.json"
    receipts = json.loads(source.read_bytes())
    clocks = json.loads((WORK / "inventory.json").read_bytes())["accepted"]
    target = "NO_COMPARABLE_REVENUE_AND_MARGIN"
    wanted = {r["cik"] for rows in panel.values() for r in rows if r["cik"] and r["status"] == target}
    filings = {}
    for cik in sorted(wanted):
        receipt = receipts.get(cik, {})
        if "path" not in receipt:
            continue
        path = Path(receipt["path"])
        if digest(path) != receipt["sha256"]:
            raise ValueError("source SHA changed for gross margin bridge")
        raw = json.loads(path.read_bytes())
        assert str(raw["cik"]).zfill(10) == cik
        filings[cik] = normalize_filings(raw, clocks, derive_gross=True)
    corrected, observations = {}, []
    for period, candidates in panel.items():
        corrected[period] = []
        for row in candidates:
            if row["status"] != target or row["cik"] not in filings:
                corrected[period].append(row)
                continue
            latest = operating_snapshot(filings[row["cik"]], row["cutoff"], derive_gross=True)
            derived = bool(latest.get("margin_derivation")) and latest["accession"] == row["accession"]
            passes = derived and latest["improves"] and row["market"] == "True"
            observations.append({"period": period, "ticker": row["ticker"], "cik": row["cik"], "cutoff": row["cutoff"],
                                 "old_status": target, "new_status": "DERIVED_GROSS" if derived else "UNRESOLVED",
                                 "accession": latest.get("accession"), "filed": latest.get("filed"),
                                 "derivation": latest.get("margin_derivation"), "accepted": latest.get("accepted"),
                                 "margin_change": latest.get("margin_change"), "revenue_yoy": latest.get("revenue_yoy"),
                                 "passed_operating_and_market": passes,
                                 "reason": "PASSES_BOTH" if passes else "OPERATING_OR_MARKET_GATE" if derived else "NO_SAME_FILING_MATCH"})
            corrected[period].append(row if not derived else
                                     {**row, **latest, "observed": "True", "passed": str(passes),
                                      "growth": latest["revenue_yoy"], "margin_delta": latest["margin_change"]})
    return corrected, observations, {"original_raw_sources_read": len(filings), "tested_rows": len(observations),
                                     "statuses": dict(Counter(r["new_status"] for r in observations)),
                                     "new_both_gate_rows": sum(r["passed_operating_and_market"] for r in observations),
                                     "financial_receipts_sha256": digest(source)}
