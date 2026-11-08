"""Audit the fixed M cohort and two dated portability slices without replaying returns."""
import argparse
from bisect import bisect_left
from collections import Counter
import csv
from datetime import date
from decimal import Decimal as D
import hashlib
import json
from itertools import product
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile

from CODE.gim_satellite_inputs import (
    CAPEX, CFO, HISTORY, INCOME, REVENUE, SECTORS, UTILITY_CAPEX, _value,
    cohort, financial_records, same_period, select_financial,
)
from tools.evaluate_watchlist_timing import LOCAL, ROOT, load_prices
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import identity_gate
from tools.replay_fubon_buying_power import PREVIOUS_SHA, plain


TASK = "us-m-satellite-pool-bias-scale-audit-20261108"
OUT = LOCAL / TASK
PRIOR = LOCAL / "us-gim-satellite-defense-matched-20261108"
ARCHIVE = LOCAL / "us-stooq-browser-acquisition-20261107/d_us_txt.zip"
PIT = Path(HISTORY)
SNAPSHOTS = ("2020-01-30", "2025-11-28")
CASES = ("quality/hold/10", "equal/hold/10")
ONE = D(1)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def baseline_gate(rows, sics, fund):
    identity = [r for r in rows if r["identity_status"] in {"CTA_PRE_CUTOFF_POSITIVE", "NASDAQ_OCT_DIRECTORY_PROXY"}]
    priced = [r for r in identity if r["price_gate_source"] in {"CTA_RAW_LAST", "STOOQ_ADJUSTED_PROXY"}]
    liquid = [r for r in priced if D(r["turnover20_proxy"] or 0) >= 10_000_000]
    sector = [r for r in liquid if fund != "XLK" or sics.get(r["issuer_cik"]) == "3674"]
    return dict(disclosed=len(rows), identity=len(identity), price=len(priced), turnover=len(liquid),
                sector=len(sector), outside_top3=[r["symbol"] for r in sorted(
                    sector,key=lambda r:(-D(r["turnover20_proxy"]),r["symbol"]))[3:]])


def quarter_growth(records, day):
    """Only same-accession, same-tag comparable quarters; disclose no result if ambiguous."""
    points = {}
    for acc, (filed, _, facts) in sorted(records.items(), key=lambda item:(item[1][0],item[0])):
        if not 0 < (day-filed).days <= 280:
            continue
        for tag in REVENUE:
            periods = [(s,e) for t,s,e in facts if t == tag and s is not None
                       and 70 <= (e-s).days <= 110 and e < filed]
            for start,end in sorted(periods):
                if not 0 < (filed-end).days <= 150:
                    continue
                matches = [(s,e) for s,e in periods if same_period(end,start,e,s)]
                if len(matches) != 1:
                    continue
                now = _value(facts,(tag,),start,end)
                then = _value(facts,(tag,),*matches[0])
                if now is None or then is None or min(now,then) <= 0:
                    continue
                known = points.get(end)
                if known is None or filed > known[0]:
                    points[end] = filed,acc,tag,now/then-1
    if not points:
        return None
    end = max(points)
    filed,acc,tag,growth = points[end]
    if (day-filed).days > 150 or (day-end).days > 190:
        return None
    before = max((d for d in points if 70 <= (end-d).days <= 120 and points[d][2] == tag),default=None)
    return dict(period=end, filed=filed, accession=acc, tag=tag, growth=growth,
                acceleration=None if before is None else growth-points[before][3],
                previous_accession=None if before is None else points[before][1])


def diagnostics(records, day):
    m = select_financial(records,day)
    q = quarter_growth(records,day)
    fiscal = {}
    if m and "start" in m:
        facts = records[m["accession"]][2]
        start,end = m["start"],m["period"]
        for field,tags in (("net_income",INCOME),("operating_cash",CFO),("capex",CAPEX)):
            fiscal[field] = _value(facts,tags,start,end)
        if fiscal["capex"] is None:
            components = [_value(facts,(tag,),start,end) for tag in UTILITY_CAPEX]
            if all(v is not None and v >= 0 for v in components):
                fiscal["capex"] = sum(components)
    return dict(baseline=m, standalone=q, fiscal=fiscal)


def summarize(rows):
    counts = Counter()
    for r in rows:
        counts["total"] += 1
        m = r["baseline"] or {}
        q = r["standalone"] or {}
        counts[m.get("status","NO_PRIOR_FILING")] += 1
        counts["ytd_growth"] += m.get("growth") is not None
        counts["valuation"] += m.get("value") is not None
        counts["single_quarter_growth"] += q.get("growth") is not None
        counts["positive_single_quarter_growth"] += (q.get("growth") or 0) > 0
        counts["acceleration"] += q.get("acceleration") is not None
        counts["positive_acceleration"] += (q.get("acceleration") or 0) > 0
        for field,value in r["fiscal"].items():
            counts[field] += value is not None
            counts[f"positive_{field}"] += value is not None and value > 0
    return dict(counts)


