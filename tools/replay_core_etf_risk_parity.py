"""Test the fixed C2 allocations and ETFs on a common, tradable risk budget."""
import argparse
from collections import defaultdict
from csv import writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from io import TextIOWrapper
import json
from math import log, sqrt
from statistics import covariance, median, stdev

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_long_history import (
    ARMS, COMMON, ETF_WEIGHTS, LOCAL as SOURCE_LOCAL, OUT as SOURCE_OUT,
    early_curve, estimated_risk, month_inputs, prepare_market, strategy, summarize_windows, year_span,
)
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json, path_statistics
from tools.replay_weight_risk_frontier import MonthlyBand

TASK = "us-approved-core-etf-risk-parity-20261120"
OUT = ROOT / "RESULTS" / TASK
LOCAL = ROOT / "DATA" / "local" / TASK
EXCLUDED = tuple(f"{name}__EXCLUDE__LLY" for name in ARMS)
NAMES = (*ARMS, *EXCLUDED, "EQUAL_MONTHLY", "ETF_HALF", *BENCHMARKS)
ZERO, ONE = D(0), D(1)
TARGET_MAX, VOL_TOL = D(".20"), D(".01")
CASH_AND_STOCK_FIELDS = (
    "orders", "filled_orders", "commission", "section31", "slippage", "yearly_two_way_turnover",
    "avg_exposure", "cash_ratio", "avg_buying_power", "max_largest", "execution_status",
)


def matched_budget(risk):
    observed = {name: D(str(sigma)) for name, sigma in risk.items()}
    if any(sigma <= ZERO for sigma in observed.values()):
        raise ValueError("sleeves need positive estimated volatility")
    target = min(TARGET_MAX, min(observed.values()))
    return target, {name: min(ONE, target / sigma) for name, sigma in observed.items()}


def rolling_months(nav, horizon):
    monthly = {}
    for day, value in nav.items():
        monthly[day.strftime("%Y-%m")] = value
    dates = list(monthly)
    funded = [CAPITAL, *monthly.values()]
    return {dates[i - 1]: funded[i] / funded[i - horizon] - ONE for i in range(horizon, len(funded))}


def rolling_audit(roll):
    values = list(roll.values())
    return {"count": len(values), "median": median(values) if values else None,
            "positive_ratio": D(sum(v > ZERO for v in values)) / len(values) if values else None,
            "worst": min(values) if values else None, "returns": roll}


def market_covariance(sessions, panel, context, calendar):
    result = {}
    for day in calendar:
        i = context[day]["i"]
        names = (*context[day]["eligible"], "SPY")
        inputs = [panel[s][i-127:i] for s in names]
        if any(len(bars) != 127 or any(x is None for x in bars) for bars in inputs):
            raise ValueError(f"insufficient prior completed prices: {day}")
        samples = [[log(float(b.close / a.close)) for a,b in zip(seq,seq[1:])] for seq in inputs]
        estimate = [[covariance(a,b) for b in samples] for a in samples]
        result[day] = {"asof": sessions[i-1], "symbols": names, "cov": estimate}
    return result


def raw_weights(name, row, marks):
    if name in BENCHMARKS:
        return {name: ONE}
    if name == "ETF_HALF":
        return ETF_WEIGHTS.copy()
    if row.get("allocation", {}).get("skipped_month", False):
        if row["tickets"] or row["executions"]:
            raise ValueError("skipped original month contains trades")
        values = {s: q * marks[s] for s,q in row["positions"].items() if q}
    else:
        values = {s: D(q) for s,q in row["targets"].items() if q}
    total = sum(values.values(),ZERO)
    if total <= ZERO:
        raise ValueError("no composition available for common risk sizing")
    return {s:q/total for s,q in values.items()}


def budget_calendar(monthly, estimates, observations):
    result = {}
    for day in monthly:
        item = estimates[day]
        risk = {}
        for name, weights in observations[day].items():
            if not set(weights) <= set(item["symbols"]) or item["asof"] >= day:
                raise ValueError("risk source contains unavailable data")
            risk[name] = estimated_risk(weights, item["cov"], item["symbols"]) * sqrt(252)
        if set(risk) != set(NAMES):
            raise ValueError("paired inputs are incomplete")
        target, scales = matched_budget(risk)
        weights = {n:{s:q*scales[n] for s,q in observations[day][n].items()} for n in NAMES}
        for name, w in weights.items():
            fitted = estimated_risk(w,item["cov"],item["symbols"])*sqrt(252)
            if abs(fitted-float(target))>1e-11 or sum(w.values(),ZERO)>ONE+D("1e-24"):
                raise ValueError("common preopen risk was not exactly matched")
        result[day] = {"asof":item["asof"],"risk_target":target,"unscaled_sigmas":risk,
                       "exposure_targets":scales,"desired_weights":weights}
    return result


