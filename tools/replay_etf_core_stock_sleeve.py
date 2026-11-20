"""Audit the 15% stock sleeve against a fixed QQQ/SMH core."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gz
from io import TextIOWrapper
import json
from math import sqrt
from statistics import mean

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_long_history import (
    COMMON, contribution, early_curve, estimated_risk, event_marks, prepare_market, year_span,
)
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import (
    LOCAL as SOURCE_LOCAL, OUT as SOURCE_OUT, VOL_TOL, archive_rolling, market_covariance,
    matched_budget, rolling_audit, scaled_policy, summarize,
)
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_portfolio_prototype import SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json

TASK = "us-approved-etf-core-stock-sleeve-20261120"
OUT = ROOT / "RESULTS" / TASK
LOCAL = ROOT / "DATA" / "local" / TASK
STOCKS = ("LLY", "ETN", "VRT", "BNTX", "AMGN")
CORE = ("QQQ","SMH")
BASES = ("ETF_HALF", *BENCHMARKS)
ARMS = ("FIXED", "CONDITIONAL", "FIXED_EX_LLY", "CONDITIONAL_EX_LLY")
NAMES = (*BASES, *ARMS)
ZERO, ONE, PER_STOCK = D(0), D(1), D(".03")


def condition_passes(stock, core):
    return stock > max(ZERO, core)


def sleeve_weights(eligible, *, exclude_lly=False):
    selected = {s: PER_STOCK for s in STOCKS if s in eligible and not (s == "LLY" and exclude_lly)}
    weight = (ONE - sum(selected.values(), ZERO)) / 2
    return {"QQQ":weight, "SMH":weight, **selected}


def decisions(calendar, dates, panel, context):
    result = {}
    for day in calendar:
        index = context[day]["i"]
        eligible = [s for s in STOCKS if s in context[day]["eligible"]]
        ratios = {}
        for name in (*CORE,*eligible):
            previous,first = panel[name][index-1],panel[name][index-64]
            if not first or not previous:
                raise ValueError("available stock lacks 63 completed returns")
            ratios[name] = previous.close / first.close - ONE
        ref = sum(ratios[s] for s in CORE) / 2
        passed = [s for s in eligible if condition_passes(ratios[s], ref)]
        result[day] = {
            "asof":dates[index-1], "core_return_63d":ref, "eligible":eligible,"passed":passed,
            "return_63d":ratios, "desired_weights":{
                "ETF_HALF":sleeve_weights(()),
                **{b:{b:ONE} for b in BENCHMARKS},
                "FIXED":sleeve_weights(eligible),
                "CONDITIONAL":sleeve_weights(passed),
                "FIXED_EX_LLY":sleeve_weights(eligible,exclude_lly=True),
                "CONDITIONAL_EX_LLY":sleeve_weights(passed,exclude_lly=True),
            },
        }
    return result


def common_risk(signals, estimates):
    plan = {}
    for day, source in signals.items():
        fit = estimates[day]
        weights = source["desired_weights"]
        if fit["asof"]!=source["asof"] or not fit["asof"]<day:
            raise ValueError("risk and stock signal clocks differ")
        annual = {n:estimated_risk(w,fit["cov"],fit["symbols"])*sqrt(252) for n,w in weights.items()}
        target, scales = matched_budget(annual)
        scaled = {n:{s:weight*scales[n] for s,weight in w.items()} for n,w in weights.items()}
        for name,w in scaled.items():
            projected = estimated_risk(w,fit["cov"],fit["symbols"])*sqrt(252)
            if abs(projected-float(target))>1e-11 or sum(w.values())>ONE+D("1e-24"):
                raise ValueError(f"invalid shared risk sizing on {day}: {name}")
        plan[day] = {"asof":fit["asof"],"risk_target":target,"unscaled_sigmas":annual,
                     "exposure_targets":scales,"desired_weights":scaled}
    return plan


def reuse_original(source, context):
    nav_source=source["all_nav"]
    path=SOURCE_LOCAL/nav_source["file"]
    if digest(path)!=nav_source["sha256"]:
        raise ValueError("predecessor NAV digest mismatch")
    nav=defaultdict(lambda: {"zero":{},"net":{}})
    with gz(path,"rt",encoding="utf-8",newline="") as stream:
        for row in DictReader(stream):
            name=row["account"]
            if row["scope"]=="unscaled" and name in BASES:
                day=date.fromisoformat(row["valuation_date_us"])
                nav[name]["zero"][day]=D(row["nav_zero_usd"])
                nav[name]["net"][day]=D(row["nav_conservative_interest_usd"])
    if set(nav)!=set(BASES) or any(tuple(x["net"])!=tuple(context) for x in nav.values()):
        raise ValueError("predecessor baseline dates differ")
    accounts={}
    identities={}
    for name, paths in nav.items():
        original=source["accounts"]["unscaled"][name]
        stats_map=original["turnover_and_cash"]
        item=summarize(paths,stats_map)
        for mode in ("zero","net"):
            snapshot=item["modes"][mode]["periods"]["full"]
            old=original["modes"][mode]["periods"]["full"]
            for measure in ("end_nav","cagr","mdd"):
                if snapshot[measure]!=D(old[measure]):
                    raise ValueError(f"raw baseline failed exact parity: {name} {measure}")
        item["stock_sleeve"]={"mean_realized":ZERO,"maximum_realized":ZERO}
        accounts[name]=item
        identities[name]={"type":"REUSED_EXACT","file":path.name,"sha256":nav_source["sha256"],
                          "prior_account_identity":source["account_identity"]["unscaled"][name]}
    return accounts,nav,identities


def compare(cases):
    result = {}
    refs = {n:BASES for n in ARMS}
    refs["CONDITIONAL"] = (*BASES,"FIXED")
    refs["CONDITIONAL_EX_LLY"] = (*BASES,"FIXED_EX_LLY")
    for scope, accounts in cases.items():
        result[scope] = {}
        for name, benchmarks in refs.items():
            a=accounts[name]["modes"]["net"]
            paired={}
            for base in benchmarks:
                b=accounts[base]["modes"]["net"]
                periods={}
                for label,x in a["periods"].items():
                    y=b["periods"][label]
                    gap=D(str(x["volatility"]))-D(str(y["volatility"]))
                    periods[label]={"net_cagr_gap":x["cagr"]-y["cagr"],"mdd_gap":x["mdd"]-y["mdd"],
                                    "realized_volatility_gap":gap,"within_realized_tolerance":abs(gap)<=VOL_TOL}
                rolling={}
                for months in ("12","36"):
                    aa,bb=a["rolling"][months]["returns"],b["rolling"][months]["returns"]
                    if aa.keys()!=bb.keys():
                        raise ValueError("rolling calendars differ")
                    rolling[months]=rolling_audit({d:aa[d]-bb[d] for d in aa})
                paired[base]={"periods":periods,"rolling_net_gap":rolling}
            peak=a["periods"]["full"]
            higher=all(paired[r]["periods"]["full"]["net_cagr_gap"]>0 for r in BENCHMARKS)
            same=all(paired[r]["periods"]["full"]["within_realized_tolerance"] for r in BENCHMARKS)
            result[scope][name]={"paired":paired,
                "absolute_pass":scope=="unscaled" and higher and peak["volatility"]<=.25 and peak["mdd"]>=D("-.30"),
                "matched_three_pass":scope=="matched" and higher and same}
    return result


def window_run(cost,key,source,dates,panel,context,bank,curve,estimates,signals):
    calendar=fixed_calendar(tuple(context),"month")
    signals={d:signals[d] for d in calendar}
    plan=common_risk(signals,estimates)
    raw,traces,ids=reuse_original(source,context)
    cases={"unscaled":raw,"matched":{}}
    nav={"unscaled":traces,"matched":{}}
    identity={"unscaled":ids,"matched":{}}
    audit={"unscaled":{},"matched":{}}
    event_calendar=event_marks(panel,context)
    spy_up={d:panel["SPY"][i["i"]].close>=panel["SPY"][i["i"]-1].close for d,i in context.items()}
    args=(dates,panel,bank,{}, {min(context):{}}, HISTORICAL,context,{},last_execution_day(dates,bank))
    suffix=f"{key.upper()}_{cost}"
    accounts_file=LOCAL/f"NEW_LEDGER_{suffix}.jsonl.gz"
    nav_file=LOCAL/f"NAV_{suffix}.csv.gz"
    executions=0
    with accounts_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,compresslevel=5,mtime=0) as archive:
        for scope, names, policy_input in (("unscaled",ARMS,signals),("matched",NAMES,plan)):
            for name in names:
                rows=replay("prototype",SCENARIOS[cost],*args,policy=scaled_policy(name,policy_input),
                            rebalance_calendar=calendar)
                allowed=((name,) if name in BENCHMARKS else CORE if name=="ETF_HALF"
                         else tuple(s for s in HISTORICAL if s!="LLY" or not name.endswith("EX_LLY")))
                verified=audit_daily(rows,panel,context,allowed)
                stock=stats(rows,year_span(min(context),max(context).year))
                stock["filled_orders"]=sum(f["shares"]!=0 for row in rows for f in row["executions"])
                executions+=stock["filled_orders"]
                raw_rows=[json.loads(serialize(r)) for r in rows]
                balances,cash_proof=expected_cash_rows(raw_rows,stock,start=min(context),market_days=len(context),symbols=allowed)
                values,interest=overlay(balances,curve,lambda _:None)
                path={v:{r["day"]:r["nav"] for r in values[v]} for v in ("zero","net")}
                facts=summarize(path,stock)
                exposure=[]
                for r in rows:
                    d=r["day"]
                    pos=r["positions"]
                    real=sum((pos[s]*panel[s][context[d]["i"]].close for s in STOCKS if pos.get(s)),ZERO)/r["nav"]
                    exposure.append(real)
                    if sum((r["targets"].get(s,ZERO) for s in STOCKS),ZERO)>D(".15")+D("1e-24"):
                        raise ValueError("stock sleeve breached the 15% decision ceiling")
                    if scope=="unscaled" and abs(sum(r["targets"].values(),ZERO)-ONE)>D("1e-24"):
                        raise ValueError("unscaled sleeve lost its common gross target")
                    archive.write(serialize({"scope":scope,"account":name,"nav_net":path["net"][d],**r}))
                facts["stock_sleeve"]={"mean_realized":mean(exposure),"maximum_realized":max(exposure)}
                cases[scope][name]=facts
                nav[scope][name]=path
                audit[scope][name]={"stock_reconciliation":verified,"cash_bridge":cash_proof,
                    "annual_net_interest":{y:i["net_interest"] for y,i in interest.items()},
                    "pnl":contribution(rows,path["net"],spy_up,event_calendar)}
                identity[scope][name]={"type":"THIS_RUN","file":accounts_file.name,"account":name}
        created=(len(ARMS)+len(NAMES))*len(context)
    with (nav_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,compresslevel=5,mtime=0) as packed,
          TextIOWrapper(packed,encoding="utf-8",newline="") as stream):
        csv=writer(stream,lineterminator="\n")
        csv.writerow(("scope","account","valuation_date_us","nav_zero_usd","nav_net_usd"))
        for scope, paths in nav.items():
            for name in NAMES:
                for d in context:
                    csv.writerow((scope,name,d,paths[name]["zero"][d],paths[name]["net"][d]))
    effects=compare(cases)
    rolling=archive_rolling(LOCAL/f"ROLLING_{suffix}.csv.gz",cases,effects)
    for scope, group in cases.items():
        print(key,cost,scope," ".join(f"{n}={group[n]['modes']['net']['periods']['full']['cagr']:.3%}" for n in NAMES),flush=True)
    return {"accounts":cases,"pair_effects":effects,"reconciliations":audit,"identity":identity,
            "days":len(context),"first":min(context),"last":max(context),"event_calendar":event_calendar,
            "monthly_signals":{str(d):x for d,x in signals.items()},"monthly_risk":{str(d):x for d,x in plan.items()},
            "new_ledger":{"file":accounts_file.name,"sha256":digest(accounts_file),"rows":created,"fills":executions},
            "nav":{"file":nav_file.name,"sha256":digest(nav_file),"rows":len(context)*len(NAMES)*2},
            "rolling":rolling}


def run():
    if digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("known adjusted archive hash changed")
    previous, prior_sha=checked_json(SOURCE_OUT/"METRICS.json")
    if previous["holdout_2026_opened"]:
        raise ValueError("predecessor includes sealed prices")
    dates,panel,full,_,_=prepare_market()
    hashes={name:digest(BROKER/name) for name in previous["bank_calendar_sha256"]}
    if hashes!=previous["bank_calendar_sha256"]:
        raise ValueError("bank calendar changed")
    curve,rate_sha=early_curve()
    if rate_sha!=previous["earlier_interest_sha256_lf"]:
        raise ValueError("prior tax/interest window hash differs")
    bank=bank_calendar(BROKER)
    months=fixed_calendar(tuple(full),"month")
    estimates=market_covariance(dates,panel,full,months)
    signals=decisions(months,dates,panel,full)
    LOCAL.mkdir(parents=True,exist_ok=True)
    output={"holdout_2026_opened":False,"predecessor_metrics_sha256_lf":prior_sha,
            "price_archive_sha256":ARCHIVE_SHA256,"bank_calendar_sha256":hashes,
            "market_history":previous["market_history"],"interest_sha256":rate_sha,"costs":{}}
    for cost in COSTS:
        output["costs"][cost]={}
        for window in ("long","all_seven","restart"):
            source=previous["costs"][cost][window]
            first=date.fromisoformat(source["first_day"])
            if window=="restart" and first<COMMON:
                raise ValueError("restart historical clock is incorrect")
            context={d:info for d,info in full.items() if d>=first}
            output["costs"][cost][window]=window_run(cost,window,source,dates,panel,context,bank,curve,estimates,signals)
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
