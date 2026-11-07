"""Replay the 2017-Q1 Select Sector SPDR proxy with information available in 2016."""
import argparse
import csv
import io
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from itertools import chain
from pathlib import Path
from statistics import fmean, median
from zipfile import ZipFile

from CODE.build_sec_sic_asof import parse_accepted
from tools.audit_pit_industry import LOCAL, insider_rows, issuer_candidates, sha, write_csv
from tools.reconcile_us_universe import archived_nasdaq_directory, cta_consolidated

CUTOFF = date(2016, 12, 30)
CUTOFF_CLOSE = parse_accepted('2016-12-30 16:00:00')
DECISION = date(2017, 1, 3)
QUOTAS = (10, 8, 6, 4, 2)
REVENUE = ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues",
           "SalesRevenueNet", "SalesRevenueGoodsNet", "SalesRevenueServicesNet")
INCOME = ("NetIncomeLoss", "ProfitLoss")


def issuer_name(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().upper()
    value = re.sub(r"\([A-Z]\)|\bCLASS [A-Z]\b|\bREIT\b", " ", value)
    value = re.sub(r"[^A-Z0-9 &]", "", value).replace("&", " AND ")
    words = value.split()
    while words and words[-1] in {"INC", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "PLC", "NV", "DE", "MD"}:
        words.pop()
    return " ".join(words)


def usable_name_links(paths):
    # A Form 345 filing date alone cannot prove it was public by 16:00 ET.
    ticker_links = issuer_candidates(chain.from_iterable(insider_rows(path) for path in paths), CUTOFF)
    names = defaultdict(dict)
    for symbol, options in ticker_links.items():
        for cik, item in options.items():
            names[issuer_name(item["issuer"])][(symbol, cik)] = item
    return names, ticker_links


def xbrl_rows(archive, name):
    with archive.open(name) as stream:
        yield from csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig", newline=""), delimiter="\t")


def quarterly_fundamentals(path, ciks):
    """Match same-filing quarterly USD figures by US GAAP tag and date."""
    facts = defaultdict(lambda: defaultdict(set))
    current, prior = "20160930", "20150930"
    with ZipFile(path) as archive:
        filers = {r["adsh"]: r for r in xbrl_rows(archive, "sub.txt")
                  if r["cik"].zfill(10) in ciks and r["form"] in {"10-Q", "10-Q/A"}
                  and r["period"] == current
                  and parse_accepted(r["accepted"]) <= CUTOFF_CLOSE}
        for row in xbrl_rows(archive, "num.txt"):
            if (row["adsh"] in filers and row["tag"] in (*REVENUE, *INCOME)
                    and row["ddate"] in (current, prior) and row["qtrs"] == "1"
                    and row["uom"] == "USD" and row["version"].startswith("us-gaap/")
                    and not row["coreg"] and not row["segments"] and row["value"]):
                value = float(row["value"])
                if math.isfinite(value):
                    facts[row["adsh"]][(row["tag"], row["ddate"])].add(value)
    result = {}
    for accession, form in sorted(filers.items(), key=lambda item: (parse_accepted(item[1]["accepted"]), item[0])):
        values = facts.get(accession, {})
        growth = profit = None
        for tag in REVENUE:
            now, then = values.get((tag, current), ()), values.get((tag, prior), ())
            if len(now) == len(then) == 1 and next(iter(then)) > 0 and next(iter(now)) >= 0:
                growth = next(iter(now)) / next(iter(then)) - 1
                break
        for tag in INCOME:
            now = values.get((tag, current), ())
            if len(now) == 1:
                profit = next(iter(now))
                break
        result[form["cik"].zfill(10)] = (growth, profit, form["accepted"], accession)
    return result


def price_rows(path, symbols):
    prices = {}
    with ZipFile(path) as archive:
        members = defaultdict(list)
        for name in archive.namelist():
            if name.endswith(".us.txt"):
                members[Path(name).name[:-7].upper()].append(name)
        for symbol in symbols:
            paths = members.get(symbol, ())
            if len(paths) != 1:
                continue
            rows = {}
            with archive.open(paths[0]) as stream:
                next(stream)
                for line in stream:
                    ticker, period, stamp, rest = line.split(b",", 3)
                    if not b"20160101" <= stamp <= b"20161230":
                        continue
                    _, op, hi, lo, close, volume, _ = rest.split(b",")
                    opening, high, low, closing, vol = map(float, (op, hi, lo, close, volume))
                    day = stamp.decode()
                    if (ticker != f"{symbol}.US".encode() or period != b"D" or day in rows
                            or not all(math.isfinite(v) for v in (opening, high, low, closing, vol))
                            or not 0 < low <= min(opening, closing) <= max(opening, closing) <= high
                            or vol <= 0):
                        continue
                    rows[day] = closing, vol
            prices[symbol] = rows
    return prices


def price_signals(rows, sessions):
    if not all(day in rows for day in sessions):
        return None
    last = rows[sessions[-1]][0]
    six = last / rows["20160630"][0] - 1
    twelve = last / rows[sessions[0]][0] - 1
    ma200 = fmean(rows[day][0] for day in sessions[-200:])
    adv20 = fmean(rows[day][0] * rows[day][1] for day in sessions[-20:])
    return (six + twelve) / 2, last > ma200, adv20, last


def load_holdings(path):
    pairs = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        fund, *holdings = line.split("|")
        if fund in pairs or fund == "XLFS" or len(holdings) != len(set(holdings)):
            raise ValueError(f"duplicate or invalid fund positions for {fund}")
        pairs[fund] = holdings
    if len(pairs) != 10 or sum(map(len, pairs.values())) != 503:
        raise ValueError("holding transcription does not match the verified ten-fund schedule")
    return pairs


def map_members(holdings, names, links, cta, nasdaq):
    rows = []
    for fund, members in holdings.items():
        for name in members:
            row = {"fund": fund, "filing_holding_name": name, "symbol": "", "issuer_cik": "",
                   "identity_status": "UNKNOWN", "filing_date": "", "accession": ""}
            candidates = list(names.get(issuer_name(name), {}).values())
            if len(candidates) != 1:
                row["identity_status"] = "AMBIGUOUS_OR_UNMATCHED_NAME"
            else:
                match = candidates[0]
                symbol = match["symbol"]
                descriptor = nasdaq.get(symbol, {})
                cta_positive = cta.get(symbol, {}).get("volume", 0) > 0
                nasdaq_common = descriptor.get("directory_class") == "COMMON_OR_ORDINARY_NAME_PROXY"
                share_class = re.search(r"\bClass ([A-Z])\b", name)
                nasdaq_same_class = share_class and re.search(
                    r"\bClass " + share_class[1] + r"\b", descriptor.get("issuer_name", ""), re.I)
                if len(links[symbol]) != 1:
                    row["identity_status"] = "AMBIGUOUS_TICKER_CIK"
                elif share_class and not nasdaq_same_class:
                    row["identity_status"] = "SHARE_CLASS_NOT_CONFIRMED"
                elif cta_positive or nasdaq_common:
                    row.update(symbol=symbol, issuer_cik=match["cik"], filing_date=match["filed"],
                               accession=match["accession"], identity_status=(
                                   "CTA_PRE_CUTOFF_POSITIVE" if cta_positive else "NASDAQ_OCT_DIRECTORY_PROXY"))
                else:
                    row["identity_status"] = "NO_PRE_CUTOFF_MARKET_EVIDENCE"
            rows.append(row)
    return rows


def percentile(values, key):
    order = sorted(row[key] for row in values)
    return {row["fund"]: sum((value < row[key]) + (value == row[key]) * .5 for value in order) / len(order)
            for row in values}


def score_industries(industries, weights, minimum=0.50):
    ranked = [dict(row) for row in industries
              if row["relative_strength"] is not None and row["breadth_coverage"] >= minimum
              and ("median_revenue_yoy" not in weights or row["fundamental_coverage"] >= minimum)]
    for key, weight in weights.items():
        for row in ranked:
            row.setdefault("score", 0.0)
        if ranked:
            pct = percentile(ranked, key)
            for row in ranked:
                row["score"] += weight * pct[row["fund"]]
    return sorted(ranked, key=lambda row: (-row["score"], row["fund"]))


def allocate_slots(selected, by_fund, prices, sessions, cta, market_signal):
    slots = []
    for rank, (industry, quota) in enumerate(zip(selected[:5], QUOTAS), 1):
        fund = industry["fund"]
        candidates = [(row["relative_strength"], row["symbol"], row["issuer_cik"], "COMMON_STOCK")
                      for row in by_fund[fund] if row["eligibility"] == "PROXY_ELIGIBLE"]
        etf = price_signals(prices[fund], sessions)
        quote = cta.get(fund, {})
        if etf and quote.get("volume", 0) > 0 and float(quote["last"]) >= 5 and etf[2] >= 10_000_000:
            candidates.append((etf[0] - market_signal, fund, f"FUND:{fund}", "ETF"))
        order = sorted(candidates, key=lambda row: (-row[0], row[1]))
        for index in range(quota):
            value, symbol, issuer, kind = order[index] if index < len(order) else (None, "", "", "")
            slots.append({"decision_date": DECISION, "price_end_date": CUTOFF,
                          "category_rank": rank, "fund_proxy": fund, "quota": quota, "slot": index + 1,
                          "symbol": symbol, "issuer": issuer, "security_type": kind,
                          "relative_strength": value, "status": "PROXY_ONLY" if symbol else "VACANT"})
    return slots


def run(source, fsd, stooq, out):
    forms = [source / f"{quarter}_form345.zip" for quarter in ("2016q3", "2016q4", "2017q1")]
    prior_cta = source / "cta-eod-20161230.csv"
    old_nasdaq = source / "nasdaq-wayback-20161030140644.txt"
    fund_file = source / "sector-fund-holdings.txt"
    cta = cta_consolidated(prior_cta)
    nasdaq = archived_nasdaq_directory(old_nasdaq, "20161028")
    funds = load_holdings(fund_file)
    names, links = usable_name_links(forms)
    rows = map_members(funds, names, links, cta, nasdaq)
    prices = price_rows(stooq, {"SPY", *funds, *(row["symbol"] for row in rows if row["symbol"])})
    sessions = sorted(prices["SPY"])
    if len(sessions) != 252 or sessions[0] != "20160104" or sessions[-1] != "20161230":
        raise ValueError("2016 Stooq calendar does not match the warm-up")
    market_signal = price_signals(prices["SPY"], sessions)[0]
    fundamental = quarterly_fundamentals(fsd, {row["issuer_cik"] for row in rows if row["issuer_cik"]})
    repeated = Counter(row["issuer_cik"] for row in rows if row["issuer_cik"])
    by_fund = defaultdict(list)
    for row in rows:
        symbol, cik = row["symbol"], row["issuer_cik"]
        metrics = price_signals(prices.get(symbol, {}), sessions)
        growth, earnings, accepted, accession = fundamental.get(cik, (None, None, "", ""))
        turnover = metrics[2] if metrics else None
        raw = cta.get(symbol, {}).get("last", "")
        last_price = float(raw) if raw else metrics[3] if metrics else None
        if not symbol:
            eligibility = row["identity_status"]
        elif repeated[cik] > 1:
            eligibility = "ISSUER_MULTIPLE_HOLDINGS"
        elif not metrics:
            eligibility = "INCOMPLETE_2016_PRICE"
        elif last_price < 5 or turnover < 10_000_000:
            eligibility = "PRICE_OR_TURNOVER_PROXY_THRESHOLD"
        elif growth is None or earnings is None or earnings <= 0:
            eligibility = "MISSING_COMPARABLE_GROWTH_OR_NONPOSITIVE_NET_INCOME"
        else:
            eligibility = "PROXY_ELIGIBLE"
        row.update(relative_strength=(metrics[0] - market_signal if metrics else None),
                   above_ma200=(metrics[1] if metrics else None), turnover20_proxy=turnover,
                   price_gate_source=("CTA_RAW_LAST" if raw else "STOOQ_ADJUSTED_PROXY" if metrics else ""),
                   revenue_yoy=growth, positive_net_income=(earnings > 0 if earnings is not None else None),
                   financial_accepted_et=accepted, financial_accession=accession, eligibility=eligibility)
        by_fund[row["fund"]].append(row)

    industries = []
    for fund, members in sorted(by_fund.items()):
        fund_prices = price_signals(prices.get(fund, {}), sessions)
        # Never count the same issuer twice in the industry aggregates.
        unique = [row for row in members if row["issuer_cik"] and repeated[row["issuer_cik"]] == 1]
        price = [row["above_ma200"] for row in unique if row["above_ma200"] is not None]
        growth = [row["revenue_yoy"] for row in unique if row["revenue_yoy"] is not None]
        industries.append({
            "fund": fund, "holdings": len(members), "unique_class_proxy_issuers": len(unique),
            "price_breadth_rows": len(price), "financial_growth_rows": len(growth),
            "breadth_coverage": len(price) / len(members), "fundamental_coverage": len(growth) / len(members),
            "relative_strength": fund_prices[0] - market_signal if fund_prices else None,
            "median_revenue_yoy": median(growth) if growth else None,
            "breadth": fmean(price) if price else None,
        })
    main = score_industries(industries, {"relative_strength": .40, "median_revenue_yoy": .35, "breadth": .25})
    alternative = score_industries(industries, {"relative_strength": .65, "breadth": .35})
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "PROXY_2017Q1_CANDIDATE_AUDIT.csv", rows)
    write_csv(out / "PROXY_2017Q1_CATEGORY_COVERAGE.csv", industries)
    if len(main) < 5:
        main = []
    selected = main or (alternative if len(alternative) >= 5 else [])
    slots = allocate_slots(selected, by_fund, prices, sessions, cta, market_signal)
    alternative_slots = allocate_slots(alternative if len(alternative) >= 5 else [],
                                       by_fund, prices, sessions, cta, market_signal)
    products = ["PROXY_2017Q1_CANDIDATE_AUDIT.csv", "PROXY_2017Q1_CATEGORY_COVERAGE.csv"]
    for name, table in (("PROXY_2017Q1_SLOTS.csv", slots),
                        ("PROXY_2017Q1_PRICE_BREADTH_SLOTS.csv", alternative_slots)):
        if table:
            write_csv(out / name, table)
            products.append(name)
    summary = {
        "classification": "DATED_LARGE_CAP_SECTOR_FUND_PROXY_ONLY",
        "price_end": CUTOFF.isoformat(), "holdings_date": "2016-09-30", "holdings_available": "2016-12-06 17:15:00 ET",
        "source_sha256": {path.name: sha(path) for path in (prior_cta, old_nasdaq, fund_file, fsd, stooq, *forms)},
        "cta_positive": sum(row["volume"] > 0 for row in cta.values()),
        "issuer_rows": len(rows), "issuer_status": dict(Counter(row["identity_status"] for row in rows)),
        "main_rank": main, "price_breadth_rank": alternative,
        "coverage_floor_comparison": {
            str(floor): [row["fund"] for row in score_industries(
                industries, {"relative_strength": .40, "median_revenue_yoy": .35, "breadth": .25}, floor)]
            for floor in (.40, .50, .60)
        },
        "slot_basis": ("40_35_25" if main else "65_35_PRICE_BREADTH") if slots else "NONE",
        "occupied_slots": sum(bool(row["symbol"]) for row in slots), "slot_capacity": len(slots),
        "outputs": {name: sha(out / name) for name in sorted(products)},
    }
    (out / "PROXY_2017Q1_MANIFEST.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: summary[key] for key in ("issuer_rows", "issuer_status", "slot_basis", "occupied_slots", "slot_capacity")}))
    print("main", [(row["fund"], round(row["score"], 3)) for row in main])
    print("alternative", [(row["fund"], round(row["score"], 3)) for row in alternative])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "sec_2016_q4", "stooq", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if any(not value.resolve().is_relative_to(LOCAL.resolve()) for value in vars(args).values()):
        parser.error("source and result paths must be within DATA/local")
    run(args.source, args.sec_2016_q4, args.stooq, args.output)


if __name__ == "__main__":
    main()
