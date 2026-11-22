"""Run predeclared ETF core and common-risk accounts on the approved history."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from io import TextIOWrapper
import json
from math import ceil, sqrt
from statistics import stdev

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_etf_frontier import (
    LOCAL as FRONT_LOCAL, OUT as FRONT_OUT, classify_pair, collect_daily, daily_record, mechanics, verified,
)
from tools.replay_approved_lly_cap import LOCAL as CAP_LOCAL, OUT as CAP_OUT, source_ledger
from tools.replay_approved_long_history import early_curve, prepare_market, year_span
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import OUT as CORE_OUT, matched_budget, rolling_months, summarize
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, END, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_fixed_equity_budget import LOCAL as FIXED_LOCAL, OUT as FIXED_OUT, normalize_weights
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_lly_cap_equity_exposure import base_reviews, daily_weights, overlay_policy
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json

TASK = "us-simple-etf-core-risk-matched-20261122"
OUT, LOCAL = ROOT/"RESULTS"/TASK, ROOT/"DATA/local"/TASK
LOOKBACK = 126
ZERO, ONE = D(0), D(1)
BLENDS = {"BROAD_QQQ": {"SPY": D(".7"), "QQQ": D(".3")},
          "BROAD_SMH": {"SPY": D(".7"), "SMH": D(".3")}}
UNIT_FAMILIES = {**{b: {b: ONE} for b in BENCHMARKS}, **BLENDS}
CARRY = "2022-2025"
REQUIRED = ("full", CARRY, "2024-2025")
PERIODS = (*REQUIRED, "2017-2021", "2022-2023")
OLD = (*[f"{b}_ORIG" for b in BENCHMARKS], "CAP_ORIG", "CAP_RISK", "ETF_ORIG", "ETF_RISK")


def annual_units(panel, end_idx, compositions):
    if end_idx < LOOKBACK+1:
        raise ValueError("annual risk warmup requires 127 completed closes")
    names = {s for composition in compositions.values() for s in composition}
    values = {}
    for s in names:
        bars = panel[s][end_idx-LOOKBACK-1:end_idx]
        if len(bars) != LOOKBACK+1 or any(b is None for b in bars):
            raise ValueError(f"annual risk warmup absent for {s}")
        values[s] = [b.close/a.close - ONE for a,b in zip(bars,bars[1:])]
    estimated = {}
    for name, weights in compositions.items():
        returns = [sum((w*values[s][j] for s,w in weights.items()), ZERO) for j in range(LOOKBACK)]
        estimated[name] = D(str(stdev(map(float, returns)) * sqrt(252)))
    return estimated


def primary_reviews(cap, frontier):
    return {family: base_reviews(cap, frontier, "unscaled", family) for family in ("CAP", "ETF")}


def annual_schedule(dates, panel, context, reviews):
    monthly = fixed_calendar(tuple(context), "month")
    annual = tuple(d for d in monthly if d.month == 1)
    if len(annual) != 9 or annual[0] != min(context):
        raise ValueError("wrong annual calendar")
    schedule = {}
    for d in annual:
        weights = {**UNIT_FAMILIES, **{f: normalize_weights(r[d.isoformat()], ONE) for f,r in reviews.items()}}
        i = context[d]["i"]
        risks = annual_units(panel, i, weights)
        target, allocations = matched_budget(risks)
        predicted = {name: risks[name]*capital for name,capital in allocations.items()}
        if any(abs(v-target) > D("1e-24") for v in predicted.values()):
            raise ValueError("preopen sizing does not match the common risk forecast")
        schedule[d] = {"lookback_start": dates[i-LOOKBACK-1], "asof": dates[i-1],
                       "risk_ceiling": D(".20"), "common": target, "unit_risk": risks,
                       "predicted_matched_risk": predicted, "stock_budget": allocations}
    return schedule


def make_plans(context, reviews, schedule):
    yearly = {d.year: v["stock_budget"] for d,v in schedule.items()}
    monthly = fixed_calendar(tuple(context), "month")
    plans = {f"{name}_RAW": {d.isoformat():weights for d in schedule}
             for name,weights in BLENDS.items()}
    for name,weights in UNIT_FAMILIES.items():
        plans[f"{name}_MATCH"] = {d.isoformat(): normalize_weights(weights, v["stock_budget"][name])
                                  for d,v in schedule.items()}
    for name, book in reviews.items():
        refresh = monthly if name == "CAP" else schedule
        plans[f"{name}_MATCH"] = {d.isoformat(): normalize_weights(book[d.isoformat()], yearly[d.year][name])
                                  for d in refresh}
    return plans


def slice_nav(nav, label):
    if label == "full":
        return CAPITAL, list(nav.items())
    years = tuple(map(int, label.split("-")))
    values = list(nav.items())
    i = next(i for i,(day,_) in enumerate(values) if day.year == years[0])
    return values[i-1][1] if i else CAPITAL, [(d,v) for d,v in values[i:] if d.year <= years[-1]]


def downside(nav, label):
    opening, bars = slice_nav(nav, label)
    values = [opening, *(v for _,v in bars)]
    returns = [b/a-ONE for a,b in zip(values, values[1:])]
    down = sorted(returns)[:ceil(len(returns)*.05)]
    return {"es05_daily": sum(down, ZERO)/len(down),
            "worst_5": min(b/a-ONE for a,b in zip(values,values[5:])),
            "worst_20": min(b/a-ONE for a,b in zip(values,values[20:]))}


def reuse(case, cap, frontier, core, context):
    nav, ops = defaultdict(lambda: {"zero": {}, "net": {}}), {}
    accounts = {name: case["accounts"][name] for name in OLD}
    with gzip_open(verified(FIXED_LOCAL, case["nav"]), "rt", encoding="utf-8", newline="") as f:
        for row in DictReader(f):
            name = row["account"]
            if name not in OLD:
                continue
            day = date.fromisoformat(row["date"])
            if day in nav[name]["net"]:
                raise ValueError("reused NAV path duplicate")
            for mode in nav[name]:
                nav[name][mode][day] = D(row[f"nav_{mode}_usd"])
    proof_paths = {
        "CAP_ORIG": (verified(CAP_LOCAL, cap["ledger"]), "EQUAL_CAP"),
        "ETF_ORIG": (verified(FRONT_LOCAL, frontier["ledger"]), "SMH70_INV"),
        **{f"{b}_ORIG": (source_ledger(core,"unscaled",b), b) for b in BENCHMARKS},
        **{n: (verified(FIXED_LOCAL, case["ledger"]), n) for n in ("CAP_RISK", "ETF_RISK")},
    }
    grouped = defaultdict(dict)
    for n,(source,native) in proof_paths.items():
        grouped[source]["unscaled",native] = n
    lineage = {}
    for path, group in grouped.items():
        traces = collect_daily(path, set(group), {key: nav[n] for key,n in group.items()})
        for ident,name in group.items():
            if tuple(traces[ident]) != tuple(context):
                raise ValueError("reused execution and NAV calendars differ")
            ops[name] = case["operating"][name]
            for period in PERIODS:
                parts = None if period=="full" else tuple(map(int, period.split("-")))
                measured = mechanics(traces[ident], parts)
                if any(measured[k] != D(v) for k,v in ops[name][period].items()):
                    raise ValueError("reused operating costs or exposure changed")
            lineage[name] = {"path": path.relative_to(ROOT).as_posix(), "account": ident[1], "sha256": digest(path)}
    for n,a in accounts.items():
        for mode,values in nav[n].items():
            if tuple(values) != tuple(context) or values[max(context)] != D(a["modes"][mode]["periods"]["full"]["end_nav"]):
                raise ValueError("reused valuations differ from published account")
    return dict(nav), accounts, ops, lineage


def same_risk_qualification(candidate, benchmarks):
    pair = {key: classify_pair(candidate,row) for key,row in benchmarks.items()}
    matched = all(a["risk_comparable"] for a in pair.values())
    higher = all(a["complex_minus_simple_cagr"] > 0 for a in pair.values())
    return {"pass": matched and higher, "all_realized_volatility_comparable": matched,
            "outperforms_all": higher, "comparisons": pair}


def absolute_qualification(candidate, benchmarks):
    pair = {key: classify_pair(candidate,row) for key,row in benchmarks.items()}
    higher = all(a["complex_minus_simple_cagr"] > 0 for a in pair.values())
    within = D(str(candidate["volatility"])) <= D(".25") and D(candidate["mdd"]) >= D("-.30")
    return {"pass": higher and within, "inside_risk_budget": within,
            "outperforms_all": higher, "comparisons": pair}


def expanded_metrics(nav, accounts, ops):
    periods = {}
    for name, paths in nav.items():
        per = periods[name] = {"net": {}, "zero": {}}
        for mode, values in paths.items():
            summary = accounts[name]["modes"][mode]["periods"]
            for label, info in summary.items():
                optional = (downside(values,label) if label in PERIODS else {})
                _, history = slice_nav(values, label)
                ops_info = ops[name][label]
                years = year_span(history[0][0],history[-1][0].year)
                per[mode][label] = {**info, **optional, **ops_info,
                                    "annual_two_way_turnover": D(ops_info["total_two_way_turnover"])/years}
    return periods


def compare(nav, periods):
    value = {n: a["net"] for n,a in periods.items()}
    qualifying = {}
    candidates = (*BLENDS, "CAP", "ETF")
    for n in candidates:
        qualifying[n] = {}
        kind = f"{n}_RAW" if n in BLENDS else f"{n}_ORIG"
        for p in PERIODS:
            orig = {b:value[f"{b}_ORIG"][p] for b in BENCHMARKS}
            matched = {b:value[f"{b}_MATCH"][p] for b in BENCHMARKS}
            qualifying[n][p] = {"absolute_raw": absolute_qualification(value[kind][p],orig),
                "same_risk": same_risk_qualification(value[f"{n}_MATCH"][p],matched),
                "matched_vs_unscaled": absolute_qualification(value[f"{n}_MATCH"][p],orig)}
    peers, rolling = {}, {}
    for n in BLENDS:
        peers[n], rolling[n] = {}, {}
        for peer in ("CAP_MATCH","ETF_MATCH","CAP_RISK","ETF_RISK",*[f"{b}_MATCH" for b in BENCHMARKS]):
            left = f"{n}_MATCH"
            peers[n][peer] = {p: classify_pair(value[left][p],value[peer][p]) for p in PERIODS}
            a = rolling_months(nav[left]["net"], 36)
            b = rolling_months(nav[peer]["net"], 36)
            gap = {k:a[k]-b[k] for k in a}
            rolling[n][peer] = {"observations": len(gap), "wins": sum(v>0 for v in gap.values()),
                                "worst_gap": min(gap.values()), "latest_gap": gap[max(gap)],
                                "returns": gap}
    return {"v34": qualifying, "comparisons": peers, "rolling_36m": rolling}


def play(cost, predecessors, market, plans, bank, curve):
    dates,panel,context = market
    nav, accounts, operating, lineage = reuse(*predecessors,context)
    args = (dates,panel,bank,{}, {min(context):{}}, HISTORICAL,context,{},last_execution_day(dates,bank))
    output = LOCAL/f"LEDGER_{cost}.jsonl.gz"
    nav_path = LOCAL/f"NAV_{cost}.csv.gz"
    audits, totals = {}, {"rows":0,"fills":0}
    with output.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,compresslevel=5,mtime=0) as saved:
        for name, book in plans.items():
            calendar = {date.fromisoformat(d):None for d in book}
            rows = replay("prototype",SCENARIOS[cost],*args,policy=overlay_policy(book,dict.fromkeys(context,ONE)),
                          rebalance_calendar=calendar)
            allowed = tuple(sorted({s for row in book.values() for s in row}))
            position = audit_daily(rows,panel,context,allowed)
            summary = stats(rows,year_span(min(context),max(context).year))
            orders = [(r,f) for r in rows for f in r["executions"] if f["shares"]]
            summary["filled_orders"] = len(orders)
            balances,cash = expected_cash_rows([json.loads(serialize(r)) for r in rows],summary,
                                               start=min(context),market_days=len(context),symbols=allowed)
            values,interest = overlay(balances,curve,lambda _:None)
            nav[name] = {mode:{r["day"]:r["nav"] for r in seq} for mode,seq in values.items() if mode in ("zero","net")}
            accounts[name] = summarize(nav[name],summary)
            operating[name] = {}
            trace = {r["day"]:daily_record(r) for r in rows}
            for label in accounts[name]["modes"]["net"]["periods"]:
                parts = None if label=="full" else tuple(map(int,label.split("-")))
                operating[name][label] = mechanics(trace,parts)
            for row,(day,weights) in zip(rows,daily_weights(book,context),strict=True):
                if (row["day"] != day or row["targets"] != weights or row["asof"] >= day
                        or weights.get("LLY",ZERO) > D(".10")+D("1e-24")):
                    raise ValueError("order did not honor the fixed causal plan")
                saved.write(serialize({"account":name,"nav_net":nav[name]["net"][day],**row}))
            impacted = sum(abs(f["shares"]) > int(context[r["day"]]["adv"][f["symbol"]]*D(".0001")) for r,f in orders)
            audits[name] = {"positions":position,"cash":cash,"known_interest_by_year":interest,
                            "review_count":len(calendar),"fills_above_1bp_adv":impacted}
            totals["rows"] += len(rows)
            totals["fills"] += len(orders)
    with nav_path.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as saved, \
         TextIOWrapper(saved,encoding="utf-8",newline="\n") as f:
        csv = writer(f,lineterminator="\n")
        csv.writerow(("account","date","nav_zero_usd","nav_net_usd"))
        for n,modes in nav.items():
            csv.writerows((n,d,modes["zero"][d],modes["net"][d]) for d in context)
    periods = expanded_metrics(nav,accounts,operating)
    print(cost,len(nav),"accounts",totals,flush=True)
    return {"first":min(context),"last":max(context),"days":len(context),"periods":periods,
            "reused":lineage,"reused_nav":predecessors[0]["nav"],"new":audits,
            "ledger":{"file":output.name,"sha256":digest(output),**totals},
            "nav":{"file":nav_path.name,"sha256":digest(nav_path),"rows":len(nav)*len(context)},
            **compare(nav,periods)}


def summarize_qualification(cases):
    return {n: {layer: all(c["v34"][n][p][layer]["pass"] for c in cases.values() for p in REQUIRED)
                for layer in ("absolute_raw","same_risk","matched_vs_unscaled")}
            for n in (*BLENDS,"CAP","ETF")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--calibrate-only", action="store_true")
    modes.add_argument("--reproduce-closed", action="store_true")
    modes.add_argument("--turn-id")
    options = parser.parse_args()
    if options.turn_id:
        verify_dispatch(OUT/"STATE.md",options.turn_id)
    elif options.reproduce_closed and not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed work order required")
    inputs = {label: checked_json(path/"METRICS.json") for label,path in {
        "fixed":FIXED_OUT,"cap":CAP_OUT,"frontier":FRONT_OUT,"core":CORE_OUT}.items()}
    data = {n:v[0] for n,v in inputs.items()}
    if (any(v["holdout_2026_opened"] for v in data.values()) or digest(ARCHIVE)!=ARCHIVE_SHA256
            or any(data["fixed"][f"{label}_sha256_lf"] != inputs[label][1] for label in ("cap","frontier"))
            or data["frontier"]["core_metrics_sha256_lf"] != inputs["core"][1]):
        raise ValueError("predecessor identity or historical scope changed")
    dates,panel,context,_,_ = prepare_market()
    if max(context) != END:
        raise ValueError("historical cutoff changed")
    review = primary_reviews(*(data[n]["costs"][COSTS[0]]["long"] for n in ("cap","frontier")))
    schedule = annual_schedule(dates,panel,context,review)
    frozen = {"training_window_completed_returns":LOOKBACK, "old_metrics_sha256":{n:x[1] for n,x in inputs.items()},
              "annual":{d.isoformat():item for d,item in schedule.items()}, "blend_weights":BLENDS}
    if options.calibrate_only:
        print(serialize(frozen).decode().strip())
        return
    if json.loads(serialize(frozen)) != json.loads((OUT/"CALIBRATION.json").read_bytes()):
        raise ValueError("annual calibrations differ from the pre-result freeze")
    plans = make_plans(context,review,schedule)
    curve, curve_sha = early_curve()
    hashes = {n:digest(BROKER/n) for n in data["fixed"]["bank_calendar_sha256"]}
    if curve_sha != data["fixed"]["interest_sha256"] or hashes != data["fixed"]["bank_calendar_sha256"]:
        raise ValueError("cash rate or settlement inputs changed")
    bank = bank_calendar(BROKER)
    LOCAL.mkdir(parents=True,exist_ok=True)
    cases = {}
    for cost in COSTS:
        previous = tuple(data[n]["costs"][cost]["long"] for n in ("fixed","cap","frontier","core"))
        if primary_reviews(previous[1],previous[2]) != review:
            raise ValueError("prior unscaled composition differs by cost")
        cases[cost] = play(cost,previous,(dates,panel,context),plans,bank,curve)
    output = {"holdout_2026_opened":False,"price_archive_sha256":ARCHIVE_SHA256,"bank_dates_sha256":hashes,
              "interest_sha256":curve_sha,"calibration_sha256_lf":checked_json(OUT/"CALIBRATION.json")[1],
              "qualification":summarize_qualification(cases),"cases":cases}
    (LOCAL/"METRICS.json").write_bytes(serialize(output))
    if options.turn_id:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",options.turn_id)))


if __name__ == "__main__":
    main()