def scaled_policy(name, plan):
    chosen = {}

    def policy(day, info, previous, positions, review):
        nonlocal chosen
        if review:
            chosen=plan[day]["desired_weights"][name]
        return tuple(chosen), {}, chosen, {}

    return policy


def summarize(paths, stock):
    account = {"turnover_and_cash": {k:stock[k] for k in CASH_AND_STOCK_FIELDS}, "modes":{}}
    for variant, nav in paths.items():
        periods = summarize_windows(nav)
        risk = path_statistics(nav)
        for label, p in periods.items():
            if label=="full":
                p["volatility"]=risk["volatility"]
                continue
            parts=tuple(map(int,label.split("-")))
            eligible=[value for day,value in nav.items() if parts[0]<=day.year<=parts[-1]]
            before=D(p["opening_nav"])
            returns=[float(b/a-ONE) for a,b in zip([before,*eligible],eligible)]
            p["volatility"]=stdev(returns)*sqrt(252)
        account["modes"][variant]={"periods":periods,"risk":risk,
                                  "rolling":{str(n):rolling_audit(rolling_months(nav,n)) for n in (12,36)}}
    return account


def check_prior(cost, source, monthly, context):
    metadata=source["ledger"]
    path=SOURCE_LOCAL/metadata["file"]
    if digest(path)!=metadata["sha256"]:
        raise ValueError("original line ledger SHA differs from prior verified source")
    traces=defaultdict(lambda: {"zero":{},"net":{}})
    observations=defaultdict(dict)
    with gzip_open(path,"rb") as file:
        for line in file:
            r=json.loads(line)
            key=r["account"]
            if key not in NAMES:
                continue
            day=date.fromisoformat(r["day"])
            if day not in context or not date.fromisoformat(r["asof"])<day:
                raise ValueError("original execution path is not point-in-time")
            trace=traces[key]
            trace["zero"][day],trace["net"][day]=D(r["nav"]),D(r["nav_net"])
            if day in monthly:
                observations[day][key]=raw_weights(key,r,context[day]["marks"])
    accounts={}
    for name, trace in traces.items():
        if tuple(trace["zero"])!=tuple(context):
            raise ValueError(f"original row coverage mismatch: {cost} {name}")
        account=source["accounts"][name]
        c=summarize(trace,account["stock"])
        for variant in ("zero","net"):
            old=account["performance"][variant]["slices"]["full"]
            summary=c["modes"][variant]["periods"]["full"]
            for key in ("end_nav","cagr","mdd"):
                if summary[key]!=D(old[key]):
                    raise ValueError(f"prior complete outcome differs: {cost} {name} {key}")
        accounts[name]=c
    return accounts,traces,observations


def comparisons(accounts):
    output = {}
    contenders = (*ARMS,*EXCLUDED,"EQUAL_MONTHLY")
    refs = (*BENCHMARKS,"ETF_HALF")
    for mode in ("unscaled","matched"):
        output[mode] = {}
        for name in contenders:
            a=accounts[mode][name]["modes"]["net"]
            candidates={}
            for ref in refs:
                b=accounts[mode][ref]["modes"]["net"]
                pairs={}
                for label,x in a["periods"].items():
                    y=b["periods"][label]
                    gap=D(str(x["volatility"]))-D(str(y["volatility"]))
                    pairs[label] = {"net_cagr_gap":x["cagr"]-y["cagr"],"mdd_gap":x["mdd"]-y["mdd"],
                                    "realized_volatility_gap":gap,"within_realized_tolerance":abs(gap)<=VOL_TOL}
                rolling={}
                for n in ("12","36"):
                    aa,bb=a["rolling"][n]["returns"],b["rolling"][n]["returns"]
                    if aa.keys()!=bb.keys():
                        raise ValueError("rolling calendars do not match")
                    rolling[n]=rolling_audit({d:aa[d]-bb[d] for d in aa})
                candidates[ref]={"periods":pairs,"rolling_net_gap":rolling}
            full=a["periods"]["full"]
            max_gap=min(candidates[b]["periods"]["full"]["net_cagr_gap"] for b in BENCHMARKS)
            boundary=full["volatility"]<=.25 and full["mdd"]>=D("-.30")
            at_risk=all(candidates[b]["periods"]["full"]["within_realized_tolerance"] for b in BENCHMARKS)
            output[mode][name]={"paired":candidates,"min_gap_to_three":max_gap,
                                "absolute_exploratory_budget":boundary,
                                "raw_gate":mode=="unscaled" and max_gap>ZERO and boundary,
                                "matched_all_three_realized_gate":mode=="matched" and max_gap>ZERO and at_risk}
    return output


