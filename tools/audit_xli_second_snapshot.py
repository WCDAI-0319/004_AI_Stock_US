"""Validate fixed second-snapshot SEC originals against the unchanged M baseline."""

from copy import deepcopy
from datetime import date, datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from CODE.gim_satellite_inputs import CAPEX, REVENUE, financial_records, same_period, select_financial
from tools.audit_m_quality_migration import rank
from tools.audit_xli_missing_prices import LOCAL, PRIOR, PRIOR_SHA, digest
from tools.audit_xli_sec_comparables import RESULT as OLD_RESULT, reviewed_financial

TASK = "us-m-sec-extractor-second-snapshot-20261109"
ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "RESULTS" / TASK
DAY = date(2025, 11, 28)
CUTOFF = datetime(2025, 11, 28, 14, 30, tzinfo=timezone.utc)
OLD_NAMES = {"AME", "CPRT", "J", "ITW", "SNA", "JBHT"}
CONTROLS = ("HWM", "ADP", "BA")
CAPEX_EXTENSION = {
    "SNA": "PaymentsForCapitalImprovements",
    "ADP": "PaymentsToAcquireOtherPropertyPlantAndEquipment",
}
SPAN_DAYS = {
    "YTD_9M": range(272, 277),
    "YTD_39_WEEKS": range(273, 274),
    "FY2026_Q1_YTD_3M": range(90, 94),
    "FY_52_WEEKS": range(364, 365),
}


def checked_financial(symbol, identity, source):
    if source["cik"] != identity["cik"] or (symbol == "JBHT" and identity["mapping"] != "DATED_ALIAS"):
        raise ValueError("historical issuer identity mismatch")
    filed = date.fromisoformat(source["filingDate"])
    accepted = datetime.fromisoformat(source["acceptanceDateTime"])
    current, previous = (tuple(map(date.fromisoformat, source[key])) for key in ("current_period", "prior_period"))
    lengths = [(end - start).days + 1 for start, end in (current, previous)]
    if (not 0 < (DAY - filed).days <= 150 or not accepted < CUTOFF
            or not previous[0] < previous[1] < current[0] < current[1] < filed
            or not all(n in SPAN_DAYS[source["period_type"]] for n in lengths)
            or not same_period(current[1], current[0], previous[1], previous[0])):
        raise ValueError("invalid filing time or non-comparable span")

    fields = source["fields"]
    tags = {name: field["tag"].removeprefix("us-gaap:") for name, field in fields.items()}
    if (tags["revenue"] not in (*REVENUE, "RevenueFromContractWithCustomerIncludingAssessedTax")
            or tags["cfo"] != "NetCashProvidedByUsedInOperatingActivities"
            or tags["capex"] not in (*CAPEX, CAPEX_EXTENSION.get(symbol))):
        raise ValueError("invalid statement concept")
    if symbol == "SNA" and tags["revenue"] != "Revenues":
        raise ValueError("financial services revenue excluded from consolidated denominator")
    values = {}
    for name, field in fields.items():
        if (field["unit"] != "USD" or field["periods"] != [source["current_period"], source["prior_period"]]
                or len(set(field["contexts"])) != 2 or len(field["displayed_signed"]) != 2):
            raise ValueError("invalid fact unit, contexts, or periods")
        values[name] = [Decimal(x).scaleb(field["scale"]) for x in field["displayed_signed"]]
    revenue, cfo, capex = (values[key] for key in ("revenue", "cfo", "capex"))
    if min(revenue) <= 0 or min(capex) < 0:
        raise ValueError("invalid revenue or CAPEX sign")
    if any(fields[k]["scope"] != "CONSOLIDATED" for k in ("cfo", "capex")):
        raise ValueError("unverified cash-flow scope")
    fcf = cfo[0] - capex[0]
    comparable = fields["revenue"]["scope"] == "CONSOLIDATED"
    status = ("ELIGIBLE" if fcf > 0 else "NONPOSITIVE_FCF") if comparable else "MISSING_COMPARABLE"
    return {
        "accession": source["accessionNumber"], "filed": source["filingDate"],
        "start": source["current_period"][0], "period": source["current_period"][1],
        "growth": revenue[0] / revenue[1] - 1,
        "margin": fcf / revenue[0] if comparable else None,
        "fcf_usd": fcf, "values_usd": values, "status": status,
        "scope_match": comparable, "revenue_base_tag_supported": tags["revenue"] in REVENUE,
        "capex_base_tag_supported": tags["capex"] in CAPEX,
    }