def industry(sic):
    if sic == "3674":
        return "semiconductors"
    if sic.startswith(("372","376")):
        return "aerospace"
    if sic in {"4911","4931"}:
        return "electric_utilities"
    return None


def samples(rows):
    groups = {}
    for row in sorted(rows,key=lambda x:(x["ticker_asof"],x["issuer_cik_candidate"])):
        day = row["research_asof"]
        sector = industry(row["sic_observed"])
        if (day not in SNAPSHOTS or sector is None or row["join_status"] != "ISSUER_SIC_CANDIDATE"
                or not row["security_type_evidence"].startswith("COMMON")):
            continue
        if max(row["issuer_filed_date"],row["sic_accepted_et"][:10]) >= day:
            raise ValueError("PIT snapshot contains same-day or future evidence")
        groups.setdefault((day,sector),{}).setdefault(row["issuer_cik_candidate"],row)
    return groups


def collect(ciks):
    receipts = {}
    for cik in sorted(ciks):
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        path = OUT / f"CIK{cik}.json"
        try:
            request = Request(url,headers={"User-Agent":"004 historical market data research/1.0",
                                           "Accept":"application/json"})
            with urlopen(request,timeout=18) as response:
                raw = response.read()
            doc = json.loads(raw)
            if int(doc["cik"]) != int(cik):
                raise ValueError("SEC CIK mismatch")
            receipts[cik] = dict(url=url,status="HTTP_200",bytes=len(raw),raw_sha256=hashlib.sha256(raw).hexdigest())
            for taxonomy in doc["facts"].values():
                for fact in taxonomy.values():
                    for unit,values in fact["units"].items():
                        fact["units"][unit] = [v for v in values if v.get("filed","") < "2026-01-01"
                                               and v.get("end","") < "2026-01-01"]
            path.write_text(json.dumps(doc,separators=(",",":")),encoding="utf-8")
            receipts[cik]["sealed_slice_sha256"] = digest(path)
        except (URLError,TimeoutError) as error:
            receipts[cik] = dict(url=url,status="UNKNOWN_SOURCE_ACCESS",error=str(error))
        sleep(.32)
    (OUT/"sec-receipts.json").write_text(json.dumps(receipts,indent=2),encoding="utf-8")


def historical_slices(groups, original, receipts):
    symbols = {"SPY"}
    for g in groups.values():
        symbols.update(r["ticker_asof"] for r in list(g.values())[:3])
    with ZipFile(ARCHIVE) as z:
        names = Counter(Path(name).name.lower() for name in z.namelist())
    present = {s:"20160104" for s in sorted(symbols) if names[f"{s.lower()}.us.txt"] == 1}
    bars = {}
    errors = {}
    for s in present:
        try:
            bars.update(load_prices(ARCHIVE,{s:present[s]}))
        except ValueError as e:
            errors[s] = str(e)
    sessions = sorted(bars["SPY"])
    sections = {}
    for (day,sector),group in sorted(groups.items()):
        selected = []
        past = bisect_left(sessions,day.replace("-",""))
        window = sessions[past-20:past]
        for cik,r in list(group.items())[:3]:
            s = r["ticker_asof"]
            by_date = bars.get(s,{})
            n = sum(d in by_date for d in window)
            proxy_pass = (None if n != 20 else
                          by_date[window[-1]].close >= 5 and
                          sum(by_date[d].close*by_date[d].volume for d in window)/20 >= 10_000_000)
            path = OUT / f"CIK{cik}.json"
            receipt = receipts.get(cik,{})
            if receipt.get("sealed_slice_sha256") and digest(path) != receipt["sealed_slice_sha256"]:
                raise ValueError(f"SEC slice hash mismatch for {cik}")
            facts = financial_records(path) if receipt.get("status") == "HTTP_200" else {}
            result = diagnostics(facts,date.fromisoformat(day))
            selected.append(dict(ticker=s,cik=cik,issuer_accession=r["issuer_form_accession"],
                                 sic=r["sic_observed"],sic_accepted_et=r["sic_accepted_et"],
                                 price_sessions=n,price_error=errors.get(s),price_turnover_proxy_pass=proxy_pass,
                                 sec=receipt.get("status","UNKNOWN"),**result))
        old = sorted(set(r["ticker_asof"] for r in group.values()) & {s for seq in original["pool"].values() for s in seq})
        sections[f"{day}/{sector}"] = dict(issuer_candidates=len(group),original_pool_overlap=old,sample=selected)
    return sections