def archive_rolling(path, cases, paired):
    count = 0
    with (path.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,compresslevel=5,mtime=0) as packed,
          TextIOWrapper(packed,encoding="utf-8",newline="") as stream):
        table = writer(stream,lineterminator="\n")
        table.writerow(("scope","account","benchmark","return_mode","months","end_month","net_return_or_difference"))
        for scope, accounts in cases.items():
            for name, account in accounts.items():
                for variant, value in account["modes"].items():
                    for horizon, metrics in value["rolling"].items():
                        for month, result in metrics.pop("returns").items():
                            table.writerow((scope,name,"",variant,horizon,month,result))
                            count += 1
            for name, item in paired[scope].items():
                for ref, comparison in item["paired"].items():
                    for horizon, metrics in comparison["rolling_net_gap"].items():
                        for month, result in metrics.pop("returns").items():
                            table.writerow((scope,name,ref,"net_gap",horizon,month,result))
                            count += 1
    return {"file":path.name,"sha256":digest(path),"rows":count}


def run_window(cost, key, source, sessions, panel, context, bank, curve, estimates, prior_matrices):
    monthly=fixed_calendar(tuple(context),"month")
    raw, raw_nav, observation=check_prior(cost,source,monthly,context)
    cases={"unscaled":raw,"matched":{}}
    paths={"unscaled":raw_nav,"matched":{}}
    local_cash={"unscaled":{},"matched":{}}
    identities={"unscaled":{n:{"type":"REUSED_EXACT","predecessor_ledger_sha256":source["ledger"]["sha256"],
                                "predecessor_ledger":source["ledger"]["file"],"account":n}
                            for n in raw},"matched":{}}
    source_name=f"{key}_{cost}"
    target_file=LOCAL/f"NEW_ACCOUNT_LEDGER_{source_name}.jsonl.gz"
    curve_file=LOCAL/f"ALL_NAV_{source_name}.csv.gz"
    execution=last_execution_day(sessions,bank)
    args=(sessions,panel,bank,{}, {min(context):{}}, HISTORICAL,context,{},execution)
    new_rows=0
    fills=0
    with target_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,compresslevel=5,mtime=0) as ledger:
        def simulate(n,mode,policy,*,band=False):
            nonlocal new_rows, fills
            rows=replay("prototype",SCENARIOS[cost],*args,policy=policy,rebalance_calendar=monthly,
                        allocation=MonthlyBand() if band else None)
            allowed=(n,) if n in BENCHMARKS else tuple(s for s in HISTORICAL if s!="LLY" or n not in EXCLUDED)
            audit=audit_daily(rows,panel,context,allowed)
            summary=stats(rows,year_span(rows[0]["day"], rows[-1]["day"].year))
            summary["filled_orders"]=sum(f["shares"]!=0 for r in rows for f in r["executions"])
            fresh=[json.loads(serialize(r)) for r in rows]
            cash,bridge=expected_cash_rows(fresh,summary,start=min(context),market_days=len(context),symbols=allowed)
            values,interest=overlay(cash,curve,lambda _:None)
            trace={v:{r["day"]:r["nav"] for r in values[v]} for v in ("zero","net")}
            cases[mode][n]=summarize(trace,summary)
            if cases[mode][n]["modes"]["zero"]["periods"]["full"]["cagr"]!=summary["cagr"]:
                raise ValueError("independent valuation path differs from cash/stock ledger")
            paths[mode][n]=trace
            local_cash[mode][n]={"cash_bridge":bridge,"stock_audit":audit,
                              "annual_net_interest":{y:item["net_interest"] for y,item in interest.items()}}
            identities[mode][n]={"type":"THIS_RUN","local_ledger":target_file.name,"account":n}
            new_rows+=len(rows)
            fills+=summary["filled_orders"]
            for r in rows:
                ledger.write(serialize({"scope":mode,"account":n,"nav_net":trace["net"][r["day"]],**r}))
            return rows

        for name in EXCLUDED:
            if name in raw:
                continue
            arm=name.split("__EXCLUDE__")[0]
            rows=simulate(name,"unscaled",strategy(arm,prior_matrices,excluded="LLY"),
                          band=arm in ("INV_BAND","COV_BAND"))
            for row in rows:
                d=row["day"]
                if d in monthly:
                    observation[d][name]=raw_weights(name,row,context[d]["marks"])
        plan=budget_calendar(monthly,estimates,observation)
        for name in NAMES:
            simulate(name,"matched",scaled_policy(name,plan))

    with (curve_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,compresslevel=5,mtime=0) as packed,
          TextIOWrapper(packed,encoding="utf-8",newline="") as stream):
        table=writer(stream,lineterminator="\n")
        table.writerow(("scope","account","valuation_date_us","nav_zero_usd","nav_conservative_interest_usd"))
        for mode in ("unscaled","matched"):
            for name in NAMES:
                for d in context:
                    table.writerow((mode,name,d,paths[mode][name]["zero"][d],paths[mode][name]["net"][d]))
    paired=comparisons(cases)
    rolling_file=archive_rolling(LOCAL/f"ROLLING_{source_name}.csv.gz",cases,paired)
    output={"accounts":cases,"comparisons":paired,"account_identity":identities,"rolling_archive":rolling_file,
            "new_cash_reconciliation":local_cash,"sizing":{d.isoformat():x for d,x in plan.items()},
            "first_day":min(context),"last_day":max(context),"market_days":len(context),
            "new_ledger":{"file":target_file.name,"sha256":digest(target_file),"rows":new_rows,"fills":fills},
            "all_nav":{"file":curve_file.name,"sha256":digest(curve_file),"rows":len(context)*len(NAMES)*2}}
    for mode in ("unscaled","matched"):
        flat=[f"{n}={cases[mode][n]['modes']['net']['periods']['full']['cagr']:.2%}" for n in NAMES]
        print(key,cost,mode," ".join(flat),flush=True)
    return output


