"""Replay two unchanged allocations at equal equity and fixed matched-risk budgets."""
import argparse
from collections import defaultdict
from csv import writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from io import TextIOWrapper
from math import sqrt
from statistics import stdev
import json

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_etf_frontier import (
    LOCAL as FRONTIER_LOCAL, OUT as FRONTIER_OUT, SCOPES, WINDOWS, classify_pair, daily_record, mechanics, verified,
)
from tools.replay_approved_lly_cap import LOCAL as CAP_LOCAL, OUT as CAP_OUT
from tools.replay_approved_long_history import early_curve, prepare_market, year_span
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import TARGET_MAX, summarize
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_lly_cap_equity_exposure import base_reviews, daily_weights, overlay_policy, read_prior
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json

OUT=ROOT/"RESULTS/us-fixed-equity-budget-frontier-20261122"
LOCAL=ROOT/"DATA/local"/OUT.name
PRIOR=ROOT/"RESULTS/us-lly-cap-equity-exposure-cash-20261121"
FAMILIES={"CAP":"EQUAL_CAP","ETF":"SMH70_INV"}
RISK_SET=("CAP","ETF",*BENCHMARKS)
ZERO,ONE=D(0),D(1)


def normalize_weights(weights,gross):
    values={n:D(w) for n,w in weights.items()}
    total=sum(values.values(),ZERO)
    if not ZERO<total<=ONE+D("1e-24") or not ZERO<gross<=ONE:
        raise ValueError("invalid investment budget")
    return {n:w/total*gross for n,w in values.items()}


def fit_budgets(risks):
    common=min(TARGET_MAX,min(risks.values()))
    if common<=ZERO:
        raise ValueError("non-positive historical risk estimator")
    return common,{n:min(ONE,common/v) for n,v in risks.items()}


def training_stats(changes,scale=ONE):
    peak=wealth=ONE
    worst=ZERO
    for r in changes:
        wealth*=ONE+scale*r
        peak=max(peak,wealth)
        worst=min(worst,wealth/peak-ONE)
    return {"unlevered_volatility":D(str(stdev(float(r) for r in changes)*sqrt(252))),
            "proxy_max_drawdown":worst}


def _train_changes(dates,panel,context,orderbook):
    changes=[]
    for d,weights in daily_weights(orderbook,context):
        i=context[d]["i"]
        if dates[i]!=d:
            raise ValueError("signal calendar differs from historical prices")
        unit=normalize_weights(weights,ONE)
        changes.append(sum((panel[s][i].close/panel[s][i-1].close-ONE)*w for s,w in unit.items()))
    return changes


def calibrate(previous,frontier,shared_gross,dates,panel,context):
    training={d:v for d,v in context.items() if d.year<=2021}
    bases={f:base_reviews(previous,frontier,"unscaled",f) for f in FAMILIES}
    bases.update({n:{d.isoformat():{n:ONE} for d in fixed_calendar(tuple(training),"month")} for n in BENCHMARKS})
    returns={n:_train_changes(dates,panel,training,b) for n,b in bases.items()}
    unit={n:training_stats(series) for n,series in returns.items()}
    target,weights=fit_budgets({n:r["unlevered_volatility"] for n,r in unit.items()})
    return {"last_training_date":max(training),"training_sessions":len(training),"shared_exposure":shared_gross,
            "annual_volatility_ceiling":TARGET_MAX,"common_annual_volatility":target,
            "fixed_stock_budgets":weights,"training":{n:{**r,
             "fixed_budget_proxy_drawdown":training_stats(returns[n],weights[n])["proxy_max_drawdown"]}
             for n,r in unit.items()}}


def plan(case,frontier,scope,family,gross):
    return {d:normalize_weights(w,gross) for d,w in base_reviews(case,frontier,scope,family).items()}


def attribution(ledger,net):
    by_year=defaultdict(lambda:defaultdict(lambda:ZERO))
    total=defaultdict(lambda:ZERO)
    prev_net=CAPITAL
    for row in ledger:
        d=date.fromisoformat(row["day"]) if isinstance(row["day"],str) else row["day"]
        pnl={symbol:D(value) for symbol,value in row["pnl"].items()}
        pnl["CASH_INTEREST"]=net[d]-prev_net-(D(row["nav"])-D(row["prior_nav"]))
        for s,v in pnl.items():
            by_year[str(d.year)][s]+=v
            total[s]+=v
        prev_net=net[d]
    if abs(sum(total.values(),ZERO)-(next(reversed(net.values()))-CAPITAL))>D("1e-16"):
        raise ValueError("symbol and interest attribution do not tie to capital")
    return {"total":dict(total),"by_year":{y:dict(v) for y,v in by_year.items()}}


