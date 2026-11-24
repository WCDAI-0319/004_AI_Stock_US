"""Audit and replay the approved portfolio at a shared, preopen risk budget."""
import argparse
from collections import Counter, defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from io import TextIOWrapper
import json
from math import sqrt
from statistics import mean, stdev

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_long_history import early_curve, prepare_market
from tools.replay_core_etf_risk_parity import matched_budget, rolling_audit, rolling_months
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, END, ROOT, bank_calendar, digest, fixed_calendar,
)
from tools.replay_fixed_equity_budget import normalize_weights
from tools.replay_overlap_cap import cap_source, read_predecessor
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, serialize
from tools.replay_portfolio_risk_cycle import checked_json
from tools.replay_roadmap_longrun import COST, LOCAL as PRIOR_LOCAL, OUT as PRIOR, build_review, new_case
from tools.replay_roadmap_source_sensitivity import second_panel
from tools.replay_simple_etf_core import LOCAL as ETF_LOCAL, OUT as ETF_OUT, PERIODS, absolute_qualification, same_risk_qualification
from tools.replay_approved_etf_frontier import verified

TASK = "us-roadmap-c2-risk-feasibility-20261124"
OUT = ROOT / "RESULTS" / TASK
LOCAL = ROOT / "DATA/local" / TASK
ZERO, ONE = D(0), D(1)
CANDIDATES = ("CAP", "QUARTERLY", "SATELLITE")
FAMILIES = (*CANDIDATES, *BENCHMARKS)
CLOCKS = ("monthly", "weekly", "weekly-slow")
CAPACITY_PRICE = (25, 10, D(".0001"))
RAW_ACCOUNT = {"CAP": "CAP_ORIG", "QUARTERLY": "RAW", "SATELLITE": "RAW"}


def available_weights(reviews, day):
    latest = max(stamp for stamp in reviews if stamp <= day.isoformat())
    return reviews[latest]


def review_days(dates, sleeves, clock):
    if clock not in CLOCKS:
        raise ValueError("unknown review clock")
    dates = tuple(dates)
    collected = set().union(*(map(date.fromisoformat, sleeve) for sleeve in sleeves))
    last = None
    for day in dates:
        year, week, _ = day.isocalendar()
        bucket = (day.year, day.month) if clock == "monthly" else (year, week)
        if bucket != last:
            collected.add(day)
            last = bucket
    if collected - set(dates):
        raise ValueError("risk review outside trading calendar")
    return tuple(day for day in dates if day in collected)


def risk_budget(slow, fast=None):
    if fast is not None and slow.keys() != fast.keys():
        raise ValueError("forecast families differ")
    risk = slow if fast is None else {name: max(sigma, fast[name]) for name, sigma in slow.items()}
    target, allocation = matched_budget(risk)
    return risk, target, allocation


def unit_forecast(panel, index, compositions, window):
    assets = {symbol for sleeve in compositions.values() for symbol in sleeve}
    returns = {}
    for symbol in assets:
        bars = panel[symbol][index - window - 1:index]
        if len(bars) != window + 1 or any(bar is None for bar in bars):
            raise ValueError(f"portfolio contains unavailable history for {symbol}")
        returns[symbol] = [b.close / a.close - ONE for a, b in zip(bars, bars[1:])]
    return {
        name: D(str(stdev(float(sum((weight * returns[symbol][i] for symbol, weight in w.items()), ZERO))
                           for i in range(window)) * sqrt(252)))
        for name, w in compositions.items()
    }


def composition_books(tape, context, panel):
    # The exact monthly reference is recorded even on months with no fills.
    raw = {"CAP": {
        day.isoformat(): {s: D(w) for s, w in tape["CAP_ORIG"][day]["targets"].items() if D(w) > ZERO}
        for day in fixed_calendar(tuple(context), "month")
    }}
    for arm in CANDIDATES[1:]:
        raw[arm], _ = build_review(arm.lower(), tape["CAP_ORIG"], context, panel)
    return raw


