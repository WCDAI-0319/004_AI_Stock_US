"""Replay the 2025 XLI M ranking with only the reviewed ODFL row changed."""
from copy import deepcopy
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from CODE.gim_satellite_inputs import financial_records, select_financial
from tools.audit_m_quality_migration import rank
from tools.audit_xli_second_snapshot import DAY, checked_financial, mixed_count


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "RESULTS/us-2025-xli-odfl-sec-comparable-20261109"
CIK = "0000878927"
ACCESSION = "0001193125-25-268415"
CURRENT = ["2025-01-01", "2025-09-30"]
PRIOR = ["2024-01-01", "2024-09-30"]
TAGS = {
    "revenue": "us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax",
    "cfo": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
    "capex": "us-gaap:PaymentsToAcquireProductiveAssets",
}


def odfl_financial(source):
    if (
        (source["ticker"], source["cik"], source["accessionNumber"], source["form"])
        != ("ODFL", CIK, ACCESSION, "10-Q")
        or source["reportDate"] != CURRENT[1]
        or source["current_period"] != CURRENT
        or source["prior_period"] != PRIOR
        or source["period_type"] != "YTD_9M"
    ):
        raise ValueError("Wrong ODFL issuer, filing or fiscal periods")
    fields = source["fields"]
    if {key: field["tag"] for key, field in fields.items()} != TAGS or any(
        field["scope"] != "CONSOLIDATED" or field["scale"] != 3 for field in fields.values()
    ):
        raise ValueError("Wrong statement concept, scale or accounting scope")
    return checked_financial("ODFL", {"cik": CIK}, source)


def canonical_sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read_verified(record, *, tracked=False):
    data = (ROOT / record["path"]).read_bytes()
    if tracked:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != record["sha256"]:
        raise ValueError(f"Input hash mismatch: {record['path']}")
    return json.loads(data)


def frozen_snapshot(document):
    return document["dates"][str(DAY)]["XLI"]["dynamic"]


def verify_companyfacts(spec, old, repair):
    facts = read_verified(spec["companyfacts"])
    selected = select_financial(financial_records(ROOT / spec["companyfacts"]["path"]), DAY)
    if any(str(selected[key]) != old[key] for key in ("status", "accession", "filed", "start", "period")):
        raise ValueError("Original CompanyFacts extraction does not reproduce the missing row")
    for key, tag in TAGS.items():
        entries = facts["facts"]["us-gaap"][tag.removeprefix("us-gaap:")]["units"]["USD"]
        for (start, end), expected in zip((CURRENT, PRIOR), repair["values_usd"][key], strict=True):
            matches = {
                entry["val"] for entry in entries
                if entry["accn"] == ACCESSION and entry["form"] == "10-Q"
                and entry["filed"] == spec["filing"]["filingDate"]
                and entry.get("start") == start and entry["end"] == end
            }
            if matches != {expected}:
                raise ValueError(f"Rendered filing and SEC facts differ: {key}/{start}")