def previous_attribution(case,frontier,paths):
    output={}
    for folder,meta,base in ((CAP_LOCAL,case["ledger"],"EQUAL_CAP"),
                             (FRONTIER_LOCAL,frontier["ledger"],"SMH70_INV")):
        source=verified(folder,meta)
        collect={s:[] for s in SCOPES}
        with gzip_open(source,"rt",encoding="utf-8") as stream:
            for line in stream:
                r=json.loads(line)
                if r["account"]==base:
                    collect[r["scope"]].append(r)
        for s,rows in collect.items():
            norm="ORIG" if s=="unscaled" else "COMMON"
            name=f'{"CAP" if base=="EQUAL_CAP" else "ETF"}_{norm}'
            series=paths[name]["net"]
            if list(series)!=[date.fromisoformat(r["day"]) for r in rows] or any(
                series[date.fromisoformat(r["day"])]!=D(r["nav_net"]) for r in rows):
                raise ValueError("reused attribution does not match prior valuation")
            output[name]=attribution(rows,series)
    return output


def collect_baseline(prior,case,frontier,context):
    reused,accounts=read_prior(case,context,{*FAMILIES.values(),*BENCHMARKS})
    nav={}
    output={}
    operating={}
    for (s,n),p in reused.items():
        family=next((k for k,v in FAMILIES.items() if v==n),n)
        key=f'{family}_{"ORIG" if s=="unscaled" else "COMMON"}'
        a=accounts[s,n]
        if a!=prior["accounts"][s][n]:
            raise ValueError("baseline was not the same account in prior comparison")
        nav[key]=p
        output[key]=a
        operating[key]=case["cash_day_summary"][s][n]
    return nav,output,operating,previous_attribution(case,frontier,nav)


def comparisons(accounts):
    result={}
    for label in ("CAP_ORIG","ETF_ORIG","CAP_SAME","CAP_RISK","ETF_RISK","CAP_COMMON","ETF_COMMON"):
        a=accounts[label]["modes"]["net"]["periods"]
        family=label.split("_")[0]
        refs="RISK" if label.endswith("_RISK") else "COMMON" if label.endswith("_COMMON") else "ORIG"
        ETF_reference="ETF_ORIG" if label=="CAP_SAME" else f"ETF_{refs}"
        CAP_reference="CAP_SAME" if label=="ETF_ORIG" else f"CAP_{refs}"
        result[label]={}
        for p,stats_row in a.items():
            peers={f"{b}_{refs}" for b in BENCHMARKS} | {ETF_reference if family=="CAP" else CAP_reference}
            measured={n:classify_pair(stats_row,accounts[n]["modes"]["net"]["periods"][p]) for n in sorted(peers) if n!=label}
            gate=[measured[f"{b}_{refs}"] for b in BENCHMARKS]
            higher=all(x["complex_minus_simple_cagr"]>0 for x in gate)
            absolute={b:classify_pair(stats_row,accounts[f"{b}_ORIG"]["modes"]["net"]["periods"][p])
                      for b in BENCHMARKS}
            absolute_higher=all(x["complex_minus_simple_cagr"]>0 for x in absolute.values())
            result[label][p]={"benchmarks_and_peer":measured,"absolute_vs_unscaled":absolute,
               "absolute_pass":absolute_higher and stats_row["volatility"]<=.25 and D(stats_row["mdd"])>=D("-.30"),
               "fixed_risk_pass":refs=="RISK" and higher and all(x["risk_comparable"] for x in gate)}
    return result