def make_plans(raw, dates, panel, context, clock, without_lly=()):
    active = tuple(context)
    first = active[0]
    candidate_reviews = {}
    for name, sleeve in raw.items():
        # A cold restart still uses only composition decisions known at that date.
        candidate_reviews[name] = {
            first.isoformat(): available_weights(sleeve, first),
            **{stamp: weights for stamp, weights in sleeve.items() if stamp > first.isoformat()},
        }
    books = {name: {} for name in FAMILIES}
    start_weights = {name: {name: ONE} for name in BENCHMARKS}
    calibration = {}
    for day in review_days(active, candidate_reviews.values(), clock):
        compositions = {name: available_weights(review, day) for name, review in candidate_reviews.items()}
        for name in without_lly:
            compositions[name] = {s: w for s, w in compositions[name].items() if s != "LLY"}
        compositions = {**{n: normalize_weights(w, ONE) for n, w in compositions.items()}, **start_weights}
        index = context[day]["i"]
        slow = unit_forecast(panel, index, compositions, 126)
        fast = unit_forecast(panel, index, compositions, 21) if clock == "weekly" else None
        risk, target, allocation = risk_budget(slow, fast)
        stamp = day.isoformat()
        for name, weights in compositions.items():
            plan = normalize_weights(weights, allocation[name])
            if plan.get("LLY", ZERO) > D(".10") + D("1e-24"):
                raise ValueError("causal sizing changed the existing LLY target cap")
            books[name][stamp] = plan
        calibration[stamp] = {
            "asof": dates[index - 1], "lookback_start": dates[index - 127],
            "risk_126": slow, "risk_21": fast, "unit_risk": risk, "target": target, "allocation": allocation,
        }
    return books, calibration


def observed_returns(nav, start=CAPITAL):
    prev = start
    result = {}
    for day, value in nav.items():
        result[day] = float(value / prev - ONE)
        prev = value
    return result


def variance_gap(benchmark, candidate):
    if tuple(benchmark) != tuple(candidate):
        raise ValueError("variance attribution requires the same trading days")
    bench_mean, candidate_mean = mean(benchmark.values()), mean(candidate.values())
    annualize = 252 / (len(benchmark) - 1)
    by_year = defaultdict(float)
    per_day = {}
    for day, bench in benchmark.items():
        effect = annualize * ((bench - bench_mean) ** 2 - (candidate[day] - candidate_mean) ** 2)
        by_year[str(day.year)] += effect
        per_day[day] = effect
    return {"by_year": dict(by_year), "sum": sum(by_year.values()),
            "top_five_dates": sorted(per_day, key=per_day.__getitem__, reverse=True)[:5]}


