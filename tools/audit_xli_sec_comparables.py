"""Replay the fixed XLI snapshot with six independently reviewed SEC records."""

from copy import deepcopy
from datetime import date, datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from CODE.gim_satellite_inputs import CAPEX, REVENUE, financial_records, same_period, select_financial
from tools.audit_m_quality_migration import rank
from tools.audit_xli_missing_prices import (
    CANDIDATES as CTA_NAMES, DECISION, LOCAL, PRIOR, PRIOR_SHA, TASK as CTA_TASK,
    cta_rows, digest, sessions,
)
from tools.reconcile_us_universe import turnover_proxy

TASK = "us-2020-xli-six-sec-m-comparables-20261109"
ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "RESULTS" / TASK
TARGETS = {"AME", "CPRT", "J", "ITW", "SNA", "JBHT"}
CTA_SHA = "09e5e2f93f8ce2e693b1720d87e4f3015c916d41001eec240449948174e0d531"
CUTOFF = datetime(2020, 1, 30, 14, 30, tzinfo=timezone.utc)  # 09:30 EST


def reviewed_financial(source):
    current = tuple(map(date.fromisoformat, source["current_period"]))
    prior = tuple(map(date.fromisoformat, source["prior_period"]))
    filed = date.fromisoformat(source["filed"])
    accepted = datetime.fromisoformat(source["accepted_at_utc"])
    if (not 0 < (DECISION - filed).days <= 150 or not accepted < CUTOFF
            or not prior[0] < prior[1] < current[0] < current[1] < filed
            or not same_period(current[1], current[0], prior[1], prior[0])):
        raise ValueError("invalid filing date or comparative period")

    rows = source["rows"]
    values = {}
    for key, row in rows.items():
        if row["currency"] != "USD" or len(set(row["context_ids"])) != 2:
            raise ValueError("invalid USD or comparative contexts")
        values[key] = [Decimal(x).scaleb(row["scale"]) for x in row["displayed"]]
    revenue, cfo, capex = (values[k] for k in ("revenue", "cfo", "capex"))
    if min(revenue) <= 0 or min(capex) < 0:
        raise ValueError("invalid revenue or capital outflow magnitude")
    fcf = cfo[0] - capex[0]
    scopes = {row["scope"] for row in rows.values()}
    if scopes != {"CONSOLIDATED"} and (source["cik"] != "0000052988" or fcf >= 0
            or scopes != {"CONSOLIDATED", "CONTINUING_OPERATIONS"}
            or rows["revenue"]["scope"] != "CONTINUING_OPERATIONS"
            or any(rows[key]["scope"] != "CONSOLIDATED" for key in ("cfo", "capex"))):
        raise ValueError("incompatible revenue and cash-flow scope")
    return {
        "status": "ELIGIBLE" if fcf > 0 else "NONPOSITIVE_FCF",
        "accession": source["accession"], "filed": filed, "start": current[0], "period": current[1],
        "growth": revenue[0] / revenue[1] - 1,
        "margin": fcf / revenue[0] if scopes == {"CONSOLIDATED"} else None,
        "fcf_usd": fcf, "values_usd": values,
    }


def verify_filing(symbol, source, existing):
    expected = source["accession"]
    if (existing["status"] != "MISSING_COMPARABLE" or existing["accession"] != expected
            or [existing["start"], existing["period"]] != source["current_period"]):
        raise ValueError(f"wrong archived period for {symbol}")
    receipt = source["submissions_receipt"]
    submissions = LOCAL / TASK / f"{symbol}.sub"
    facts = PRIOR.parent / f"CIK{source['cik']}.json"
    if digest(submissions) != receipt["sha256"] or digest(facts) != source["companyfacts_sha256"]:
        raise ValueError(f"source hash mismatch for {symbol}")
    sub = json.loads(submissions.read_bytes())["filings"]["recent"]
    i = next(i for i, (filed, form) in enumerate(zip(sub["filingDate"], sub["form"]))
             if filed < str(DECISION) and form in ("10-K", "10-Q"))
    if ((sub["accessionNumber"][i], sub["filingDate"][i], sub["acceptanceDateTime"][i], sub["form"][i],
         sub["reportDate"][i], sub["primaryDocument"][i]) !=
        (expected, source["filed"], source["accepted_at_utc"], source["form"], source["current_period"][1],
         source["original"].rsplit("/", 1)[1])):
        raise ValueError(f"filing does not match SEC submissions metadata for {symbol}")
    original = select_financial(financial_records(facts), DECISION)
    if original["status"] != existing["status"] or original["accession"] != expected:
        raise ValueError(f"prior extraction unexpectedly changed for {symbol}")

    audited = reviewed_financial(source)
    rows = source["rows"]
    if hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != (
        source["rendered_extract_sha256"]
    ):
        raise ValueError(f"transcribed extract changed for {symbol}")
    taxonomy = json.loads(facts.read_bytes())["facts"]["us-gaap"]
    for key, row in rows.items():
        tag = row["tag"].removeprefix("us-gaap:")
        values = taxonomy[tag]["units"]["USD"]
        for (start, end), usd in zip((source["current_period"], source["prior_period"]),
                                     audited["values_usd"][key], strict=True):
            matches = {item["val"] for item in values if item["accn"] == expected
                       and item.get("start") == start and item["end"] == end}
            if matches != {usd}:
                raise ValueError(f"original statement disagrees with archived facts: {symbol}/{key}")
    audited["original_gap"] = (
        "CAPEX_TAG_OUTSIDE_BASE_RULE" if rows["capex"]["tag"].split(":")[1] not in CAPEX else
        "REVENUE_TAG_OUTSIDE_BASE_RULE" if rows["revenue"]["tag"].split(":")[1] not in REVENUE else
        "UNEXPLAINED"
    )
    return audited