def verify_original(symbol, source, baseline):
    submissions = LOCAL / TASK / f"{symbol}.sub"
    facts = LOCAL / source["companyfacts_directory"] / f"CIK{source['cik']}.json"
    if digest(submissions) != source["sub_sha256"] or digest(facts) != source["companyfacts_sha256"]:
        raise ValueError(f"SEC input changed for {symbol}")
    fields = source["fields"]
    if hashlib.sha256(json.dumps(fields, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != (
        source["rendered_fields_sha256"]
    ):
        raise ValueError(f"rendered evidence changed for {symbol}")

    sub = json.loads(submissions.read_bytes())["filings"]["recent"]
    i = next(i for i, (accepted, form) in enumerate(zip(sub["acceptanceDateTime"], sub["form"]))
             if form in ("10-K", "10-Q") and datetime.fromisoformat(accepted) < CUTOFF)
    keys = ("accessionNumber", "acceptanceDateTime", "filingDate", "reportDate", "form", "primaryDocument")
    if any(sub[key][i] != source[key] for key in keys) or source["reportDate"] != source["current_period"][1]:
        raise ValueError(f"not latest PIT original for {symbol}")
    old = select_financial(financial_records(facts), DAY)
    if any(str(old[key]) != baseline[key] for key in ("accession", "status", "filed", "start", "period")):
        raise ValueError(f"historical baseline filing changed for {symbol}")
    if old["accession"] != source["accessionNumber"] or str(old["start"]) != source["current_period"][0]:
        raise ValueError(f"financial-period baseline mismatch for {symbol}")

    result = checked_financial(symbol, source["identity"], source)
    gaap = json.loads(facts.read_bytes())["facts"]["us-gaap"]
    for name, field in fields.items():
        tag = field["tag"].removeprefix("us-gaap:")
        entries = gaap[tag]["units"]["USD"]
        for (start, end), expected in zip(field["periods"], result["values_usd"][name], strict=True):
            matches = {entry["val"] for entry in entries if entry["accn"] == source["accessionNumber"]
                       and entry.get("start") == start and entry["end"] == end}
            if matches != {expected}:
                raise ValueError(f"original differs from archived CompanyFacts: {symbol}/{name}")
    return result


def mixed_count(rows):
    return sum(row["quote"]["sessions"] == 20 and row["financial"]["status"] in
               ("ELIGIBLE", "NONPOSITIVE_FCF") for row in rows)


def main():
    spec = json.loads((RESULT / "SOURCES.json").read_bytes())
    prior_audit = OLD_RESULT / "AUDIT.json"
    if digest(PRIOR) != PRIOR_SHA or spec["baseline_sha256"] != PRIOR_SHA or (
        digest(prior_audit) != spec["prior_2020_audit_sha256"]
    ):
        raise ValueError("frozen baseline changed")
    old = json.loads(prior_audit.read_bytes())
    old_sources = json.loads((OLD_RESULT / "SOURCES.json").read_bytes())["issuer_sources"]
    j_2020 = reviewed_financial(old_sources["J"])
    if (old["after_coverage"] != 69 or old["after"]["winner"] != "URI"
            or j_2020["fcf_usd"] != -502_413_000 or j_2020["status"] != "NONPOSITIVE_FCF"):
        raise ValueError("2020 regression")
    known = json.loads(PRIOR.read_bytes())["dates"][str(DAY)]["XLI"]["dynamic"]
    rows = known["rows"]
    records = {row["identity"]["ticker"]: row for row in rows}
    if len(rows) != 79 or len(records) != 79:
        raise ValueError("2025 XLI cohort changed")
    six = {source["cik"] for source in old_sources.values()}
    remaining = sorted((r["identity"]["cik"], s) for s, r in records.items() if r["identity"]["cik"] not in six)
    if tuple(s for _, s in remaining[:3]) != CONTROLS or set(spec["issuers"]) != OLD_NAMES.union(CONTROLS):
        raise ValueError("fixed issuer panel changed")

    repairs = {}
    for symbol, source in spec["issuers"].items():
        row = records[symbol]
        source["identity"] = {**row["identity"], "mapping": row["mapping"]}
        if symbol in OLD_NAMES and source["cik"] != old_sources[symbol]["cik"]:
            raise ValueError(f"2020 issuer does not match 2025 cohort: {symbol}")
        repairs[symbol] = verify_original(symbol, source, row["financial"])
    for row in rows:
        for section, keys in (("financial", ("growth", "margin")), ("quote", ("adjusted_close", "turnover_proxy"))):
            for key in keys:
                if row[section].get(key) is not None:
                    row[section][key] = Decimal(row[section][key])
    before = rank(rows)
    if before != known["base"] or mixed_count(rows) != known["observed"]:
        raise ValueError("frozen 2025 M baseline did not reproduce")
    updated = deepcopy(rows)
    for row in updated:
        repair = repairs.get(row["identity"]["ticker"])
        if repair:
            row["financial"] = repair
    after = rank(updated)
    if any(before[k] != after[k] for k in ("eligible_price", "turnover_order", "equal_weight_names")):
        raise ValueError("unmodified price controls changed")
    audit = {
        "scope": "PRELIMINARY_M_RANKING_ONLY", "validation": "FIXED_SECOND_SNAPSHOT_DIAGNOSTIC",
        "exposure": "EXPOSED_HISTORICAL", "formal_sip_gate": "NOT_PASSED",
        "universe": len(rows), "before_coverage": mixed_count(rows), "after_coverage": mixed_count(updated),
        "panel_all_filing_fields": len(repairs),
        "panel_matched_scope": sum(r["scope_match"] for r in repairs.values()),
        "panel_span_mismatches": 0, "repairs": repairs, "before": before, "after": after,
        "prior_2020_coverage": old["after_coverage"], "prior_2020_j_fcf_usd": j_2020["fcf_usd"],
        "remaining_unobserved": sorted(r["identity"]["ticker"] for r in updated if not mixed_count([r])),
    }
    (LOCAL / TASK / "AUDIT.json").write_bytes(
        (json.dumps(audit, sort_keys=True, default=str, indent=2) + "\n").encode()
    )
    print(f"2025 mixed coverage {audit['before_coverage']} -> {audit['after_coverage']}/79, "
          f"M leader {before['winner']} -> {after['winner']}")


if __name__ == "__main__":
    main()