def play(cost,window,prior,case,frontier,dates,panel,context,bank,curve,calibration):
    nav,accounts,operating,attributed=collect_baseline(prior,case,frontier,context)
    calendar=fixed_calendar(tuple(context),"month")
    frozen=calibration["fixed_stock_budgets"]
    candidates={"CAP_SAME":("CAP",D(calibration["shared_exposure"]))}
    candidates.update({f"{n}_RISK":(n,D(frozen[n])) for n in RISK_SET})
    args=(dates,panel,bank,{}, {min(context):{}}, HISTORICAL,context,{},last_execution_day(dates,bank))
    ledger=LOCAL/f"LEDGER_{window}_{cost}.jsonl.gz"
    nav_file=LOCAL/f"NAV_{window}_{cost}.csv.gz"
    totals={"rows":0,"fills":0}
    checks={}
    books={}
    with ledger.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as output:
        for name,(family,gross) in candidates.items():
            book=plan(case,frontier,"unscaled",family,gross) if family in FAMILIES else {
                d.isoformat():{family:gross} for d in calendar}
            books[name]=book
            rows=replay("prototype",SCENARIOS[cost],*args,
                policy=overlay_policy(book,dict.fromkeys(context,ONE)),rebalance_calendar=calendar)
            allowed=HISTORICAL if family=="CAP" else ("QQQ","SMH") if family=="ETF" else (family,)
            positions=audit_daily(rows,panel,context,allowed)
            summary=stats(rows,year_span(min(context),max(context).year))
            summary["filled_orders"]=sum(f["shares"]!=0 for row in rows for f in row["executions"])
            plain=[json.loads(serialize(r)) for r in rows]
            balances,proof=expected_cash_rows(plain,summary,start=min(context),market_days=len(context),symbols=allowed)
            values,interest=overlay(balances,curve,lambda _:None)
            daily={kind:{r["day"]:r["nav"] for r in seq} for kind,seq in values.items()}
            item=summarize(daily,summary)
            for mode in item["modes"].values():
                for roll in mode["rolling"].values():
                    del roll["returns"]
            nav[name]=daily
            accounts[name]=item
            attributed[name]=attribution(rows,daily["net"])
            stats_day={row["day"]:daily_record(row) for row in rows}
            operating[name]={p:mechanics(stats_day,None if p=="full" else tuple(map(int,p.split("-"))))
                       for p in item["modes"]["net"]["periods"]}
            for row,(d,weights) in zip(rows,daily_weights(book,context),strict=True):
                if row["day"]!=d or row["asof"]>=d or row["targets"]!=weights or abs(sum(weights.values())-gross)>D("1e-24"):
                    raise ValueError("position targets were not at the fixed causal budget")
                if weights.get("LLY",ZERO)>D(".1")+D("1e-24"):
                    raise ValueError("LLY target exceeds absolute equity cap")
                output.write(serialize({"account":name,"nav_net":daily["net"][d],**row}))
            totals["rows"]+=len(rows)
            totals["fills"]+=summary["filled_orders"]
            checks[name]={"cash":proof,"positions":positions,"interest_by_year":{y:v["net_interest"] for y,v in interest.items()}}
    with nav_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as packed, \
         TextIOWrapper(packed,encoding="utf-8",newline="\n") as stream:
        csv=writer(stream,lineterminator="\n")
        csv.writerow(("account","date","nav_zero_usd","nav_net_usd"))
        for n,series in nav.items():
            csv.writerows((n,d,series["zero"][d],series["net"][d]) for d in context)
    print(cost,window,len(accounts),"accounts",totals,flush=True)
    return {"first":min(context),"last":max(context),"days":len(context),"accounts":accounts,
            "operating":operating,"stock_attribution":attributed,"checks":checks,"monthly_targets":books,
            "comparisons":comparisons(accounts),"reused_cap_nav":case["nav"],"predecessor_report_nav":prior["nav"],
            "nav":{"file":nav_file.name,"sha256":digest(nav_file),"rows":len(accounts)*len(context)},
            "ledger":{"file":ledger.name,"sha256":digest(ledger),**totals}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    options=parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--calibrate-only",action="store_true")
    options.add_argument("--turn-id")
    options.add_argument("--reproduce-closed",action="store_true")
    args=parser.parse_args()
    if args.turn_id:
        (OUT/"NATIVE_START.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",args.turn_id)))
    elif not args.calibrate_only and not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed research required for reproduction")
    prior,prior_sha=checked_json(PRIOR/"METRICS.json")
    cap,cap_sha=checked_json(CAP_OUT/"METRICS.json")
    frontier,frontier_sha=checked_json(FRONTIER_OUT/"METRICS.json")
    if any(p["holdout_2026_opened"] for p in (prior,cap,frontier)) or digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("price identity changed or sealed data entered")
    dates,panel,context,_,_=prepare_market()
    common=D(frontier["calibration"]["SMH70_INV"]["stock_fraction"])
    training=calibrate(cap["costs"][COSTS[0]]["long"],frontier["costs"][COSTS[0]]["long"],common,dates,panel,context)
    if args.calibrate_only:
        print(serialize(training).decode("utf-8").strip())
        return
    frozen=json.loads((OUT/"CALIBRATION.json").read_bytes())
    if frozen!=json.loads(serialize(training)):
        raise ValueError("fixed risk budgets differ from early calibration")
    curve,curve_sha=early_curve()
    bank_shas={n:digest(BROKER/n) for n in prior["bank_calendar_sha256"]}
    if curve_sha!=prior["interest_sha256"] or bank_shas!=prior["bank_calendar_sha256"]:
        raise ValueError("prior rate or settlement identity changed")
    bank=bank_calendar(BROKER)
    LOCAL.mkdir(parents=True,exist_ok=True)
    results={}
    for cost in COSTS:
        results[cost]={}
        for window in WINDOWS:
            a,b,c=(p["costs"][cost][window] for p in (prior,cap,frontier))
            subset={d:v for d,v in context.items() if d>=date.fromisoformat(b["first"])}
            results[cost][window]=play(cost,window,a,b,c,dates,panel,subset,bank,curve,frozen)
    (LOCAL/"METRICS.json").write_bytes(serialize({"holdout_2026_opened":False,
        "price_archive_sha256":ARCHIVE_SHA256,"bank_calendar_sha256":bank_shas,"interest_sha256":curve_sha,
        "prior_sha256_lf":prior_sha,"cap_sha256_lf":cap_sha,"frontier_sha256_lf":frontier_sha,
        "calibration":frozen,"costs":results}))
    if args.turn_id:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",args.turn_id)))


if __name__=="__main__":
    main()
