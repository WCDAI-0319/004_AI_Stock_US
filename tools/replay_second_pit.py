"""Matched 2020-as-of frozen satellite and original-cohort proxy accounts."""
import argparse
import hashlib
from collections import Counter
from datetime import date, datetime
from decimal import Decimal as D
import json
from pathlib import Path
from zipfile import ZipFile

from CODE.gim_satellite_inputs import financial_records, select_financial, top_quality
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT, load_prices
from tools.replay_fubon_buying_power import BrokerExecution, bank_calendar
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, metrics, replay
from tools.replay_gim_timing import ARCHIVE, BROKER, PRIOR
from tools.replay_v3_batch import encode

TASK = "us-c1-second-pit-satellite-pool-m-crosscohort-20261109"
ASOF = date(2020, 1, 30)
START = date(2020, 1, 31)
END = date(2025, 12, 31)
SECTORS = ("XLK", "XLI", "XLU")
SLEEVE = D(".10")
MIGRATION = "us-m-historical-universe-quality-migration-20261108"
OLD = "us-v3-goal-driven-batch-research-20261109"
# Stop the historical ticker at the established event; never rank successor facts as the old security.
HISTORICAL_END = {name: date.fromisoformat(day) for name, day in {
    "ARNC": "2020-04-01", "FBHS": "2022-12-15", "INFO": "2022-02-28",
    "IR": "2020-03-02", "KSU": "2021-12-14", "NLSN": "2022-10-12",
    "RTN": "2020-04-03", "UTX": "2020-04-03", "MXIM": "2021-08-26", "XLNX": "2022-02-14",
}.items()}
RECEIPTS = {
    f"RESULTS/{MIGRATION}/SOURCES.json": "33b77a09eb3ed0167169faf5cd943aceb2efc39ee2c9cc512693ad144dd76edf",
    f"DATA/local/{MIGRATION}/migration.json": "65604408e3324e2e653e2ed25416492e9318b50d452978b90449358406a33943",
    "RESULTS/us-2020-xli-missing-ohlcv-exits-20261108/CTA_AUDIT.json": "09e5e2f93f8ce2e693b1720d87e4f3015c916d41001eec240449948174e0d531",
    "RESULTS/us-2020-xli-six-sec-m-comparables-20261109/AUDIT.json": "8790a400d57945943151ffef3db08d07f4c1dd24718c555ac3ca40866e7ad494",
    f"RESULTS/{OLD}/METRICS.json": "56cbf101328775ce6da9d327f4c04ccd58ddacd7497e20ffccfa74aae0268a3a",
}


def verified(relative):
    path = ROOT / relative
    if digest(path) != RECEIPTS[relative]:
        raise ValueError(f"Archived evidence hash changed: {relative}")
    return json.loads(path.read_bytes())


