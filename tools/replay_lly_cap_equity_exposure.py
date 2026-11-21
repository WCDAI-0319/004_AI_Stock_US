"""Measure the existing 75%-and-five-closes overlay on two fixed portfolios."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from io import TextIOWrapper
import json

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_etf_frontier import (
    OUT as FRONTIER, SCOPES, WINDOWS, classify_pair, daily_record, mechanics, verified,
)
from tools.replay_approved_lly_cap import LOCAL as CAP_LOCAL, OUT as CAP_OUT
from tools.replay_approved_long_history import early_curve, event_marks, prepare_market, year_span
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import summarize
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import (
    ARMS, checked_json, market_signals, reentry_audit, risk_path,
)

OUT = ROOT/"RESULTS/us-lly-cap-equity-exposure-cash-20261121"
LOCAL = ROOT/"DATA/local"/OUT.name
FAMILIES = {"CAP":"EQUAL_CAP","ETF":"SMH70_INV"}
ZERO, ONE, LIMIT = D(0), D(1), D(".01")


def scaled_weights(weights, factor):
    if not ZERO <= factor <= ONE:
        raise ValueError("long-only exposure must be between zero and one")
    return {s:w*factor for s,w in weights.items()}


def static_factor(gross_and_scale):
    values=list(gross_and_scale)
    return sum(w*s for w,s in values) / sum(w for w,_ in values)


def base_reviews(previous, frontier, scope, family):
    if family=="CAP":
        return {day:row["target_weights"]
                for day,row in previous["reviews"][scope]["EQUAL_CAP"].items()}
    return {day:row["desired_weights"]["SMH70_INV"]
            for day,row in frontier["plans"][scope].items()}


def daily_weights(base, days):
    weights=None
    for day in days:
        values=base.get(day.isoformat())
        if values is not None:
            weights={s:D(v) for s,v in values.items()}
        if weights is None:
            raise ValueError("initial day lacks previously audited portfolio weights")
        yield day,weights


def calibrate(previous, frontier, states):
    training_days=[d for d in states if d.year<=2021]
    result={}
    for scope in SCOPES:
        result[scope]={}
        for family in FAMILIES:
            base=base_reviews(previous,frontier,scope,family)
            observations=[(sum(weights.values()),states[d]["scale"])
                          for d,weights in daily_weights(base,training_days)]
            result[scope][family]={"static_scale":static_factor(observations),
                "training_start":training_days[0],"training_end":training_days[-1],
                "sessions":len(training_days),"reduced_sessions":sum(f<ONE for _,f in observations)}
    return result


def overlay_policy(base, factors):
    weights={}
    def policy(day, info, previous, positions, review):
        nonlocal weights
        if review:
            weights={s:D(w) for s,w in base[day.isoformat()].items()}
        goal=scaled_weights(weights,factors[day])
        return tuple(goal),{},goal,{"exposure_factor":factors[day]}
    return policy


def event_returns(nav, events):
    result=[]
    for ev in events:
        if ev["status"]!="COMPLETE":
            continue
        base=nav[ev["pre_trigger_close"]] if ev["pre_trigger_close"] is not None else CAPITAL
        result.append({"start":ev["start"],"trough":ev["trough"],"end":ev["end"],
            "drop":nav[ev["trough"]]/base-ONE,"rebound":nav[ev["end"]]/nav[ev["trough"]]-ONE})
    return result


def market_cause(nav, states, panel, context):
    groups={"reduced_spy_up":ONE,"reduced_spy_down":ONE,"full":ONE}
    counts=dict.fromkeys(groups,0)
    previous=CAPITAL
    for day,value in nav.items():
        i=context[day]["i"]
        if states[day]["scale"]==ONE:
            regime="full"
        else:
            regime="reduced_spy_up" if panel["SPY"][i].close>=panel["SPY"][i-1].close else "reduced_spy_down"
        groups[regime]*=value/previous
        counts[regime]+=1
        previous=value
    return {"compounded":{n:v-ONE for n,v in groups.items()},"sessions":counts}


def layer_comparison(dynamic, control, dexp, cexp):
    result=classify_pair(dynamic,control)
    gap=D(dexp)-D(cexp)
    result["dynamic_minus_static_exposure"]=gap
    result["timing_comparable"]=result["risk_comparable"] and abs(gap)<=LIMIT
    return result


def read_prior(source, context, selected):
    path=verified(CAP_LOCAL, source["nav"])
    nav=defaultdict(lambda:{"zero":{},"net":{}})
    with gzip_open(path,"rt",encoding="utf-8",newline="") as stream:
        for row in DictReader(stream):
            scope,name=row["scope"],row["account"]
            if name not in selected:
                continue
            day=date.fromisoformat(row["date"])
            record=nav[scope,name]
            if day in record["net"]:
                raise ValueError("duplicate session in capped study")
            for mode in record:
                record[mode][day]=D(row[f"nav_{mode}_usd"])
    accounts={(s,n):source["accounts"][s][n] for s in SCOPES for n in selected}
    for key,account in accounts.items():
        for mode,values in nav[key].items():
            end=account["modes"][mode]["periods"]["full"]["end_nav"]
            if tuple(values)!=tuple(context) or values[max(context)]!=D(end):
                raise ValueError("reused capped-study valuation identity mismatch")
    return dict(nav),accounts


def play(cost,window,source,frontier,dates,panel,context,bank,curve,states,proof_inputs,calibration):
    selected={*FAMILIES.values(),*BENCHMARKS}
    nav,accounts=read_prior(source,context,selected)
    daily_stats={s:{k:source["cash_day_summary"][s][k] for k in selected} for s in SCOPES}
    cal=fixed_calendar(tuple(context),"month")
    args=(dates,panel,bank,{}, {min(context):{}}, HISTORICAL,context,{},last_execution_day(dates,bank))
    ledger=LOCAL/f"LEDGER_{window}_{cost}.jsonl.gz"
    nav_file=LOCAL/f"NAV_{window}_{cost}.csv.gz"
    events=event_marks(panel,context)
    totals={"rows":0,"fills":0}
    audits,episodes,diagnostics={},{},{}
    with ledger.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as saved:
        def evaluate(name,scope,family,factors,orderbook):
            rows=replay("prototype",SCENARIOS[cost],*args,
                        policy=overlay_policy(orderbook,factors),rebalance_calendar=cal)
            allowed=HISTORICAL if family=="CAP" else ("QQQ","SMH")
            stock_audit=audit_daily(rows,panel,context,allowed)
            stock=stats(rows,year_span(min(context),max(context).year))
            stock["filled_orders"]=sum(e["shares"]!=0 for r in rows for e in r["executions"])
            raw=[json.loads(serialize(r)) for r in rows]
            balances,bridge=expected_cash_rows(raw,stock,start=min(context),market_days=len(context),symbols=allowed)
            values,net_interest=overlay(balances,curve,lambda _:None)
            times={mode:{r["day"]:r["nav"] for r in seq} for mode,seq in values.items()}
            summary=summarize(times,stock)
            for mode in summary["modes"].values():
                for row in mode["rolling"].values():
                    del row["returns"]
            accounts[scope,name]=summary
            nav[scope,name]=times
            key=f"{scope}/{name}"
            audits[key]={"position":stock_audit,"cash":bridge,
                         "interest_by_year":{y:v["net_interest"] for y,v in net_interest.items()}}
            valuation={r["day"]:daily_record(r) for r in rows}
            daily_stats[scope][name]={label:mechanics(valuation,None if label=="full" else tuple(map(int,label.split("-"))))
                                       for label in summary["modes"]["net"]["periods"]}
            if name.endswith("_75"):
                episodes[key]=reentry_audit(rows,states)
            for r,(d,base) in zip(rows,daily_weights(orderbook,context),strict=True):
                if r["day"]!=d or r["targets"]!=scaled_weights(base,factors[d]):
                    raise ValueError("funded target differs from causal reference weight")
                if r["targets"].get("LLY",ZERO)>D(".10") or r["asof"]>=d:
                    raise ValueError("LLY ceiling or causal clock violated")
                info=proof_inputs[d]
                saved.write(serialize({"scope":scope,"account":name,"nav_net":times["net"][d],
                        "signal":info,"risk_state":states[d],"base_weights":base,**r}))
            totals["rows"]+=len(rows)
            totals["fills"]+=stock["filled_orders"]

        for scope in SCOPES:
            for family,base_name in FAMILIES.items():
                book=base_reviews(source,frontier,scope,family)
                dyn,train=f"{family}_75",f"{family}_TRAIN"
                training_scale=D(calibration[scope][family]["static_scale"])
                evaluate(dyn,scope,family,{d:states[d]["scale"] for d in context},book)
                evaluate(train,scope,family,dict.fromkeys(context,training_scale),book)
                labels=("full","2022-2025") if window=="long" else ("full",)
                for label in labels:
                    goal=daily_stats[scope][dyn][label]["mean_equity_exposure"]
                    fixed=daily_stats[scope][train][label]["mean_equity_exposure"]
                    if abs(goal-fixed)<=LIMIT:
                        continue
                    nominal=D(daily_stats[scope][base_name][label]["mean_equity_exposure"])
                    fit=min(ONE,goal/nominal)
                    name=f"{family}_DIAG_{label}"
                    diagnostics[f"{scope}/{name}"]={"static_factor":fit,"period":label,
                                                "dynamic_target_actual":goal,"training_error":goal-fixed}
                    evaluate(name,scope,family,dict.fromkeys(context,fit),book)
    with nav_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as archive, \
         TextIOWrapper(archive,encoding="utf-8",newline="\n") as stream:
        csv=writer(stream,lineterminator="\n")
        csv.writerow(("scope","account","date","nav_zero_usd","nav_net_usd"))
        for (scope,n),values in nav.items():
            csv.writerows((scope,n,d,values["zero"][d],values["net"][d]) for d in context)
    effects, v34, regimes, stress = ({s:{} for s in SCOPES} for _ in range(4))
    for (scope,n),account in accounts.items():
        if n in BENCHMARKS:
            continue
        regimes[scope][n]=market_cause(nav[scope,n]["net"],states,panel,context)
        stress[scope][n]=event_returns(nav[scope,n]["net"],events)
        if "_DIAG_" in n:
            continue
        periods=account["modes"]["net"]["periods"]
        v34[scope][n]={}
        for p,a in periods.items():
            compares={b:classify_pair(a,accounts[scope,b]["modes"]["net"]["periods"][p]) for b in BENCHMARKS}
            higher=all(x["complex_minus_simple_cagr"]>0 for x in compares.values())
            v34[scope][n][p]={"compared":compares,
                "absolute_pass":scope=="unscaled" and higher and a["volatility"]<=.25 and D(a["mdd"])>=D("-.30"),
                "same_risk_screen":scope=="matched" and higher and all(x["risk_comparable"] for x in compares.values())}
        if not n.endswith("_75"):
            continue
        family=n.split("_")[0]
        options=[FAMILIES[family],f"{family}_TRAIN"]
        options.extend(key.split("/")[1] for key in diagnostics if key.startswith(f"{scope}/{family}_DIAG"))
        effects[scope][n]={}
        for other in options:
            effects[scope][n][other]={mode:{
                p:layer_comparison(x,accounts[scope,other]["modes"][mode]["periods"][p],
                 daily_stats[scope][n][p]["mean_equity_exposure"],daily_stats[scope][other][p]["mean_equity_exposure"])
                for p,x in account["modes"][mode]["periods"].items()} for mode in ("net","zero")}
    print(cost,window,len(accounts),"accounts","diagnostics",len(diagnostics),totals,flush=True)
    return {"first":min(context),"last":max(context),"days":len(context),
      "accounts":{s:{n:a for (ss,n),a in accounts.items() if ss==s} for s in SCOPES},
      "daily_mechanics":daily_stats,"effects":effects,"v34":v34,"audits":audits,"regimes":regimes,"events":stress,
      "episodes":episodes,"diagnostic_factors":diagnostics,"reused_cap_nav":source["nav"],
      "nav":{"file":nav_file.name,"sha256":digest(nav_file),"rows":len(accounts)*len(context)},
      "ledger":{"file":ledger.name,"sha256":digest(ledger),**totals}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--calibrate-only",action="store_true")
    modes.add_argument("--turn-id")
    modes.add_argument("--reproduce-closed",action="store_true")
    opt=parser.parse_args()
    if opt.turn_id:
        (OUT/"NATIVE_START.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",opt.turn_id)))
    elif not opt.calibrate_only and not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed research required for reproduction")
    prev,prev_sha=checked_json(CAP_OUT/"METRICS.json")
    frontier,frontier_sha=checked_json(FRONTIER/"METRICS.json")
    if prev["holdout_2026_opened"] or frontier["holdout_2026_opened"] or digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("source archive boundary or identity changed")
    signals,marks=market_signals()
    states=risk_path(signals,*ARMS["75_CONFIRM"])
    calibration=calibrate(prev["costs"][COSTS[0]]["long"],frontier["costs"][COSTS[0]]["long"],states)
    if opt.calibrate_only:
        print(serialize(calibration).decode().strip())
        return
    frozen=json.loads((OUT/"CALIBRATION.json").read_bytes())
    if frozen!=json.loads(serialize(calibration)):
        raise ValueError("calibration differs from frozen 2017-2021 targets")
    dates,panel,context,_,_=prepare_market()
    for d,row in context.items():
        if marks[d]["spy_close"]!=row["marks"]["SPY"] or marks[d]["asof"]!=dates[row["i"]-1].strftime("%Y%m%d"):
            raise ValueError("original trend input and approved quote history disagree")
    curve,curve_sha=early_curve()
    bank_shas={n:digest(BROKER/n) for n in prev["bank_calendar_sha256"]}
    if curve_sha!=prev["interest_sha256"] or bank_shas!=prev["bank_calendar_sha256"]:
        raise ValueError("prior rate or settlement identity mismatch")
    bank=bank_calendar(BROKER)
    LOCAL.mkdir(parents=True,exist_ok=True)
    costs={}
    for cost in COSTS:
        costs[cost]={}
        for window in WINDOWS:
            src=prev["costs"][cost][window]
            f=frontier["costs"][cost][window]
            start=next(d for d in context if d.isoformat()==src["first"])
            case={d:i for d,i in context.items() if d>=start}
            costs[cost][window]=play(cost,window,src,f,dates,panel,case,bank,curve,states,marks,frozen)
    (LOCAL/"METRICS.json").write_bytes(serialize({"holdout_2026_opened":False,"lly_cap_sha256":prev_sha,
      "frontier_sha256":frontier_sha,"price_archive_sha256":ARCHIVE_SHA256,"interest_sha256":curve_sha,
      "bank_calendar_sha256":bank_shas,"calibration":frozen,"costs":costs}))
    if opt.turn_id:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",opt.turn_id)))


if __name__=="__main__":
    main()
