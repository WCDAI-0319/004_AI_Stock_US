"""Replay the causal C2 branches of the long-run work order."""
import argparse
from collections import defaultdict, deque
from csv import writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile
from hashlib import sha256
from io import TextIOWrapper
import json
from statistics import median

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_etf_frontier import daily_record, mechanics
from tools.replay_approved_long_history import early_curve, prepare_market, year_span
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import rolling_months, summarize
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, END, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_fixed_equity_budget import normalize_weights
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_lly_cap_equity_exposure import daily_weights, layer_comparison, overlay_policy
from tools.replay_overlap_cap import cap_source, read_predecessor
from tools.replay_portfolio_prototype import SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json
from tools.replay_simple_etf_core import (
    OUT as OLD, PERIODS, absolute_qualification, annual_units, downside,
    same_risk_qualification,
)

TASK = "us-roadmap-c2-longrun-spec-20261123"
OUT = ROOT/"RESULTS"/TASK
LOCAL = ROOT/"DATA/local"/TASK
COST = "25c_10s"
ZERO,ONE = D(0),D(1)
ETF = ("QQQ","SMH")
PROTECTED = (*ETF, "LLY")


def satellite_rule(weights, returns, core):
    eligible = {s:w for s,w in weights.items() if s not in PROTECTED and w > ZERO}
    if len(eligible)<3 or not eligible.keys() <= returns.keys():
        return weights,None
    weakest = min(eligible,key=lambda s:(returns[s],s))
    if returns[weakest] >= min(core,ZERO):
        return weights,None
    retained = {s:w for s,w in eligible.items() if s!=weakest}
    total = sum(retained.values(),ZERO)
    new = {s:w for s,w in weights.items() if s!=weakest}
    new.update({s:w+w*weights[weakest]/total for s,w in retained.items()})
    if abs(sum(new.values(),ZERO)-sum(weights.values(),ZERO))>D("1e-24"):
        raise ValueError("satellite rule changed total exposure")
    return new,weakest


def build_review(branch, tape, context, panel):
    dates=fixed_calendar(tuple(context),"month")
    exposure_scope,review,changed={}, {}, {}
    for d in dates:
        w={s:D(x) for s,x in tape[d]["targets"].items() if D(x)>ZERO}
        if branch=="quarterly":
            if (d.month-1)%3!=0 and w.keys()==exposure_scope.keys():
                continue
            new,weak=w,None
        else:
            i=context[d]["i"]
            r={s:panel[s][i-1].close/panel[s][i-127].close-ONE for s in w if panel[s][i-127] is not None}
            core=sum((w[s]*r[s] for s in ETF),ZERO)/sum((w[s] for s in ETF),ZERO)
            new,weak=satellite_rule(w,r,core)
            if weak:
                changed[d.isoformat()]={"asof":tape[d]["asof"],"sold_target":weak,"score":r[weak],
                                       "etf_score":core,"target_reassigned":w[weak]}
        exposure_scope=w
        review[d.isoformat()]=new
    return review,changed


def budget_plans(raw,tapes,annual,context,panel):
    risk, proof={},{}
    for stamp,a in annual.items():
        d=date.fromisoformat(stamp)
        vol=annual_units(panel,context[d]["i"],{"candidate":normalize_weights(raw[stamp],ONE)})["candidate"]
        target=D(a["common"])
        factor=min(ONE,target/vol)
        risk[d.year]=factor
        proof[stamp]={"asof":a["asof"],"forecast":vol*factor,"target":target,"stock_fraction":factor}
    same={}
    for d,w in raw.items():
        anchored=sum((D(x) for x in tapes["CAP_MATCH"][date.fromisoformat(d)]["targets"].values()),ZERO)
        same[d]=normalize_weights(w,anchored)
    normalized={d:normalize_weights(w,risk[date.fromisoformat(d).year]) for d,w in raw.items()}
    same_policy=set(same)==set(normalized) and all(
        abs(same[d][s]-normalized[d][s])<=D("1e-24") for d in same for s in same[d])
    plans={"RAW":raw,"SAME_EQUITY":same}
    if not same_policy:
        plans["RISK_MATCH"]=normalized
    return plans,proof,"SAME_EQUITY" if same_policy else "RISK_MATCH"


def closed_lots(rows):
    ledger=defaultdict(deque)
    results=[]
    for row in rows:
        for f in row["executions"]:
            q,s=f["shares"],f["symbol"]
            if q>0:
                ledger[s].append((q,f["price"]+f["fee"]/q))
            elif q<0:
                pending=-q
                sale=f["price"]-f["fee"]/pending
                while pending:
                    qty,cost=ledger[s].popleft()
                    used=min(pending,qty)
                    results.append((used,sale/cost-ONE))
                    if qty>used:
                        ledger[s].appendleft((qty-used,cost))
                    pending-=used
    return {"closed_fifo_fragments":len(results),"positive_fragment_fraction":D(sum(r>ZERO for _,r in results))/len(results)
            if results else None,"fragment_return_median":median(r for _,r in results) if results else None,
            "unsold_shares":sum(q for items in ledger.values() for q,_ in items)}