def run():
    if digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("historical price input differs")
    prior, sha=checked_json(SOURCE_OUT/"METRICS.json")
    if prior["holdout_2026_opened"]:
        raise ValueError("predecessor includes sealed observations")
    dates,panel,full,_,_=prepare_market()
    if prior["first_session"]!=min(full).isoformat() or prior["last_session"]!=max(full).isoformat():
        raise ValueError("full historical dates differ")
    hashes={n:digest(BROKER/n) for n in prior["bank_calendar_sha256"]}
    if hashes!=prior["bank_calendar_sha256"]:
        raise ValueError("predecessor bank calendar differs")
    curve,rate_sha=early_curve()
    if rate_sha!=prior["early_treasury_sha256"]:
        raise ValueError("predecessor risk-free history differs")
    monthly=fixed_calendar(tuple(full),"month")
    estimates=market_covariance(dates,panel,full,monthly)
    allocation_cov=month_inputs(dates,panel,full,monthly)
    bank=bank_calendar(BROKER)
    LOCAL.mkdir(parents=True,exist_ok=True)
    output={"holdout_2026_opened":False,"predecessor_metrics_sha256_lf":sha,
            "price_archive_sha256":ARCHIVE_SHA256,"earlier_interest_sha256_lf":rate_sha,
            "bank_calendar_sha256":hashes,"market_history":prior["eligible_history"],"costs":{}}
    for cost in COSTS:
        output["costs"][cost]={}
        for key,first in (("long",min(full)),("all_seven",date.fromisoformat(prior["all_seven_start"])),("restart",COMMON)):
            context={d:x for d,x in full.items() if d>=first}
            source=prior["costs"][cost][key]
            output["costs"][cost][key]=run_window(cost,key,source,dates,panel,context,bank,curve,estimates,allocation_cov)
    (LOCAL/"METRICS.json").write_bytes(serialize(output))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--turn-id")
    modes.add_argument("--reproduce-closed",action="store_true")
    args=parser.parse_args()
    if args.turn_id:
        (OUT/"NATIVE_START.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",args.turn_id)))
    elif not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed research required for reproduction")
    run()
    if args.turn_id:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",args.turn_id)))


if __name__=="__main__":
    main()
