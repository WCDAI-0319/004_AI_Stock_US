"""Rebuild two dated, disclosed ETF cohorts and apply the unchanged M ranking."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import date, timedelta
from decimal import Decimal as D
import hashlib
from itertools import chain
import json
from pathlib import Path
import re
from time import sleep
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile

from CODE.gim_satellite_inputs import HISTORY, SECTORS, financial_records, select_financial, top_quality
from tools.audit_m_satellite_pool import read_csv
from tools.audit_pit_industry import PILOTS, VENUES, insider_rows, issuer_candidates
from tools.evaluate_watchlist_timing import LOCAL, ROOT, load_prices
from tools.replay_fubon_buying_power import PREVIOUS_SHA
from tools.replay_gim_events import digest
from tools.replay_sector_q1_2017 import issuer_name

TASK = "us-m-historical-universe-quality-migration-20261108"
RESULTS = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
PIT = Path(HISTORY)
PRIOR = LOCAL / "us-gim-satellite-defense-matched-20261108"
AUDIT = LOCAL / "us-m-satellite-pool-bias-scale-audit-20261108"
DIRECTORY = LOCAL / "us-pit-universe-gap-reconciliation-20261107/historical-directory-snapshots.csv"
ARCHIVE = LOCAL / "us-stooq-browser-acquisition-20261107/d_us_txt.zip"
DAYS = ("2020-01-30", "2025-11-28")
COUNTS = ((68, 69, 28), (68, 79, 31))
EXIT_CASES = {"ACIA": "2021-03-01", "AJRD": "2023-07-28", "AGR": "2024-12-23"}


def normalized(name):
    name = re.sub(r"/(?:THE|DE|NY|MD|TX|NV|IL)\s*$", "", name, flags=re.I)
    name = re.sub(r"^THE\s+", "", name, flags=re.I)
    name = re.sub(r"\bClass\s+[A-Z]\b", "", name, flags=re.I)
    # Retain the full issuer stem while ignoring punctuation and spacing.
    return re.sub(r"[^A-Z0-9]", "", issuer_name(name))


def holdings():
    lines = (RESULTS/"HOLDINGS.txt").read_text(encoding="utf-8-sig").splitlines()
    pairs = {}
    for (day, fund), count, header, line in zip(
        ((day,fund) for day in DAYS for fund in SECTORS),
        chain.from_iterable(COUNTS), lines[::2], lines[1::2], strict=True,
    ):
        names = line.split("|")
        if header != f"{day} {fund}" or len(names) != count or len(set(names)) != count:
            raise ValueError(f"holding count or ordering mismatch: {header}")
        pairs[day,fund] = names
    return pairs


def identities(day, names, directory, audits, sic_rows, override):
    stamp = day.replace("-","")
    decision = date.fromisoformat(day)
    quarters = PILOTS[stamp][0]
    paths = [PIT/f"{q}_form345.zip" for q in quarters]
    candidates = issuer_candidates(chain.from_iterable(insider_rows(p) for p in paths), decision)
    eligible = {t for t,r in directory.items() if r["class"] == "COMMON_OR_ORDINARY"
                and r["market"] in VENUES and r["authenticity"] == "P" and r["etp_flag"] == "N"
                and r["pre_system_trading_action"] == "T" and not r["halt_reason"].strip()}
    by_cik = defaultdict(set)
    named = defaultdict(set)
    valid = {}
    for t in eligible:
        options = candidates.get(t,{})
        if len(options) == 1:
            cik, detail = next(iter(options.items()))
            by_cik[cik].add(t)
            named[normalized(detail["issuer"])].add(t)
            valid[t] = detail
    for r in sic_rows:
        if r["accepted_at_et"][:10] >= day or not by_cik.get(r["cik"]):
            continue
        named[normalized(r["company_name"])].update(by_cik[r["cik"]])

    def info(t):
        r = valid.get(t)
        a = audits.get(t,{})
        if r is None:
            return None
        if a.get("issuer_cik_candidate") != r["cik"] or str(r["filed"]) >= day:
            raise ValueError(f"historical identity inputs disagree for {day}/{t}")
        return dict(ticker=t,cik=r["cik"],issuer=r["issuer"],issuer_filed=str(r["filed"]),
                    accession=r["accession"],venue=directory[t]["market"],sic=a.get("sic_observed"),
                    sic_accepted_et=a.get("sic_accepted_et"),sic_accession=a.get("sic_source_accession"))

    output = {}
    for name in names:
        matches = sorted(named[normalized(name)])
        spec = override.get(f"{day}|{name}")
        target = spec["ticker"] if spec else matches[0] if len(matches)==1 else None
        row = info(target)
        if spec and "filed" in spec:
            if target not in eligible or spec["filed"] >= day or (row and row["cik"] != spec["cik"]):
                raise ValueError(f"invalid dated filing override: {day}/{name}")
            history = [r for r in sic_rows if r["cik"] == spec["cik"]
                       and r["accepted_at_et"][:10] < day
                       and date.fromisoformat(r["accepted_at_et"][:10]) >= decision-timedelta(days=370)]
            sic = max(history,key=lambda r:r["accepted_at_et"],default={})
            if spec.get("sic"):
                if spec["sic_accepted_et"][:10] >= day:
                    raise ValueError(f"future SIC override: {day}/{name}")
                sic = dict(sic=spec["sic"],accepted_at_et=spec["sic_accepted_et"],accession=spec["accession"])
            row = dict(ticker=target,cik=spec["cik"],issuer=name,issuer_filed=spec["filed"],
                       accession=spec["accession"],venue=directory[target]["market"],sic=sic.get("sic"),
                       sic_accepted_et=sic.get("accepted_at_et"),sic_accession=sic.get("accession"))
        if spec and (not row or row["cik"] != spec["cik"]):
            raise ValueError(f"unverified override: {day}/{name}")
        if spec:
            row = dict(**row,alias_source=spec["source"],alias_sic_source=spec.get("sic_source"))
        output[name] = dict(name=name,identity=row,
                            mapping="DATED_ALIAS" if spec else "UNIQUE_NAME" if row else
                            "AMBIGUOUS" if matches else "UNKNOWN", aliases=matches)
    details = {t:info(t) for t in valid}
    details.update({x["identity"]["ticker"]:x["identity"] for x in output.values() if x["identity"]})
    return output, details


def api_slice(cik):
    path = WORK / f"CIK{cik}.json"
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    try:
        req = Request(url,headers={"User-Agent":"004 historical market data research/1.0","Accept":"application/json"})
        with urlopen(req,timeout=18) as response:
            raw = response.read()
        obj = json.loads(raw)
        if int(obj["cik"]) != int(cik):
            raise ValueError(f"CIK mismatch: {cik}")
        for taxonomy in obj["facts"].values():
            for fact in taxonomy.values():
                for unit,values in fact["units"].items():
                    fact["units"][unit] = [r for r in values if r.get("filed","") < "2026-01-01"
                                           and r.get("end","") < "2026-01-01"]
        path.write_text(json.dumps(obj,separators=(",",":")),encoding="utf-8")
        return cik, dict(url=url,status="HTTP_200",raw_sha256=hashlib.sha256(raw).hexdigest(),
                         local_sha256=digest(path),bytes=len(raw))
    except (URLError,TimeoutError) as e:
        return cik,dict(url=url,status=str(e))


def fund_scope(fund, info):
    if fund != "XLK":
        return True
    return None if not info or not info["sic"] else info["sic"] == "3674"


def get_records(ciks, fetch):
    receipts_path = WORK/"sec-receipts.json"
    receipts = json.loads(receipts_path.read_text(encoding="utf-8")) if receipts_path.exists() else {}
    # Reuse prior dated data without changing the prior artifact.
    audit_receipts = json.loads((AUDIT/"sec-receipts.json").read_text(encoding="utf-8"))
    old = json.loads((PRIOR/"replay.json").read_text(encoding="utf-8"))["input_sha256"]
    for cik in sorted(ciks):
        key = f"CIK{cik}.json"
        if key in old:
            receipts[cik]=dict(status="ARCHIVED",local_sha256=old[key],directory=PRIOR.name)
        elif cik in audit_receipts and audit_receipts[cik].get("sealed_slice_sha256"):
            receipts[cik]=dict(status="ARCHIVED",local_sha256=audit_receipts[cik]["sealed_slice_sha256"],
                               directory=AUDIT.name)
    if fetch:
        with ThreadPoolExecutor(max_workers=4) as pool:
            pending = []
            for cik in sorted(ciks-set(receipts)):
                pending.append(pool.submit(api_slice,cik))
                sleep(.26)
            for future in pending:
                cik, receipt = future.result()
                receipts[cik] = receipt
        receipts = dict(sorted(receipts.items()))
        receipts_path.write_text(json.dumps(receipts,indent=2),encoding="utf-8")
    records = {}
    for cik,r in receipts.items():
        if cik in ciks and r.get("local_sha256"):
            path = LOCAL/r.get("directory",TASK)/f"CIK{cik}.json"
            if digest(path) != r["local_sha256"]:
                raise ValueError(f"source digest mismatch: {cik}")
            records[cik] = financial_records(path)
    return records, receipts
def prepare():
    baseline = PRIOR/"replay.json"
    if digest(baseline) != PREVIOUS_SHA:
        raise ValueError("archived baseline mismatch")
    old = json.loads(baseline.read_text(encoding="utf-8"))
    hs = holdings()
    audited = read_csv(PIT/"CANDIDATE_ELIGIBILITY_AUDIT.csv")
    sic_rows = read_csv(PIT/"SEC_SIC_OBSERVATIONS.csv")
    source = read_csv(DIRECTORY)
    aliases_path = RESULTS/"ALIASES.json"
    override = json.loads(aliases_path.read_text(encoding="utf-8")) if aliases_path.exists() else {}
    resolved, tickers = {}, {}
    for day in DAYS:
        sec = {r["ticker_asof"]:r for r in audited if r["research_asof"]==day}
        market = {r["symbol"]:r for r in source if r["date"]==day.replace("-","")
                  and r["source"]=="NASDAQ_ITCH_OPENING_DIRECTORY"}
        resolved[day],tickers[day] = identities(day,set(chain.from_iterable(hs[day,s] for s in SECTORS)),
                                              market,sec,sic_rows,override)
    return hs,old,resolved,tickers


def ciks_needed(hs,old,resolved,tickers):
    ciks = set()
    for day in DAYS:
        for fund in SECTORS:
            for name in hs[day,fund]:
                r=resolved[day][name]["identity"]
                if r and fund_scope(fund,r) is not False:
                    ciks.add(r["cik"])
            for t in (*old["pool"][fund],*EXIT_CASES):
                r=tickers[day].get(t)
                if r:
                    ciks.add(r["cik"])
    return ciks
def price_observations(symbols, ticker_changes):
    with ZipFile(ARCHIVE) as z:
        names = Counter(Path(name).name.lower() for name in z.namelist())
    prices = {}
    errors = {}
    for symbol in sorted(set(symbols)|{"SPY"}):
        if names[f"{symbol.lower()}.us.txt"] != 1:
            errors[symbol] = "NO_UNIQUE_ARCHIVE_MEMBER"
            continue
        try:
            prices.update(load_prices(ARCHIVE,{symbol:"20160104"}))
        except ValueError as e:
            errors[symbol] = str(e)
    sessions = sorted(prices["SPY"])
    out = {}
    for day in DAYS:
        i = bisect_left(sessions,day.replace("-",""))
        window = sessions[i-20:i]
        if sessions[i] != day.replace("-",""):
            raise ValueError("research date is not a session")
        out[day] = {}
        for symbol in symbols:
            reused = day == DAYS[0] and symbol in ticker_changes
            bars = {} if reused else prices.get(symbol,{})
            n = sum(d in bars for d in window)
            out[day][symbol] = dict(sessions=n,cutoff=window[-1],first_session=window[0],
                missing_reason=("HISTORICAL_TICKER_CIK_CHANGED" if reused else
                                errors.get(symbol,"INCOMPLETE_20_SESSION_WINDOW")) if n!=20 else None,
                adjusted_close=bars[window[-1]].close if window[-1] in bars else None,
                turnover_proxy=None if n!=20 else sum(bars[d].close*bars[d].volume for d in window)/20,
                raw_20_day_verified=False)
    return out


def rank(rows, min_price=D(5), min_turnover=D(10_000_000), added=(), removed=None):
    liquid = {}
    for row in rows:
        identity, quote = row["identity"],row["quote"]
        if not identity or row["sector_scope"] is not True:
            continue
        symbol = identity["ticker"]
        if symbol == removed:
            continue
        if symbol in added or (quote and quote["sessions"]==20 and quote["adjusted_close"]>=min_price
                               and quote["turnover_proxy"]>=min_turnover):
            liquid[symbol] = row
    facts = {s:r["financial"] for s,r in liquid.items()}
    eligible = {s:r for s,r in facts.items() if r and r["status"]=="ELIGIBLE"}
    scores = {}
    for s, values in eligible.items():
        scores[s] = sum(1+sum(other[k]<values[k] for other in eligible.values()) for k in ("growth","margin"))
    ranking = sorted(scores,key=lambda s:(-scores[s],s))
    winner = ranking[0] if ranking else None
    if top_quality(facts,False) != winner:
        raise ValueError("rank implementation diverged from fixed M")
    return dict(winner=winner,scores=scores,ranking=ranking,eligible_price=sorted(liquid),
                equal_weight_names=sorted(liquid),
                turnover_order=sorted((s for s in liquid if liquid[s]["quote"]["turnover_proxy"] is not None),
                                      key=lambda s:(-liquid[s]["quote"]["turnover_proxy"],s)))


def grade_rows(day, fund, members, prices, records):
    output = []
    for member in members:
        identity = member["identity"]
        scope = fund_scope(fund,identity) if member.get("pool")!="ORIGINAL_STATIC_NINE" else True
        quote = prices.get(identity["ticker"]) if identity else None
        facts = select_financial(records[identity["cik"]],date.fromisoformat(day)) if (
            identity and identity["cik"] in records and scope is not False) else None
        gaps = []
        if identity is None:
            gaps.append("IDENTITY_UNRESOLVED")
        if scope is False:
            gaps.append("OUTSIDE_ORIGINAL_SIC_3674")
        if scope is None:
            gaps.append("SIC_OR_IDENTITY_UNKNOWN")
        if identity and scope is not False:
            if not quote or quote["sessions"]!=20:
                gaps.append("QUOTE20_MISSING")
            elif quote["adjusted_close"] < 5 or quote["turnover_proxy"] < 10_000_000:
                gaps.append("PRICE_OR_TURNOVER_PROXY_THRESHOLD")
            if not facts or facts["status"]!="ELIGIBLE":
                gaps.append(facts["status"] if facts else "FINANCIAL_UNKNOWN")
        output.append(dict(**member,sector_scope=scope,quote=quote,financial=facts,gaps=gaps))
    return output


def fund_results(rows,fund):
    main = rank(rows)
    candidates = [r for r in rows if r["sector_scope"] is not False]
    observed = [r for r in candidates if r["sector_scope"] is True and r["quote"] and r["quote"]["sessions"]==20
                and r["financial"] and r["financial"]["status"] in {"ELIGIBLE","NONPOSITIVE_FCF"}]
    unknown = [r for r in candidates if r not in observed]
    known_financial_missing_quote = [
        r["identity"]["ticker"] for r in candidates if r["identity"] and r["sector_scope"] is True
        and r["financial"] and r["financial"]["status"]=="ELIGIBLE"
        and (not r["quote"] or r["quote"]["sessions"]!=20)]
    checks = {s:rank(rows,added=(s,))["winner"] or fund for s in known_financial_missing_quote}
    current = main["winner"] or fund
    return dict(rows=rows,disclosed=len(rows),identity=sum(r["identity"] is not None for r in rows),
                candidate_denominator=len(candidates),
                scope_identified=sum(r["identity"] is not None and r["sector_scope"] is True for r in candidates),
                observed=len(observed),raw_observed=0,
                missing=[dict(name=r["name"],gaps=r["gaps"]) for r in unknown],
                base=main,quality_pick=current,
                quote_gap_assumed_pass=checks,
                quote_gap_all_assumed_pass=rank(rows,added=known_financial_missing_quote)["winner"] or fund,
                quote_gap_flip=[s for s,pick in checks.items() if pick!=current],
                low_turnover_pick=rank(rows,min_turnover=D(5_000_000))["winner"] or fund,
                high_turnover_pick=rank(rows,min_turnover=D(20_000_000))["winner"] or fund,
                without_top_pick=rank(rows,removed=main["winner"])["winner"] or fund,
                identity_gate_90=sum(r["identity"] is not None for r in rows)*10>=len(rows)*9,
                proxy_gate_80=len(observed)*5>=len(candidates)*4,
                raw_gate_80=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch",action="store_true")
    args = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    hs,old,resolved,tickers = prepare()
    ciks = ciks_needed(hs,old,resolved,tickers)
    records,receipts = get_records(ciks,args.fetch)
    symbols = {r["identity"]["ticker"] for group in resolved.values() for r in group.values() if r["identity"]}
    symbols.update(chain.from_iterable(old["pool"].values()))
    symbols.update(EXIT_CASES)
    changed = {s for s in symbols if all(s in tickers[day] for day in DAYS)
               and len({tickers[day][s]["cik"] for day in DAYS})>1}
    quotes = price_observations(symbols,changed)
    results = {}
    for day in DAYS:
        funds = {}
        for fund in SECTORS:
            static = [dict(name=t,identity=tickers[day].get(t),mapping="ORIGINAL_FIXED_SYMBOL",
                           aliases=[],pool="ORIGINAL_STATIC_NINE") for t in old["pool"][fund]]
            dynamic = [resolved[day][name] for name in hs[day,fund]]
            f = funds[fund] = {
                "static":fund_results(grade_rows(day,fund,static,quotes[day],records),fund),
                "dynamic":fund_results(grade_rows(day,fund,dynamic,quotes[day],records),fund)}
            d,s = f["dynamic"],f["static"]
            f["comparison"] = dict(
                original_static_liquidity_leader=old["pool"][fund][0],
                same_day_static_liquidity_leader=next(iter(s["base"]["turnover_order"]),fund),
                same_day_dynamic_liquidity_leader=next(iter(d["base"]["turnover_order"]),fund),
                same_m_replacement=s["quality_pick"]!=d["quality_pick"],
                eligible_rank_overlap=sorted(set(s["base"]["ranking"])&set(d["base"]["ranking"])),
                rank_entrants=sorted(set(d["base"]["ranking"])-set(s["base"]["ranking"])),
                rank_exits=sorted(set(s["base"]["ranking"])-set(d["base"]["ranking"])),
                quality_satellite_weight="0.10",
                equal_dynamic_each_weight=str(D(".1")/len(d["base"]["equal_weight_names"])) if d["base"]["equal_weight_names"] else None)
        results[day] = funds
    exits = {}
    for ticker,event in EXIT_CASES.items():
        rows = []
        for day in DAYS:
            info = tickers[day].get(ticker)
            if info:
                report = grade_rows(day,"XLI",[dict(name=ticker,identity=info)],quotes[day],records)[0]
                report["filing_membership"] = [
                    fund for fund in SECTORS for name in hs[day,fund]
                    if (resolved[day][name]["identity"] or {}).get("ticker")==ticker]
            else:
                report = dict(name=ticker,identity=None,filing_membership=[],gaps=["NO_HISTORICAL_DIRECTORY_CIK"])
            rows.append(dict(day=day,**report))
        exits[ticker] = dict(exit_date=event,observations=rows)
    paths = [DIRECTORY, ARCHIVE, PRIOR/"replay.json", RESULTS/"HOLDINGS.txt",
             PIT/"SEC_SIC_OBSERVATIONS.csv",PIT/"CANDIDATE_ELIGIBILITY_AUDIT.csv",
             *(PIT/f"{q}_form345.zip" for day in DAYS for q in PILOTS[day.replace("-","")][0])]
    alias = RESULTS/"ALIASES.json"
    if alias.exists():
        paths.append(alias)
    output = dict(dates=results,delisting_controls=exits,issuer_inputs=len(ciks),
                  issuer_records=len(records),sources={p.name:digest(p) for p in paths},
                  sec_receipts=receipts,ticker_cik_changes=sorted(changed),core_weight="0.70",core="SPY")
    (WORK/"migration.json").write_text(json.dumps(output,default=str,sort_keys=True,separators=(",",":")),encoding="utf-8")
    print(f"{sum(len(x) for x in hs.values())} reported positions; {len(records)}/{len(ciks)} issuer inputs")


if __name__=="__main__":
    main()