def new_case(name, book, market, bank, curve, cost_scenario, saved):
    dates,panel,context=market
    portfolio=tuple(sorted({s for w in book.values() for s in w}))
    calendar={date.fromisoformat(d):None for d in book}
    args=(dates,panel,bank,{}, {min(context):{}},HISTORICAL,context,{},last_execution_day(dates,bank))
    rows=replay("prototype",cost_scenario,*args,policy=overlay_policy(book,dict.fromkeys(context,ONE)),
                rebalance_calendar=calendar)
    positions=audit_daily(rows,panel,context,portfolio)
    stock=stats(rows,year_span(min(context),max(context).year))
    trades=[(r,f) for r in rows for f in r["executions"] if f["shares"]]
    stock["filled_orders"]=len(trades)
    cash_rows, cash=expected_cash_rows([json.loads(serialize(r)) for r in rows],stock,
                                     start=min(context),market_days=len(context),symbols=portfolio)
    traces,interest=overlay(cash_rows,curve,lambda _:None)
    nav={mode:{r["day"]:r["nav"] for r in traces[mode]} for mode in ("net","zero")}
    metrics=summarize(nav,stock)["modes"]
    daily={r["day"]:daily_record(r) for r in rows}
    operating={mode:{p:{**item,**mechanics(daily,None if p=="full" else tuple(map(int,p.split("-")))),
                       **(downside(nav[mode],p) if p in PERIODS else {})} for p,item in info["periods"].items()}
               for mode,info in metrics.items()}
    limit_misses=sum(f["status"]=="LIMIT_MISS" for r in rows for f in r["executions"])
    peak_lly=ZERO
    for r,(d,w) in zip(rows,daily_weights(book,context),strict=True):
        if r["day"]!=d or r["targets"]!=w or r["asof"]>=d or w.get("LLY",ZERO)>D(".10")+D("1e-24"):
            raise ValueError("review timing, identity or LLY target check failed")
        q=r["positions"].get("LLY",0)
        if q:
            peak_lly=max(peak_lly,q*panel["LLY"][context[d]["i"]].close/r["nav"])
        saved.write(serialize({"account":name,"nav_net":nav["net"][d],**r}))
    proof={"cash":cash,"positions":positions,"review_count":len(calendar),"fills":len(trades),
           "limit_misses":limit_misses,"peak_lly_at_close":peak_lly,
           "above_1bp_adv":sum(abs(f["shares"])>int(context[r["day"]]["adv"][f["symbol"]]*D(".0001")) for r,f in trades),
           "interest_by_year":{y:x["net_interest"] for y,x in interest.items()},"closed_lots":closed_lots(rows)}
    return nav,operating,proof


def compare(paths,metrics,risk_name):
    left=metrics["RAW"]["net"]
    risk=metrics[risk_name]["net"]
    v34, comparisons={},{}
    for p in PERIODS:
        v34[p]={"absolute":absolute_qualification(left[p],{b:metrics[f"{b}_ORIG"]["net"][p] for b in BENCHMARKS}),
                "same_risk":same_risk_qualification(risk[p],{b:metrics[f"{b}_MATCH"]["net"][p] for b in BENCHMARKS})}
        comparisons[p]={}
        for n,b in (("RAW","CAP_ORIG"),("SAME_EQUITY","CAP_MATCH")):
            a,z=metrics[n]["net"][p],metrics[b]["net"][p]
            comparisons[p][n]=layer_comparison(a,z,a["mean_equity_exposure"],z["mean_equity_exposure"])
    stress={}
    for name in ("RAW",risk_name):
        data=metrics[name]["net"]
        yrs={int(y):D(a["net_return"]) for y,a in data.items() if y.isdigit()}
        top=max(yrs,key=yrs.__getitem__)
        full=D(data["full"]["end_multiple"])
        rolls={str(h): rolling_months(paths[name]["net"],h) for h in (12,36)}
        bench={f"{b}_{'ORIG' if name=='RAW' else 'MATCH'}" for b in BENCHMARKS}
        windows={}
        for h,tape in rolls.items():
            windows[h]={"count":len(tape),"median":median(tape.values()),"worst":min(tape.values()),
                         "positive":sum(r>ZERO for r in tape.values()),"returns":tape,"beat":{}}
            for b in sorted(bench):
                ref=rolling_months(paths[b]["net"],int(h))
                windows[h]["beat"][b]=sum(tape[k]>r for k,r in ref.items())
        stress[name]={"strongest_year":top,"strongest_year_return":yrs[top],
                      "ex_best_year_cagr":(full/(ONE+yrs[top]))**(ONE/8)-ONE,"rolling":windows}
    return {"v34":v34,"effects":comparisons,"stress":stress}


