"""As-of inputs for the restricted 2017 satellite cohort."""
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal as D
import json

REVENUE = ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
           "RegulatedAndUnregulatedOperatingRevenue", "OperatingRevenue", "SalesRevenueGoodsNet")
CFO = ("NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations")
CAPEX = ("PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets")
UTILITY_CAPEX = ("CapitalExpendituresOfPublicUtility", "OtherCapitalExpenditures")
INCOME = ("NetIncomeLoss", "ProfitLoss")
SECTORS = ("XLK", "XLI", "XLU")
HISTORY = "DATA/local/us-pit-sector-30slot-20261107"


def cohort(audit, sic_file):
    with sic_file.open(encoding="utf-8-sig", newline="") as stream:
        rows = sorted((r for r in csv.DictReader(stream) if r["accepted_at_et"][:10] <= "2016-12-30"),
                      key=lambda r: r["accepted_at_et"])
    sic = {r["cik"]: r["sic"] for r in rows}
    with audit.open(encoding="utf-8-sig", newline="") as stream:
        candidates = [r for r in csv.DictReader(stream)
                      if r["fund"] in SECTORS and r["identity_status"] in
                      {"CTA_PRE_CUTOFF_POSITIVE", "NASDAQ_OCT_DIRECTORY_PROXY"}
                      and r["price_gate_source"] in {"CTA_RAW_LAST", "STOOQ_ADJUSTED_PROXY"}
                      and D(r["turnover20_proxy"] or 0) >= 10_000_000
                      and (r["fund"] != "XLK" or sic.get(r["issuer_cik"]) == "3674")]
    return {fund: sorted((r for r in candidates if r["fund"] == fund),
                         key=lambda r: (-D(r["turnover20_proxy"]), r["symbol"]))[:3] for fund in SECTORS}


def same_period(end, start, previous_end, previous_start):
    return (357 <= (end - previous_end).days <= 374
            and abs((end - start).days - (previous_end - previous_start).days) <= 9)


def financial_records(path):
    facts = json.loads(path.read_text(encoding="utf-8"))["facts"]
    records = {}
    for taxonomy, tags in (("us-gaap", (*REVENUE, *CFO, *CAPEX, *UTILITY_CAPEX, *INCOME, "Assets")),
                           ("dei", ("EntityPublicFloat",))):
        for tag in tags:
            for row in facts.get(taxonomy, {}).get(tag, {}).get("units", {}).get("USD", ()):
                filed = row.get("filed", "")
                if not "2016-01-01" <= filed <= "2025-12-31" or row.get("form") not in {"10-K", "10-Q"}:
                    continue
                key = row["accn"]
                record = records.setdefault(key, (date.fromisoformat(filed), row["form"], defaultdict(set)))
                start = date.fromisoformat(row["start"]) if "start" in row else None
                end = date.fromisoformat(row["end"])
                record[2][(tag, start, end)].add(D(str(row["val"])))
    return records


def _value(facts, tags, start, end):
    for tag in tags:
        values = facts.get((tag, start, end), ())
        if len(values) == 1:
            return next(iter(values))
    return None


def select_financial(records, day):
    prior = [(f, acc, form, facts) for acc, (f, form, facts) in records.items() if f < day]
    if not prior:
        return None
    filed, acc, _, facts = max(prior, key=lambda x: (x[0], x[1]))
    periods = [(s, e) for tag, s, e in facts if tag in CFO and s is not None and e < filed]
    if (day - filed).days > 150 or not periods:
        return {"filed": filed, "accession": acc, "status": "MISSING_OR_STALE"}
    start, end = max(periods, key=lambda p: (p[1], -p[0].toordinal()))
    matches = [(s, e) for s, e in periods if same_period(end, start, e, s)]
    base = {"filed": filed, "accession": acc, "start": start, "period": end}
    if len(set(matches)) != 1:
        return dict(base, status="MISSING_COMPARABLE")
    old_start, old_end = matches[0]
    revenue = last = None
    for tag in REVENUE:
        revenue = _value(facts, (tag,), start, end)
        last = _value(facts, (tag,), old_start, old_end)
        if revenue is not None and revenue > 0 and last is not None and last > 0:
            break
    cfo = _value(facts, CFO, start, end)
    capex = _value(facts, CAPEX, start, end)
    if capex is None:
        components = [_value(facts, (tag,), start, end) for tag in UTILITY_CAPEX]
        if all(value is not None and value >= 0 for value in components):
            capex = sum(components)
    if revenue is None or revenue <= 0 or last is None or last <= 0 or cfo is None or capex is None or capex < 0:
        return dict(base, status="MISSING_COMPARABLE")
    margin = (cfo - capex) / revenue
    value = None
    value_source = None
    annual = [(f, a, v) for f, a, form, v in prior if form == "10-K"]
    if annual:
        annual_filed, annual_acc, annual_facts = max(annual, key=lambda x: (x[0], x[1]))
        floats = [(e, next(iter(v))) for (tag, s, e), v in annual_facts.items()
                  if tag == "EntityPublicFloat" and s is None and len(v) == 1 and 0 <= (day - e).days <= 550]
        income = [(e, next(iter(v))) for (tag, s, e), v in annual_facts.items()
                  if tag in INCOME and s is not None and 350 <= (e - s).days <= 380
                  and 0 <= (annual_filed - e).days <= 150 and len(v) == 1]
        if floats and income and max(floats)[1] > 0:
            value = max(income)[1] / max(floats)[1]
            value_source = annual_acc
    return dict(base, status="ELIGIBLE" if margin > 0 else "NONPOSITIVE_FCF",
                growth=revenue / last - 1, margin=margin, value=value, value_accession=value_source)


def top_quality(rows, use_value):
    eligible = {s: r for s, r in rows.items() if r and r["status"] == "ELIGIBLE"}
    if not eligible:
        return None
    score = dict.fromkeys(eligible, 0)
    keys = ("growth", "margin", "value") if use_value else ("growth", "margin")
    for key in keys:
        values = sorted(r[key] for r in eligible.values() if r[key] is not None)
        for s, r in eligible.items():
            if r[key] is not None:
                score[s] += 1 + sum(v < r[key] for v in values)
    return min(score, key=lambda s: (-score[s], s))