def execution_days(file, names, valuation):
    totals, actual, prior_quantities = defaultdict(Counter), set(), {}
    holdings = {}
    with gzip_open(file, "rt", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row["account"] not in names:
                continue
            day = date.fromisoformat(row["day"])
            if day in actual or D(row["nav_net"]) != valuation[day] or row["asof"] >= row["day"]:
                raise ValueError("predecessor ledger does not match the exact prior NAV")
            actual.add(day)
            totals[day.year].update(fill["status"] for fill in row["executions"])
            if day == date(2022, 6, 2):
                holdings = {"prior_shares": prior_quantities.get("BNTX", 0),
                            "prior_stock_nav": row["prior_nav"], "new_shares": row["positions"].get("BNTX", 0)}
            prior_quantities = row["positions"]
    if actual != set(valuation):
        raise ValueError("incomplete predecessor accounting ledger")
    return dict(totals), holdings


def predecessor_inputs(context):
    old, old_sha = checked_json(ETF_OUT / "METRICS.json")
    annual, annual_sha = checked_json(ETF_OUT / "CALIBRATION.json")
    evidence, evidence_sha = checked_json(PRIOR / "SOURCE_EVALUATION.json")
    if (old["holdout_2026_opened"] or evidence["scope_last"] != END.isoformat()
            or annual_sha != old["calibration_sha256_lf"] or digest(ARCHIVE) != ARCHIVE_SHA256):
        raise ValueError("predecessor market, account or dates changed")
    reference = old["cases"][COST]
    paths = read_predecessor(reference, context)
    tape, lineage = cap_source(reference, paths, context)
    past = {}
    for arm in CANDIDATES[1:]:
        metric, pin = checked_json(PRIOR / f"{arm}_METRICS.json")
        local_file = PRIOR_LOCAL / metric["nav"]["file"]
        if metric["holdout_2026_opened"] or digest(local_file) != metric["nav"]["sha256"]:
            raise ValueError("predecessor strategy NAV changed")
        past[arm] = (metric, pin)
    return old, old_sha, annual, reference, paths, tape, lineage, evidence, evidence_sha, past


def read_case_nav(metric, name):
    output = {"net": {}, "zero": {}}
    with gzip_open(PRIOR_LOCAL / metric["nav"]["file"], "rt", encoding="utf-8", newline="") as stream:
        for row in DictReader(stream):
            if row["account"] == name:
                day = date.fromisoformat(row["date"])
                for mode, v in output.items():
                    if day in v:
                        raise ValueError("duplicate predecessor daily valuation")
                    v[day] = D(row[f"{mode}_usd"])
    return output


def diagnose(inputs):
    _, sha, annual, reference, paths, _, _, evidence, evidence_sha, past = inputs
    alternate, alternate_sha = checked_json(PRIOR / "SOURCE_SENSITIVITY_RECEIPT.json")
    source_spy = paths["SPY_MATCH"]
    spy_net = observed_returns(source_spy["net"])
    spy_data = reference["periods"]["SPY_MATCH"]["net"]
    spy_status, _ = execution_days(verified(ETF_LOCAL, reference["ledger"]), {"SPY_MATCH"}, source_spy["net"])
    source = {"historical_through": END, "holdout_2026_opened": False, "predecessor_metrics_sha256": sha,
              "source_evaluation_sha256": evidence_sha, "source_sensitivity_receipt_sha256": alternate_sha,
              "spy": {"annual_execution_status": spy_status, "net_minus_zero_interest_vol":
                      stdev(spy_net.values()) * sqrt(252) - stdev(observed_returns(source_spy["zero"]).values()) * sqrt(252)},
              "arms": {}, "prior_budget": annual["annual"], "spy_quote_opening_check": evidence["symbols"]["SPY"]["opening_check"]}
    for arm, (metric, metric_sha) in past.items():
        name = metric["risk_account"]
        trade_nav = read_case_nav(metric, name)
        ledger = verified(PRIOR_LOCAL, metric["ledger"])
        status, corporate_proxy_position = execution_days(ledger, {name}, trade_nav["net"])
        net = observed_returns(trade_nav["net"])
        arms = metric["periods"][name]["net"]
        attribution = variance_gap(spy_net, net)
        expected = float(spy_data["full"]["volatility"]) ** 2 - float(arms["full"]["volatility"]) ** 2
        if abs(attribution["sum"] - expected) > 1e-10:
            raise ValueError("predecessor variance attribution failed to tie out")
        source["arms"][arm] = {
            "metrics_sha256": metric_sha, "variance_gap": attribution,
            "annual_targets": metric["annual_targets"], "annual_order_status": status,
            "prior_bntx_ex_date_proxy": corporate_proxy_position,
            "net_minus_zero_interest_vol": stdev(net.values()) * sqrt(252)
            - stdev(observed_returns(trade_nav["zero"]).values()) * sqrt(252),
            "full": {n: arms["full"][n] for n in ("mean_equity_exposure", "mean_buying_power_usd", "cost_usd", "volatility")},
            "annual": {year: {n: {"spy": spy_data[year][n], "candidate": arms[year][n]}
                              for n in ("volatility", "mean_equity_exposure", "mean_buying_power_usd", "cost_usd")}
                       for year in map(str, range(2017, 2026))},
            "spy_annualized_vol_gap": D(arms["full"]["volatility"]) - D(spy_data["full"]["volatility"]),
            "independent_spy_annualized_vol_gap": alternate["branches"][arm.lower()]["full"]["same_risk"]["comparisons"]["SPY"]["complex_minus_simple_vol"],
        }
    (LOCAL / "DIAGNOSIS.json").write_bytes(serialize(source))


def qualification(raw, matched):
    rank = {}
    for arm in CANDIDATES:
        rank[arm] = {}
        for period in PERIODS:
            rank[arm][period] = {
                "absolute": absolute_qualification(raw[arm]["net"][period],
                    {b: raw[b]["net"][period] for b in BENCHMARKS}),
                "same_risk": same_risk_qualification(matched[arm]["net"][period],
                    {b: matched[b]["net"][period] for b in BENCHMARKS}),
            }
    return rank


def stress(radial):
    result = {}
    for name, nav in radial.items():
        annual = {year: ONE for year in range(min(nav).year, max(nav).year + 1)}
        previous = CAPITAL
        for day, price in nav.items():
            annual[day.year] *= price / previous
            previous = price
        best = max(annual, key=annual.__getitem__)
        result[name] = {"strongest_year": best, "strongest_year_return": annual[best] - ONE,
                        "cagr_without_strongest": (nav[max(nav)] / CAPITAL / annual[best])
                        ** (ONE / (len(annual) - 1)) - ONE, "rolling": {}}
        for horizon in (12, 36):
            window = rolling_months(nav, horizon)
            summary = rolling_audit(window)
            summary["wins"] = {}
            for b in BENCHMARKS:
                baseline = rolling_months(radial[b], horizon)
                summary["wins"][b] = sum(x > baseline[m] for m, x in window.items())
            result[name]["rolling"][horizon] = summary
    return result


def write_replay(label, books, market, bank, curve, cost):
    _, _, context = market
    paths, metrics, proof = {}, {}, {}
    ledger = LOCAL / f"{label}_LEDGER.jsonl.gz"
    with ledger.open("wb") as disk, GzipFile(filename="", mode="wb", fileobj=disk, mtime=0) as saved:
        for name, book in books.items():
            paths[name], metrics[name], proof[name] = new_case(name, book, market, bank, curve, cost, saved)
    nav = LOCAL / f"{label}_NAV.csv.gz"
    with nav.open("wb") as disk, GzipFile(filename="", mode="wb", fileobj=disk, mtime=0) as saved, \
            TextIOWrapper(saved, encoding="utf-8", newline="\n") as stream:
        tab = writer(stream, lineterminator="\n")
        tab.writerow(("account", "date", "zero_usd", "net_usd"))
        for name, seq in paths.items():
            tab.writerows((name, day, seq["zero"][day], seq["net"][day]) for day in context)
    counts = {"file": ledger.name, "rows": len(books) * len(context),
              "fills": sum(check["fills"] for check in proof.values()), "sha256": digest(ledger)}
    valuation = {"file": nav.name, "rows": len(books) * len(context), "sha256": digest(nav)}
    return paths, metrics, proof, counts, valuation


def run(mode, source, clock):
    LOCAL.mkdir(parents=True, exist_ok=True)
    dates, panel, context, original, _ = prepare_market()
    inputs = predecessor_inputs(context)
    if mode == "diagnose":
        diagnose(inputs)
        print("Verified predecessor risk gap")
        return
    old, old_sha, _, reference, _, tape, lineage, evidence, evidence_sha, past = inputs
    curve, curve_sha = early_curve()
    if curve_sha != old["interest_sha256"] or any(digest(BROKER / n) != h for n, h in old["bank_dates_sha256"].items()):
        raise ValueError("historical cash curve or settlement dates changed")
    independent = source == "independent"
    if independent:
        panel, context, _ = second_panel(dates, original, context, evidence)
    books = composition_books(tape, context, panel)
    label = f"{source.upper()}_{clock.upper()}"
    raw = {name: reference["periods"][f"{name}_ORIG"] for name in BENCHMARKS}
    raw["CAP"] = reference["periods"]["CAP_ORIG"]
    raw.update({name: m["periods"][RAW_ACCOUNT[name]] for name, (m, _) in past.items()})
    bank = bank_calendar(BROKER)
    cost = SCENARIOS[COST]
    qualifying = ()
    if mode in ("capacity", "restart", "without-lly"):
        base, _ = checked_json(LOCAL / f"PRIMARY_{clock.upper()}.json")
        qualifying = tuple(n for n, a in base["qualification"].items() if any(v["pass"] for v in a["full"].values()))
        if independent or not qualifying:
            raise ValueError("C3 preparation requires qualification on the primary panel")
        if mode == "restart":
            context = {day: v for day, v in context.items() if day.year >= 2022}
        elif mode == "capacity":
            cost = CAPACITY_PRICE
        label += "_" + mode.replace("-", "_").upper()
    plan, calibration = make_plans(books, dates, panel, context, clock,
                                   qualifying if mode == "without-lly" else ())
    paths, metrics, proof, ledger, nav = write_replay(label, plan, (dates, panel, context), bank, curve, cost)
    raw_origin = "PREDECESSOR_PRIMARY_COMPLETE_ACCOUNTS"
    if independent:
        # Raw comparisons on this panel use the same alternate vendor's prior independently replayed raw accounts.
        sensitivity, _ = checked_json(PRIOR_LOCAL / "SOURCE_SENSITIVITY.json")
        source_pin, _ = checked_json(PRIOR / "SOURCE_SENSITIVITY_RECEIPT.json")
        if digest(PRIOR_LOCAL / "SOURCE_SENSITIVITY.json") != source_pin["metrics_sha256"]:
            raise ValueError("independent comparison did not match prior audited output")
        table = sensitivity["periods"]
        raw = {n: table[f"{n}_ORIG"] for n in (*BENCHMARKS, "CAP")}
        raw.update({n: table[f"{n}_RAW"] for n in CANDIDATES[1:]})
        raw_origin = "PREDECESSOR_INDEPENDENT_COMPLETE_ACCOUNTS"
    if mode == "restart":
        # The independently funded 2022 restart is an assessment of matched books only.
        gate = {n: {p: {"same_risk": same_risk_qualification(metrics[n]["net"][p],
                    {b: metrics[b]["net"][p] for b in BENCHMARKS})}
                    for p in ("full", "2022-2025", "2022-2023", "2024-2025")} for n in CANDIDATES}
    else:
        gate = qualification(raw, metrics)
    result = {
        "source": "EVALUATION_ONLY_NON_ADMITTED" if independent else "PRIMARY_RESEARCH_PROXY",
        "historical_through": END, "holdout_2026_opened": False, "clock": clock, "mode": mode,
        "first": min(context), "last": max(context), "raw_origin": raw_origin, "price_archive_sha256": ARCHIVE_SHA256,
        "predecessor_metrics_sha256": old_sha, "source_evaluation_sha256": evidence_sha,
        "candidate_metrics_sha256": {n: h for n, (_, h) in past.items()}, "raw_lineage": lineage,
        "standard_cost": COST, "capacity_fraction": cost[2], "cash_curve_sha256": curve_sha,
        "bank_dates_sha256": old["bank_dates_sha256"], "calibration": calibration,
        "qualification": gate, "periods": metrics, "proofs": proof, "ledger": ledger, "nav": nav,
        "stress": stress({n: div["net"] for n, div in paths.items()}),
    }
    (LOCAL / f"{label}.json").write_bytes(serialize(result))
    print(label, ledger["rows"], ledger["fills"],
          {n: {path: v["pass"] for path, v in a["full"].items()} for n, a in gate.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("diagnose", "compare", "capacity", "restart", "without-lly"))
    parser.add_argument("--source", choices=("primary", "independent"), default="primary")
    parser.add_argument("--clock", choices=CLOCKS, default="monthly")
    binding = parser.add_mutually_exclusive_group(required=True)
    binding.add_argument("--turn-id")
    binding.add_argument("--reproduce-closed", action="store_true")
    args = parser.parse_args()
    if args.turn_id:
        verify_dispatch(OUT / "STATE.md", args.turn_id)
    elif not str(fields(OUT / "STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed work order required")
    run(args.mode, args.source, args.clock)