def run_branch(branch, turn=None, capacity_only=False):
    if turn:
        verify_dispatch(OUT/"STATE.md",turn)
    orig,source_sha=checked_json(OLD/"METRICS.json")
    annual,annual_sha=checked_json(OLD/"CALIBRATION.json")
    source, evaluation_sha=checked_json(OUT/"SOURCE_EVALUATION.json")
    if orig["holdout_2026_opened"] or source["scope_last"]!=END.isoformat() or annual_sha!=orig["calibration_sha256_lf"]:
        raise ValueError("sources failed date or earlier order identity check")
    if digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("historical source changed")
    dates,panel,context,_,_=prepare_market()
    previous=orig["cases"][COST]
    paths=read_predecessor(previous,context)
    tape,lineage=cap_source(previous,paths,context)
    raw,events=build_review(branch,tape["CAP_ORIG"],context,panel)
    plans, calibration,risk_name=budget_plans(raw,tape,annual["annual"],context,panel)
    if capacity_only:
        results,_=checked_json(LOCAL/f"{branch.upper()}_METRICS.json")
        if not any(x["pass"] for x in results["gates"]["v34"]["full"].values()):
            raise ValueError("reserved C3 capacity test requires qualification")
    close,curve_sha=early_curve()
    hashes={name:digest(BROKER/name) for name in orig["bank_dates_sha256"]}
    if hashes!=orig["bank_dates_sha256"] or curve_sha!=orig["interest_sha256"]:
        raise ValueError("account calendars or rate source changed")
    bank=bank_calendar(BROKER)
    LOCAL.mkdir(parents=True,exist_ok=True)
    label=branch.upper()+("_C3_CAPACITY" if capacity_only else "")
    ledger=LOCAL/f"{label}_LEDGER.jsonl.gz"
    output=LOCAL/f"{label}_NAV.csv.gz"
    metrics={n:previous["periods"][n] for n in paths}
    proof={}
    with ledger.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as saved:
        for name,review in plans.items():
            pricing=(25,10,D(".0001")) if capacity_only else SCENARIOS[COST]
            paths[name],metrics[name],proof[name]=new_case(name,review,(dates,panel,context),bank,close,pricing,saved)
        if capacity_only:
            # Identical capacity stress for eligible C3 benchmarks, versus the annual or raw books.
            for b in BENCHMARKS:
                matched={d:{b:D(x["stock_budget"][b])} for d,x in annual["annual"].items()}
                for mode,weights in (("ORIG",{min(context).isoformat():{b:ONE}}),("MATCH",matched)):
                    n=f"{b}_{mode}"
                    paths[n],metrics[n],proof[n]=new_case(n,weights,(dates,panel,context),bank,close,pricing,saved)
    with output.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as saved, \
         TextIOWrapper(saved,encoding="utf-8",newline="\n") as stream:
        tab=writer(stream,lineterminator="\n")
        tab.writerow(("account","date","zero_usd","net_usd"))
        for n,v in paths.items():
            tab.writerows((n,d,v["zero"][d],v["net"][d]) for d in context)
    record={"branch":branch,"risk_account":risk_name,"standard_cost":COST,"capacity_stress_only":capacity_only,
            "holdout_2026_opened":False,"market_days":len(context),"input_metrics_sha256":source_sha,
            "reused_position_sha256":lineage,"source_nav":previous["nav"],"source_evaluation_sha256_lf":evaluation_sha,
            "price_archive_sha256":ARCHIVE_SHA256,"cash_interest_sha256":curve_sha,"bank_dates_sha256":hashes,
            "plans_sha256":sha256(serialize(plans)).hexdigest(),"annual_targets":calibration,"satellite_events":events,
            "proofs":proof,"periods":metrics,"gates":compare(paths,metrics,risk_name),
            "nav":{"file":output.name,"sha256":digest(output),"rows":len(paths)*len(context)},
            "ledger":{"file":ledger.name,"sha256":digest(ledger),"rows":len(proof)*len(context),
                      "fills":sum(x["fills"] for x in proof.values())}}
    (LOCAL/f"{label}_METRICS.json").write_bytes(serialize(record))
    if turn:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",turn)))
    print(label, record["ledger"],{v:p["pass"] for v,p in record["gates"]["v34"]["full"].items()})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("branch",choices=("quarterly","satellite"))
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--turn-id")
    modes.add_argument("--reproduce-closed",action="store_true")
    parser.add_argument("--c3-capacity",action="store_true")
    args=parser.parse_args()
    if args.reproduce_closed and not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed work order required")
    run_branch(args.branch,args.turn_id,args.c3_capacity)


if __name__=="__main__":
    main()