def action_exposure(original):
    actions = (("2022-02-02","EXC","CEG",3,D("41.95"),D("53.02")),
               ("2023-01-04","GE","GEHC",3,D("68.41"),D("54.13")),
               ("2024-04-02","GE","GEV",4,D("140.53"),D("142.85")))
    bars = load_prices(ARCHIVE,dict.fromkeys(("EXC","GE"),"20160104"))
    results = {}
    for key in CASES:
        daily = original["cases"][key]["daily"]
        days = [r["day"] for r in daily]
        events = []
        for stamp,parent,child,ratio,parent_mark,child_mark in actions:
            before = daily[days.index(stamp)-1]
            units = before["positions"].get(parent,0)
            fraction = child_mark/(parent_mark*ratio+child_mark)
            weight = units*bars[parent][before["day"].replace("-","")].close/D(before["nav"])
            events.append(dict(day=stamp,parent=parent,child=child,ratio=f"1/{ratio}",
                               prev_day=before["day"],parent_weight=weight,
                               child_fraction=fraction,nav_stress=fraction*weight))
        results[key] = events
    def stressed(key,signs):
        growth = ONE+D(original["cases"][key]["metrics"]["2017-2025"]["cagr"])
        factor = ONE
        for event,sign in zip(results[key],signs,strict=True):
            factor *= ONE+sign*event["nav_stress"]
        return growth*factor**(ONE/9)-ONE
    paired = [stressed(CASES[0],signs)-stressed(CASES[1],signs)
              for signs in product((-1,0,1),repeat=len(actions))]
    return dict(by_case=results,paired_cagr_gap_stress=[min(paired),max(paired)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch",action="store_true")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    archived = PRIOR / "replay.json"
    if digest(archived) != PREVIOUS_SHA:
        raise ValueError("archived satellite replay mismatch")
    original = json.loads(archived.read_text(encoding="utf-8"))
    initial = PIT / "q1-2017/PROXY_2017Q1_CANDIDATE_AUDIT.csv"
    sic_file = PIT / "SEC_SIC_OBSERVATIONS.csv"
    eligibility = PIT / "CANDIDATE_ELIGIBILITY_AUDIT.csv"
    files = [initial,sic_file,ARCHIVE,*sorted(PRIOR.glob("CIK*.json")),
             *sorted(PRIOR.glob("identity-*.csv"))]
    for file in files:
        if digest(file) != original["input_sha256"][file.name]:
            raise ValueError(f"archived input mismatch: {file.name}")
    rows = read_csv(initial)
    sic_rows = sorted((r for r in read_csv(sic_file) if r["accepted_at_et"][:10] <= "2016-12-30"),
                      key=lambda r:r["accepted_at_et"])
    sics = {r["cik"]:r["sic"] for r in sic_rows}
    selection = cohort(initial,sic_file)
    raw_gate = {r["symbol"]: identity_gate(PRIOR/f"identity-{r['symbol']}.csv")
                for values in selection.values() for r in values}
    if raw_gate != original["gate"]:
        raise ValueError("starting raw-price gate mismatch")
    if {fund:[r["symbol"] for r in values if raw_gate[r["symbol"]]]
            for fund,values in selection.items()} != original["pool"]:
        raise ValueError("fixed cohort mismatch")
    r_by_symbol = {r["symbol"]:financial_records(PRIOR/f"CIK{r['issuer_cik']}.json")
                   for values in selection.values() for r in values}
    totals = {}
    fiscal_rows = {}
    for fund in SECTORS:
        by_year = {}
        per_symbol = {}
        for s in original["pool"][fund]:
            obs = []
            for stamp,data in original["asof"].items():
                d = date.fromisoformat(stamp)
                row = diagnostics(r_by_symbol[s],d)
                if plain(row["baseline"]) != data[s]:
                    raise ValueError(f"archived statement mismatch for {s} {d}")
                row["day"] = stamp
                obs.append(row)
                by_year.setdefault(d.year,[]).append(row)
            fiscal_rows[s] = obs
            per_symbol[s] = summarize(obs)
        totals[fund] = dict(per_year={y:summarize(v) for y,v in by_year.items()},per_symbol=per_symbol,
                           all=summarize([r for v in by_year.values() for r in v]))
    groups = samples(read_csv(eligibility))
    if args.fetch:
        collect({cik for group in groups.values() for cik in list(group)[:3]})
    receipts = json.loads((OUT/"sec-receipts.json").read_text(encoding="utf-8"))
    slices = historical_slices(groups,original,receipts)
    events = action_exposure(original)
    summary = dict(disclosed_all_funds=len(rows), nine_name_raw_start_gate=raw_gate, initial={fund:baseline_gate(
        [r for r in rows if r["fund"] == fund],sics,fund) for fund in SECTORS}, financial=totals,
        issuer_quarters=fiscal_rows,slices=slices,sec_receipts=receipts,
        actions=events,reference_cases={key:original["cases"][key]["metrics"] for key in
            (*CASES,"liquidity/hold/10","QQQ/hold/10",*(f"{k}/without_spinoffs" for k in CASES),
             *(f"{k}/without_nvda" for k in CASES))},
        input_sha256={p.name:digest(p) for p in (*files,eligibility,archived)})
    (OUT/"audit.json").write_text(json.dumps(summary,default=str,indent=2),encoding="utf-8")
    print(f"{sum(len(rows) for rows in fiscal_rows.values())} issuer quarters; {len(slices)} date-industry samples")


if __name__ == "__main__":
    main()