def archived_mixed_quotes():
    manifest = ROOT / "RESULTS" / CTA_TASK / "CTA_AUDIT.json"
    if digest(manifest) != CTA_SHA:
        raise ValueError("archived CTA manifest changed")
    cta = json.loads(manifest.read_bytes())
    series = {ticker: [] for ticker in CTA_NAMES}
    for day in sessions():
        source = cta["source_files"][str(day)]
        path = LOCAL / CTA_TASK / source["url"].rsplit("/", 1)[1]
        if digest(path) != source["sha256"] or path.stat().st_size != source["bytes"]:
            raise ValueError(f"CTA source changed: {day}")
        for ticker, tape in cta_rows(path, day).items():
            editions = tape["consolidated"]
            bar = editions[max(editions)]
            turnover = turnover_proxy(bar)
            if turnover is None:
                raise ValueError(f"CTA invalid HLCV: {day}/{ticker}")
            series[ticker].append((Decimal(bar["last"]), turnover))
    quotes = {}
    for ticker, bars in series.items():
        close, average = bars[-1][0], sum(turnover for _, turnover in bars) / 20
        receipt = cta["symbols"][ticker]
        if (receipt["cik"] != CTA_NAMES[ticker] or receipt["consolidated_hlcv_sessions"] != len(bars)
                or (close >= 5) != receipt["price_at_least_usd_5"]
                or (average >= 10_000_000) != receipt["average_close_times_volume_at_least_usd_10m"]):
            raise ValueError(f"prior CTA qualification changed for {ticker}")
        quotes[ticker] = {"sessions": len(bars), "adjusted_close": close, "turnover_proxy": average}
    return cta, quotes


def repair_rows(rows, repaired):
    output = deepcopy(rows)
    for row in output:
        ticker = row["identity"]["ticker"]
        if ticker in repaired:
            row["financial"] = repaired[ticker]
            row["gaps"].remove("MISSING_COMPARABLE")
            if repaired[ticker]["status"] != "ELIGIBLE":
                row["gaps"].append(repaired[ticker]["status"])
    return output


def observed(rows):
    return sum(row["quote"]["sessions"] == 20 and row["financial"]["status"] in
               {"ELIGIBLE", "NONPOSITIVE_FCF"} for row in rows)


def main():
    source = json.loads((RESULT / "SOURCES.json").read_bytes())
    if digest(PRIOR) != PRIOR_SHA or source["prior_m_local_sha256"] != PRIOR_SHA:
        raise ValueError("prior M inputs changed")
    original = json.loads(PRIOR.read_bytes())["dates"][str(DECISION)]["XLI"]["dynamic"]
    rows = original["rows"]
    if len(rows) != 69 or set(source["issuer_sources"]) != TARGETS:
        raise ValueError("unexpected cohort")
    cta, quotes = archived_mixed_quotes()
    repairs = {}
    for row in rows:
        ticker, cik = (row["identity"][field] for field in ("ticker", "cik"))
        if ticker in TARGETS:
            spec = source["issuer_sources"][ticker]
            if (spec["cik"] != cik or "MISSING_COMPARABLE" not in row["gaps"]
                    or (ticker == "JBHT" and row["mapping"] != "DATED_ALIAS")):
                raise ValueError(f"wrong identity or missing gap: {ticker}")
            repairs[ticker] = verify_filing(ticker, spec, row["financial"])
        if ticker in quotes:
            if cik != CTA_NAMES[ticker] or "QUOTE20_MISSING" not in row["gaps"]:
                raise ValueError(f"wrong historical CTA mapping: {ticker}")
            row["quote"].update(quotes[ticker])
        for section, keys in (("financial", ("growth", "margin")),
                              ("quote", ("adjusted_close", "turnover_proxy"))):
            for key in keys:
                if row[section].get(key) is not None:
                    row[section][key] = Decimal(row[section][key])

    before = rank(rows)
    before_count = observed(rows)
    if (before["ranking"] != cta["mixed_rank"] or before["scores"] != cta["mixed_scores"]
            or before_count != cta["mixed_coverage"] or set(repairs) != TARGETS):
        raise ValueError("frozen mixed baseline did not reproduce")
    new_rows = repair_rows(rows, repairs)
    if any(a != b for a, b in zip(rows, new_rows, strict=True) if a["identity"]["ticker"] not in TARGETS):
        raise ValueError("non-target rows changed")
    after = rank(new_rows)
    if any(before[k] != after[k] for k in ("eligible_price", "equal_weight_names", "turnover_order")):
        raise ValueError("financial-only changes affected price controls")
    audit = {
        "scope": "PRELIMINARY_M_RANKING_ONLY", "formal_sip_gate": "NOT_PASSED",
        "coverage_basis": "PROXY_MIXED_DIAGNOSTIC", "universe": len(rows),
        "before_coverage": before_count, "after_coverage": observed(new_rows),
        "six_repairs": repairs, "before": before, "after": after,
        "etf_fallback": "XLI", "unchanged_non_target_rows": 63, "cta_files_reused": len(sessions()),
    }
    (LOCAL / TASK / "AUDIT.json").write_bytes(
        (json.dumps(audit, default=str, sort_keys=True, indent=2) + "\n").encode())
    print(f"mixed coverage {before_count} -> {audit['after_coverage']}/69; "
          f"quality {before['winner']} -> {after['winner']}; price-only {len(after['eligible_price'])}")


if __name__ == "__main__":
    main()