def audit():
    spec = json.loads((RESULT / "SOURCES.json").read_bytes())
    prior = {key: read_verified(record, tracked=True) for key, record in spec["published"].items()}
    published = frozen_snapshot(prior["rankings"])
    snapshot = frozen_snapshot(read_verified(spec["local_migration"]))
    redacted = deepcopy(snapshot)
    for row in redacted["rows"]:
        if row["quote"]:
            row["quote"].pop("adjusted_close", None)
            row["quote"].pop("turnover_proxy", None)
    if redacted != published:
        raise ValueError("Local panel differs from the published identity and availability panel")
    rows = snapshot["rows"]
    frozen_rank = prior["audit_2025"]
    tickers = {row["identity"]["ticker"] for row in rows}
    if len(rows) != 79 or len(tickers) != 79 or "ODFL" not in tickers:
        raise ValueError("Frozen 79-name XLI universe changed")
    odfl = next(row for row in rows if row["identity"]["ticker"] == "ODFL")
    filing = spec["filing"]
    old = odfl["financial"]
    if (
        (odfl["identity"]["cik"], odfl["identity"]["venue"], odfl["mapping"])
        != (filing["cik"], filing["venue"], filing["mapping"])
        or old["accession"] != filing["accessionNumber"]
        or old["filed"] != filing["filingDate"]
        or [old["start"], old["period"]] != CURRENT
        or old["status"] != "MISSING_COMPARABLE"
        or odfl["quote"]["sessions"] != 20
        or odfl["quote"]["cutoff"] != "20251126"
        or odfl["quote"]["raw_20_day_verified"] is not False
    ):
        raise ValueError("Historical ODFL row or price proxy changed")

    if canonical_sha(filing["fields"]) != spec["rendered_fields_sha256"]:
        raise ValueError("Rendered source extract changed")
    repair = odfl_financial(filing)
    verify_companyfacts(spec, old, repair)

    quote_sha = canonical_sha({row["identity"]["ticker"]: row["quote"] for row in rows})
    if quote_sha != spec["quote_panel_sha256"]:
        raise ValueError("2025 archived quote panel hash mismatch")
    baseline = deepcopy(rows)
    for row in baseline:
        ticker = row["identity"]["ticker"]
        if ticker in frozen_rank["repairs"]:
            row["financial"] = deepcopy(frozen_rank["repairs"][ticker])
        for section, keys in (
            ("financial", ("growth", "margin")),
            ("quote", ("adjusted_close", "turnover_proxy")),
        ):
            for key in keys:
                if row[section].get(key) is not None:
                    row[section][key] = Decimal(row[section][key])
    before = rank(baseline)
    before_count = mixed_count(baseline)
    if before != frozen_rank["after"] or before_count != frozen_rank["after_coverage"]:
        raise ValueError("Published 2025 M baseline failed to reproduce")

    updated = [
        {**row, "financial": repair} if row["identity"]["ticker"] == "ODFL" else row
        for row in baseline
    ]
    after = rank(updated)
    if any(before[key] != after[key] for key in ("eligible_price", "turnover_order", "equal_weight_names")):
        raise ValueError("Price or turnover controls changed")
    changed = [
        before_row["identity"]["ticker"]
        for before_row, after_row in zip(baseline, updated, strict=True)
        if before_row["financial"] != after_row["financial"]
    ]
    prior_2020 = prior["audit_2020"]
    prior_j_2020 = int(Decimal(prior_2020["six_repairs"]["J"]["fcf_usd"]))
    prior_j_2025 = prior["audit_j"]["years"]["2025"]["continuing_fcf_margin"]
    if prior_j_2020 != -502_413_000 or prior_2020["after_coverage"] != 69 or prior_j_2025 is not None:
        raise ValueError("Protected 2020 or Jacobs 2025 evidence changed")
    return {
        "result_class": "PRELIMINARY_M_RANKING_ONLY",
        "exposure": "EXPOSED_HISTORICAL",
        "formal_sip_gate": "NOT_PASSED",
        "universe": len(rows),
        "mixed_coverage": [before_count, mixed_count(updated)],
        "quote_panel_sha256": quote_sha,
        "odfl_price_proxy": {
            "sessions": odfl["quote"]["sessions"],
            "last_session": "2025-11-26",
            "price_and_turnover_thresholds_pass": "ODFL" in after["eligible_price"],
            "raw_20_day_verified": False,
        },
        "odfl": repair,
        "odfl_rank": after["ranking"].index("ODFL") + 1 if "ODFL" in after["ranking"] else None,
        "changed_financial_inputs": changed,
        "before": before,
        "after": after,
        "unresolved": sorted(row["identity"]["ticker"] for row in updated if not mixed_count([row])),
        "prior_2020_coverage": prior_2020["after_coverage"],
        "prior_2020_j_fcf_usd": prior_j_2020,
        "prior_2025_j_fcf_margin": prior_j_2025,
    }


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2, default=str))