def quarter_dates(days):
    if not days or days[0] != START or days[-1] > END or list(days) != sorted(set(days)):
        raise ValueError("Invalid matched window")
    return [d for i, d in enumerate(days) if i == 0 or
            (d.year, (d.month - 1) // 3) != (days[i-1].year, (days[i-1].month - 1) // 3)]


def eligible_proxy(row, starting, prices, sessions):
    ticker = row["identity"]["ticker"]
    return (
        ticker in starting
        and row["quote"]["missing_reason"] != "HISTORICAL_TICKER_CIK_CHANGED"
        and set(prices.get(ticker, ())) == set(sessions)
    )


def make_weights(variant, pool, unavailable, facts):
    if variant in {"SPY", "QQQ"}:
        return {variant: ONE}, {}
    weights, diagnostics = {"SPY": D(".70")}, {}
    for sector, names in pool.items():
        if variant == "sector":
            weights[sector] = SLEEVE
        elif variant in {"equal", "equal_missing_etf"}:
            omitted = len(unavailable[sector]) if variant == "equal_missing_etf" else 0
            total = len(names) + omitted
            if not total or not names:
                weights[sector] = SLEEVE
                continue
            weight = SLEEVE / total
            weights.update(dict.fromkeys(names, weight))
            if omitted:
                weights[sector] = SLEEVE - weight * len(names)
            else:
                weights[names[-1]] = SLEEVE - weight * (len(names) - 1)
        elif variant == "liquidity":
            weights[names[0] if names else sector] = SLEEVE
        else:
            candidates = names + unavailable[sector] if variant == "quality_missing_price_etf" else names
            if variant == "quality_fcf_gap_etf" and any(
                not facts.get(t) or facts[t]["status"] not in {"ELIGIBLE", "NONPOSITIVE_FCF"} for t in names
            ):
                diagnostics[sector] = "UNOBSERVED_FCF"
                weights[sector] = SLEEVE
                continue
            winner = top_quality({t: facts.get(t) for t in candidates}, False)
            if winner and winner not in names:
                diagnostics[sector] = winner
            weights[winner if winner in names else sector] = SLEEVE
    if abs(sum(weights.values()) - ONE) > D("1e-25"):
        raise ValueError("Unexpected core/satellite budget")
    return weights, diagnostics


def initial_fact(row, repairs):
    value = repairs.get(row["identity"]["ticker"], row["financial"])
    if value is None:
        return None
    if value.get("filed", str(ASOF)) >= str(ASOF):
        raise ValueError("First choice must be observable before the cohort cutoff")
    if value["status"] != "ELIGIBLE":
        return value
    return {**value, "growth": D(value["growth"]), "margin": D(value["margin"])}


def observed_financial(ticker, records, day):
    if ticker in HISTORICAL_END and day >= HISTORICAL_END[ticker]:
        return None
    return select_financial(records.get(ticker, {}), day)


def prepare():
    local = verified(f"DATA/local/{MIGRATION}/migration.json")
    receipts = verified(f"RESULTS/{MIGRATION}/SOURCES.json")["companyfacts_receipts"]
    old = verified(f"RESULTS/{OLD}/METRICS.json")
    repairs = verified("RESULTS/us-2020-xli-six-sec-m-comparables-20261109/AUDIT.json")["six_repairs"]
    cta = verified("RESULTS/us-2020-xli-missing-ohlcv-exits-20261108/CTA_AUDIT.json")["symbols"]
    if digest(ARCHIVE) != old["archive_input_sha256"][ARCHIVE.name]:
        raise ValueError("Price archive differs from prior admitted proxy")
    initial = local["dates"][str(ASOF)]
    rows = {f: [r for r in initial[f]["dynamic"]["rows"] if r["sector_scope"] is True] for f in SECTORS}
    if {f: len(rows[f]) for f in SECTORS} != {"XLK": 14, "XLI": 69, "XLU": 28}:
        raise ValueError("Unexpected complete historical cohort")
    by_ticker = {r["identity"]["ticker"]: r for group in rows.values() for r in group}
    if len(by_ticker) != 111:
        raise ValueError("Ambiguous historical ticker")
    starting = {f: set(initial[f]["dynamic"]["base"]["eligible_price"]) for f in SECTORS}
    for symbol, record in cta.items():
        if (by_ticker[symbol]["identity"]["cik"] != record["cik"] or
                not record["price_at_least_usd_5"] or not record["average_close_times_volume_at_least_usd_10m"]):
            raise ValueError("CTA identity or initial eligibility changed")
        starting["XLI"].add(symbol)

    with ZipFile(ARCHIVE) as z:
        archive = Counter(Path(name).name.lower() for name in z.namelist())
    safe = {
        ticker for ticker, row in by_ticker.items()
        if archive[f"{ticker.lower()}.us.txt"] == 1
        and row["quote"]["missing_reason"] != "HISTORICAL_TICKER_CIK_CHANGED"
    }
    load_names = sorted(safe.union(("SPY", "QQQ", *SECTORS)))
    raw = load_prices(ARCHIVE, dict.fromkeys(load_names, START.strftime("%Y%m%d")))
    days = tuple(sorted(raw["SPY"]))
    sessions = tuple(datetime.strptime(day, "%Y%m%d").date() for day in days)
    clocks = quarter_dates(sessions)
    if sessions[-1] != END or len(clocks) != 24 or len(sessions) < 1400:
        raise ValueError("Incomplete matched US trading calendar")
    parsed = {name: {datetime.strptime(day, "%Y%m%d").date(): bar for day, bar in data.items()}
              for name, data in raw.items()}
    available = {}
    excluded = {}
    for fund, group in rows.items():
        eligible = [r["identity"]["ticker"] for r in group if eligible_proxy(r, starting[fund], parsed, sessions)]
        turnover = {r["identity"]["ticker"]: D(r["quote"]["turnover_proxy"] or 0) for r in group}
        available[fund] = sorted(eligible, key=lambda name: (-turnover[name], name))
        reasons = {}
        for r in group:
            name = r["identity"]["ticker"]
            if name in eligible:
                continue
            reason = r["quote"]["missing_reason"]
            if name not in starting[fund]:
                reasons[name] = reason or "START_PROXY_THRESHOLD_NOT_MET"
            else:
                reasons[name] = reason or "INCOMPLETE_MATCHED_PROXY"
        excluded[fund] = reasons

    old_pool = old["pool"]
    if any(not set(old_pool[f]) <= set(available[f]) for f in SECTORS):
        raise ValueError("Original historical fixed cohort not comparable")
    old_pool = {f: [s for s in available[f] if s in old_pool[f]] for f in SECTORS}
    missing = {f: sorted((starting[f] - set(available[f])) | (
        {"MXIM", "XLNX"} if f == "XLK" else set())) for f in SECTORS}
    names = set().union(*map(set, available.values()), *map(set, missing.values()))
    records, verified_facts = {}, {}
    for ticker in sorted(names):
        cik = by_ticker[ticker]["identity"]["cik"]
        filename = f"CIK{cik}.json"
        archive_file = LOCAL / MIGRATION / filename
        if not archive_file.is_file():
            archive_file = PRIOR / filename
        if not archive_file.is_file():
            continue
        expected = (receipts.get(cik) or {}).get("local_sha256")
        if archive_file.parent == PRIOR:
            expected = old["archive_input_sha256"].get(filename)
        if not expected or digest(archive_file) != expected:
            raise ValueError(f"Unverified archived SEC facts for {ticker}")
        records[ticker] = financial_records(archive_file)
        verified_facts[ticker] = expected
    asof = {START: {ticker: initial_fact(by_ticker[ticker], repairs) for ticker in sorted(names)}}
    for day in clocks[1:]:
        asof[day] = {ticker: observed_financial(ticker, records, day) for ticker in sorted(names)}
    bench = {"SPY", "QQQ", *SECTORS}
    panel = {ticker: [parsed[ticker][day] for day in sessions]
             for ticker in sorted(bench.union(*map(set, available.values())))}
    bank_receipt = json.loads((ROOT / "RESULTS" / BROKER.name / "SOURCES.json").read_bytes())["broker_inputs"]
    for year in range(2020, 2026):
        name = f"tw-{year}.csv"
        if digest(BROKER / name) != bank_receipt[name]["sha256"]:
            raise ValueError(f"Bank calendar changed: {year}")
    bank = bank_calendar(BROKER)
    return sessions, panel, old_pool, available, excluded, missing, asof, verified_facts, bank


def summarize(case, reference, panel, index):
    daily = case["daily"]
    if len(daily) != len(reference) or daily[0]["day"] != START or daily[-1]["day"] != END:
        raise ValueError("Non-matched strategy window")
    if any(row["available"] < ZERO or any(q < 0 for q in row["positions"].values()) for row in daily):
        raise ValueError("Invalid cash or position state")
    full = metrics(daily, reference, START.year, END.year)
    years = D((END - START).days) / D("365.2425")
    full["cagr"] = (daily[-1]["nav"] / CAPITAL) ** (ONE / years) - ONE
    last = {row["day"].year: row["nav"] for row in daily}
    yearly = {}
    previous = CAPITAL
    for year, nav in last.items():
        yearly[year] = {"nav": nav, "return": nav / previous - ONE}
        previous = nav
    exposure = sum(r["exposure"] for r in daily) / len(daily)
    mean_nav = sum(r["nav"] for r in daily) / len(daily)
    traded = sum((abs(fill["units"]) * panel[fill["ticker"]][index[order["day"]]].opening
                  for order in case["orders"] for fill in order["fills"]), ZERO)
    return {"full": full, "yearly": yearly, "final_nav": daily[-1]["nav"],
            "average_exposure": exposure, "average_uninvested_nav_share": ONE - exposure,
            "average_available_cash": sum(r["available"] for r in daily) / len(daily),
            "max_direct_stock_weight": max(r["largest_stock"] for r in daily),
            "annualized_gross_turnover": traded / mean_nav / years,
            "modeled_cost": {k: case[k] for k in ("commission", "section31", "slippage", "fees")},
            "tickets": case["tickets"], "funding_shortage_days": case["pending_buy"]}


def run():
    sessions, panel, old, new, excluded, missing, quarters, facts, bank = prepare()
    index = {day: i for i, day in enumerate(sessions)}
    path = dict.fromkeys(sessions, (ONE, False))
    no_missing = {fund: [] for fund in SECTORS}
    modes = ("quality", "equal", "liquidity")
    scopes = {"fixed_2016": old, "conditional_2020": new}
    ledgers, summaries, selections = {}, {}, {}
    reference = replay(sessions, panel, quarters, old, path, "SPY", 10, False,
                       execution=BrokerExecution(sessions, bank, "B_PHASE"))

    def run_case(key, variant, pool, bps, unavailable):
        observed = {}
        by_object = {id(data): day for day, data in quarters.items()}

        def weights_for(model, names, financial):
            clock = by_object[id(financial)]
            weights, detail = make_weights(model, names, unavailable, financial)
            observed[clock] = {"etf_weights": {f: weights.get(f, ZERO) for f in SECTORS},
                               "fallback_reasons": detail,
                               "stock_count": len(set(weights) - {"SPY", "QQQ", *SECTORS})}
            return weights


        case = replay(sessions, panel, quarters, pool, path, variant, bps, False,
                      execution=BrokerExecution(sessions, bank, "B_PHASE"), weight_builder=weights_for)
        ledgers[key] = case
        summaries[key] = summarize(case, reference["daily"], panel, index)
        selections[key] = {str(day): row for day, row in observed.items()}

    for bps in (0, 10, 25):
        for cohort, pool in scopes.items():
            for mode in modes:
                run_case(f"{cohort}/{bps}/{mode}", mode, pool, bps, no_missing)
    for mode in ("SPY", "QQQ", "sector"):
        run_case(f"benchmark/10/{mode}", mode, old, 10, no_missing)
    for cohort, pool in scopes.items():
        trimmed = {f: [s for s in pool[f] if s not in {"GE", "EXC"}] for f in SECTORS}
        for mode in modes:
            run_case(f"{cohort}_without_ge_exc/10/{mode}", mode, trimmed, 10, no_missing)
    for mode in ("equal_missing_etf", "quality_missing_price_etf", "quality_fcf_gap_etf"):
        run_case(f"conditional_2020/10/{mode}", mode, new, 10, missing)

    dates_by_year = Counter(day.year for day in sessions)
    counts = {}
    for cohort, pool in scopes.items():
        counts[cohort] = {f: {str(day): dict(Counter(
            (financial.get(t) or {}).get("status", "NO_OBSERVATION") for t in pool[f]
        )) for day, financial in quarters.items()} for f in SECTORS}
    deltas = {}
    for cohort in ("fixed_2016", "conditional_2020", "fixed_2016_without_ge_exc", "conditional_2020_without_ge_exc"):
        deltas[cohort] = {}
        for bps in ((10,) if cohort.endswith("ge_exc") else (0, 10, 25)):
            cases = [summaries[f"{cohort}/{bps}/{mode}"] for mode in modes]
            deltas[cohort][bps] = {
                "quality_minus_equal_usd": cases[0]["final_nav"] - cases[1]["final_nav"],
                "quality_minus_liquidity_usd": cases[0]["final_nav"] - cases[2]["final_nav"],
                "quality_minus_equal_cagr": cases[0]["full"]["cagr"] - cases[1]["full"]["cagr"],
                "quality_minus_liquidity_cagr": cases[0]["full"]["cagr"] - cases[2]["full"]["cagr"],
            }
    result = {"classification": "RETROSPECTIVE_CONDITIONAL", "formal_sip_gate": "NOT_PASSED",
              "start": START, "end": END, "2026": "SEALED", "capital_usd": CAPITAL,
              "sessions_by_year": dates_by_year, "complete_denominators": {"XLK": 14, "XLI": 69, "XLU": 28},
              "proxy_cohorts": scopes, "exclusion_reasons": excluded, "missing_price_sensitivity": missing,
              "quarterly_pit_financial_status": counts, "selection_diagnostics": selections,
              "accounts": summaries, "deltas": deltas, "sec_facts_sha256": facts}
    return result, ledgers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output == LOCAL.resolve() or not output.is_relative_to(LOCAL.resolve()):
        parser.error("write only to a task directory under DATA/local")
    result, ledgers = run()
    raw = encode(ledgers)
    result["local_ledger_sha256"] = hashlib.sha256(raw).hexdigest()
    output.mkdir(parents=True, exist_ok=True)
    (output / "LEDGERS.json").write_bytes(raw)
    (output / "METRICS.json").write_bytes(encode(result))
    print(f"{len(result['accounts'])} accounts, {sum(result['sessions_by_year'].values())} sessions")


if __name__ == "__main__":
    main()
