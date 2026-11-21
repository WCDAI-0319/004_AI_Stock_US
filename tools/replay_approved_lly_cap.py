"""Replay one common LLY cap across equal and existing dynamic allocations."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gz
from io import TextIOWrapper
from math import sqrt
from statistics import median
import json

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_etf_frontier import (
    LOCAL as FRONTIER_LOCAL, OUT as FRONTIER_OUT, SCOPES, WINDOWS, SIMPLE_SPECS,
    classify_pair, daily_record, fraction, mechanics, verified,
)
from tools.replay_approved_long_history import (
    LOCAL as RAW_LOCAL, early_curve, estimated_risk, month_inputs, prepare_market, strategy, year_span,
)
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import (
    LOCAL as CORE_LOCAL, OUT as CORE_OUT, market_covariance, raw_weights, scaled_policy, summarize,
)
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_portfolio_prototype import SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json
from tools.replay_weight_risk_frontier import MonthlyBand

OUT = ROOT / "RESULTS/us-approved-lly-cap-allocation-20261121"
LOCAL = ROOT / "DATA/local" / OUT.name
BASE = ("EQUAL_MONTHLY", "INV_BAND", "COV_BAND")
CAPPED = ("EQUAL_CAP", "INV_CAP", "COV_CAP")
EXCLUDED_EQUAL = "EQUAL_MONTHLY__EXCLUDE__LLY"
NEW = (*CAPPED, EXCLUDED_EQUAL)
ZERO, ONE = D(0), D(1)
DRAFT_CAP = D(".10")
TRACKED = ("LLY", "QQQ", "SMH")


def capped_weights(original, cap):
    weights = original.copy()
    excess = weights.get("LLY", ZERO) - cap
    if excess > ZERO:
        weights["LLY"] = cap
        for sym in ("QQQ", "SMH"):
            weights[sym] = weights.get(sym, ZERO) + excess / 2
    if abs(sum(weights.values()) - sum(original.values())) > D("1e-24"):
        raise ValueError("LLY redistribution changed gross target")
    return weights


class CappedBand(MonthlyBand):
    def __init__(self, cap):
        super().__init__()
        self.cap = cap
        self.forced = False
        self.before = ZERO

    def plan(self, day, info, positions, desired, weights, nav, buying_power, refresh):
        proposals = super().plan(day, info, positions, desired, weights, nav, buying_power, refresh)
        if refresh:
            self.before = positions.get("LLY", 0) * info["marks"]["LLY"] / nav
            self.forced = self.skipped and self.before > self.cap
            if self.forced:
                self.skipped = False
                return desired
        return proposals

    def observe(self, day, tickets, fills, remaining):
        return {**super().observe(day,tickets,fills,remaining),
                "lly_before_review":self.before, "lly_forced_review":self.forced}


def common_cap(targets):
    for value in range(10,0,-1):
        cap = D(value) / 100
        reductions = [tuple(max(ZERO,w-cap) for w in x) for x in targets.values()]
        if all(sum(w>ZERO for w in x)>=12 for x in reductions) and len(set(reductions))>1:
            coverage = {k:sum(w>cap for w in weights) for k,weights in targets.items()}
            return cap, coverage
    raise ValueError("no effective common cap from training targets")


def source_ledger(core, scope, name):
    identity = core["account_identity"][scope][name]
    if identity["type"]=="REUSED_EXACT":
        return verified(RAW_LOCAL, {"file":identity["predecessor_ledger"],
                                    "sha256":identity["predecessor_ledger_sha256"]})
    return verified(CORE_LOCAL,core["new_ledger"])


def input_ledgers(core, scopes):
    output = defaultdict(set)
    for scope in scopes:
        for n in BASE:
            output[source_ledger(core, scope, n)].add((scope, n))
    return output


def calibrate(old):
    months = {d for d in old["sizing"] if "2017"<=d<"2022"}
    grouped = defaultdict(dict)
    sources = input_ledgers(old, ("unscaled",))
    for file, identities in sources.items():
        with gz(file,"rt",encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                ident = row.get("scope","unscaled"), row["account"]
                day = row["day"]
                if ident in identities and day in months:
                    grouped[ident[1]][day] = D(row["targets"]["LLY"])
    if len(months)!=60 or set(grouped)!=set(BASE) or any(v.keys()!=months for v in grouped.values()):
        raise ValueError("training targets must cover all sixty eligible reviews")
    ordered = {n:[values[d] for d in sorted(months)] for n,values in grouped.items()}
    cap, triggers = common_cap(ordered)
    details = {n:{"min":min(v),"median":median(v),"max":max(v),"above_cap":triggers[n],
                  "above_draft":sum(w>DRAFT_CAP for w in v),"months":len(v)}
               for n,v in ordered.items()}
    return {"selected_cap":cap, "draft_cap":DRAFT_CAP, "latest_target_date":max(months),
            "training_targets":grouped,"coverage":details,"input_ledger_sha256":{p.name:digest(p) for p in sources}}


def read_base(frontier, context):
    source = verified(FRONTIER_LOCAL,frontier["nav"])
    paths = defaultdict(lambda:{"zero":{},"net":{}})
    with gz(source,"rt",encoding="utf-8",newline="") as stream:
        for row in DictReader(stream):
            d = date.fromisoformat(row["date"])
            path = paths[row["scope"],row["account"]]
            if d in path["net"]:
                raise ValueError("duplicate reuse date")
            for mode in path:
                path[mode][d] = D(row[f"nav_{mode}_usd"])
    accounts = {(scope,n):a for scope,book in frontier["accounts"].items() for n,a in book.items()}
    if paths.keys()!=accounts.keys():
        raise ValueError("previous account set is incomplete")
    for k, a in accounts.items():
        for mode, nav in paths[k].items():
            if tuple(nav)!=tuple(context) or nav[max(context)]!=D(a["modes"][mode]["periods"]["full"]["end_nav"]):
                raise ValueError("reused path does not match previous identity")
    return dict(paths),accounts


def realized(row, panel, index):
    return {s:int(row["positions"].get(s,0))*panel[s][index].close / D(row["nav"]) for s in TRACKED}


def exposure_summary(rows, period, cap):
    selected = list(rows.values())
    if period!="full":
        parts = tuple(map(int,period.split("-")))
        selected = [x for d,x in rows.items() if parts[0]<=d.year<=parts[-1]]
    return {"mean":{n:sum(w[n] for w in selected)/len(selected) for n in TRACKED},
            "max_lly":max(w["LLY"] for w in selected),
            "days_above_cap":sum(w["LLY"]>cap for w in selected),
            "lly_mark_and_fill_pnl_usd":sum(w["lly_pnl"] for w in selected),
            "days":len(selected)}


def original_positions(core, paths, panel, context, cap):
    positions=defaultdict(dict)
    for file,identities in input_ledgers(core, SCOPES).items():
        with gz(file,"rt",encoding="utf-8") as stream:
            for line in stream:
                row=json.loads(line)
                ident=(row.get("scope","unscaled"),row["account"])
                if ident not in identities:
                    continue
                d=date.fromisoformat(row["day"])
                if D(row["nav_net"])!=paths[ident]["net"][d] or d in positions[ident]:
                    raise ValueError("original share ledger does not match reused net NAV")
                positions[ident][d]={**realized(row,panel,context[d]["i"]),"lly_pnl":D(row["pnl"].get("LLY",0))}
    if len(positions)!=2*len(BASE) or any(tuple(v)!=tuple(context) for v in positions.values()):
        raise ValueError("prior LLY position attribution is incomplete")
    return {scope:{n:{p:exposure_summary(positions[scope,n],p,cap)
                       for p in core["accounts"][scope][n]["modes"]["net"]["periods"]} for n in BASE}
            for scope in SCOPES}


def raw_policy(name, proposed, logbook, cap):
    base = strategy(name,proposed,excluded="LLY" if name=="EQUAL_MONTHLY" and cap is None else None)
    chosen={}
    def policy(day,info,previous,positions,review):
        nonlocal chosen
        _,_,weights,_=base(day,info,previous,positions,review)
        if review:
            chosen=capped_weights(weights,cap) if cap is not None else weights
            logbook[day]={"uncapped_lly":weights.get("LLY",ZERO),
                          "target_lly":chosen.get("LLY",ZERO),"weights_before_cap":weights}
        return tuple(chosen),{},chosen,{}
    return policy


def matched_plan(core, estimates, paths):
    plan={}
    for day,weights in paths.items():
        prev = core["sizing"][day.isoformat()]
        fit = estimates[day]
        if prev["asof"]!=fit["asof"].isoformat() or fit["asof"]>=day:
            raise ValueError("matched risk source violates pre-open clock")
        budget=D(prev["risk_target"])
        vol=estimated_risk(weights,fit["cov"],fit["symbols"])*sqrt(252)
        scale=fraction(budget,vol)
        result={s:v*scale for s,v in weights.items()}
        plan[day]={"asof":fit["asof"],"desired_weights":result,"risk_target":budget,
                "exposure_target":scale,"predicted_vol":float(scale)*vol}
    return plan


def play(cost,window,frontier,core,dates,panel,context,estimates,proposed,bank,curve,cap):
    nav,accounts = read_base(frontier,context)
    exposures = original_positions(core,nav,panel,context,cap)
    ops={s:dict(frontier["cash_day_summary"][s]) for s in SCOPES}
    period_dates=tuple(context)
    cal=fixed_calendar(period_dates,"month")
    args=(dates,panel,bank,{}, {min(context):{}}, HISTORICAL,context,{},last_execution_day(dates,bank))
    key=f"{window.upper()}_{cost}"
    ledger=LOCAL/f"LEDGER_{key}.jsonl.gz"
    navfile=LOCAL/f"NAV_{key}.csv.gz"
    counts={"rows":0,"fills":0}
    proof={scope:{} for scope in SCOPES}
    effective={}
    reviews={scope:{} for scope in SCOPES}
    with ledger.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as output:
        for scope in SCOPES:
            for name,rule in zip(NEW,(*BASE,"EQUAL_MONTHLY")):
                has_cap=name in CAPPED
                seen={}
                if scope=="unscaled":
                    selected=raw_policy(rule,proposed,seen,cap if has_cap else None)
                    band=CappedBand(cap) if has_cap and rule!="EQUAL_MONTHLY" else None
                else:
                    fits=matched_plan(core,estimates,effective[name])
                    selected=scaled_policy(name,{d:{**x,"desired_weights":{name:x["desired_weights"]}} for d,x in fits.items()})
                    band=None
                rows=replay("prototype",SCENARIOS[cost],*args,policy=selected,rebalance_calendar=cal,allocation=band)
                allowed=tuple(s for s in HISTORICAL if has_cap or s!="LLY")
                check=audit_daily(rows,panel,context,allowed)
                summary=stats(rows,year_span(min(context),max(context).year))
                summary["filled_orders"]=sum(x["shares"]!=0 for row in rows for x in row["executions"])
                plain=[json.loads(serialize(row)) for row in rows]
                balances,cash=expected_cash_rows(plain,summary,start=min(context),market_days=len(context),symbols=allowed)
                value,interest=overlay(balances,curve,lambda _:None)
                paths={m:{r["day"]:r["nav"] for r in series} for m,series in value.items()}
                item=summarize(paths,summary)
                for mode in item["modes"].values():
                    for roll in mode["rolling"].values():
                        del roll["returns"]
                nav[scope,name]=paths
                accounts[scope,name]=item
                equity={}
                audit_days={}
                decisions={}
                raw={}
                for r in rows:
                    d=r["day"]
                    if r["asof"]>=d:
                        raise ValueError("rebalance precedes neither its valuation date nor its session")
                    exposure=realized(r,panel,context[d]["i"])
                    equity[d]={**exposure,"lly_pnl":r["pnl"].get("LLY",ZERO)}
                    audit_days[d]=daily_record(r)
                    if d in cal:
                        if has_cap and r["targets"].get("LLY",ZERO)>cap:
                            raise ValueError("LLY target exceeded frozen cap")
                        if scope=="unscaled":
                            weights=raw_weights(name,r,context[d]["marks"])
                            raw[d]=capped_weights(weights,cap) if has_cap else weights
                            decision={**seen[d],"stock_weights_for_risk":raw[d],"allocation":r.get("allocation",{})}
                        else:
                            if r["targets"]!=fits[d]["desired_weights"]:
                                raise ValueError("matched execution changed its target")
                            decision=fits[d]
                        decisions[d.isoformat()]={"asof":r["asof"],"target_weights":r["targets"],
                            "target_shares":r["target_shares"],"preopen_nav":r["prior_nav"],
                            "actual_close_lly":exposure["LLY"],
                            "lly_trade_status":[f["status"] for f in r["executions"] if f["symbol"]=="LLY"],
                            "lly_excluded_reasons":[f["reason"] for f in r["excluded"] if f["symbol"]=="LLY"],**decision}
                    output.write(serialize({"scope":scope,"account":name,"nav_net":paths["net"][d],**r}))
                if scope=="unscaled":
                    effective[name]=raw
                reviews[scope][name]=decisions
                periods=item["modes"]["net"]["periods"]
                exposures[scope][name]={p:exposure_summary(equity,p,cap) for p in periods}
                ops[scope][name]={p:mechanics(audit_days,None if p=="full" else tuple(map(int,p.split("-")))) for p in periods}
                proof[scope][name]={"position":check,"cash":cash,
                            "net_interest":{y:i["net_interest"] for y,i in interest.items()}}
                counts["rows"]+=len(rows)
                counts["fills"]+=summary["filled_orders"]
    with navfile.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as packed, \
         TextIOWrapper(packed,encoding="utf-8",newline="\n") as stream:
        table=writer(stream,lineterminator="\n")
        table.writerow(("scope","account","date","nav_zero_usd","nav_net_usd"))
        for (scope,n),paths in nav.items():
            table.writerows((scope,n,d,paths["zero"][d],paths["net"][d]) for d in context)
    effects={}
    for scope in SCOPES:
        effects[scope]={}
        for n in (*NEW,*BASE):
            effects[scope][n]={}
            periods=accounts[scope,n]["modes"]["net"]["periods"]
            for p,a in periods.items():
                controls=(*BENCHMARKS,*BASE,*CAPPED,EXCLUDED_EQUAL,"ETF_HALF",*SIMPLE_SPECS,
                          "INV_BAND__EXCLUDE__LLY","COV_BAND__EXCLUDE__LLY")
                tests={b:classify_pair(a,accounts[scope,b]["modes"]["net"]["periods"][p]) for b in controls if b!=n}
                beats=all(tests[b]["complex_minus_simple_cagr"]>0 for b in BENCHMARKS)
                effects[scope][n][p]={"comparisons":tests,
                      "absolute_pass":scope=="unscaled" and beats and a["volatility"]<=.25 and D(a["mdd"])>=D("-.30"),
                      "same_risk_pass":scope=="matched" and beats and all(tests[b]["risk_comparable"] for b in BENCHMARKS)}
    print(cost,window,len(accounts),"accounts",counts,flush=True)
    return {"first":min(context),"last":max(context),"days":len(context),
            "accounts":{s:{n:a for (ss,n),a in accounts.items() if ss==s} for s in SCOPES},
            "effects":effects,"reviews":reviews,"realized_weights":exposures,"cash_day_summary":ops,
            "proof":proof,"reused_frontier_nav":frontier["nav"],
            "nav":{"file":navfile.name,"sha256":digest(navfile),"rows":len(accounts)*len(context)},
            "ledger":{"file":ledger.name,"sha256":digest(ledger),**counts}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--calibrate-only",action="store_true")
    modes.add_argument("--turn-id")
    modes.add_argument("--reproduce-closed",action="store_true")
    option=parser.parse_args()
    if option.turn_id:
        (OUT/"NATIVE_START.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",option.turn_id)))
    elif not option.calibrate_only and not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed research required for reproduction")
    prior,prior_sha=checked_json(FRONTIER_OUT/"METRICS.json")
    core,core_sha=checked_json(CORE_OUT/"METRICS.json")
    if prior["holdout_2026_opened"] or core["holdout_2026_opened"] or digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("price identity or holdout changed")
    calibration=calibrate(core["costs"][COSTS[0]]["long"])
    if option.calibrate_only:
        print(serialize(calibration).decode("utf-8").strip())
        return
    frozen=json.loads((OUT/"CALIBRATION.json").read_bytes())
    if frozen!=json.loads(serialize(calibration)):
        raise ValueError("frozen cap differs from training weights")
    cap=D(frozen["selected_cap"])
    dates,panel,full,_,_=prepare_market()
    calendar=fixed_calendar(tuple(full),"month")
    estimates=market_covariance(dates,panel,full,calendar)
    proposals=month_inputs(dates,panel,full,calendar)
    bank_shas={p:digest(BROKER/p) for p in prior["bank_calendar_sha256"]}
    curve,curve_sha=early_curve()
    if bank_shas!=prior["bank_calendar_sha256"] or curve_sha!=prior["interest_sha256"]:
        raise ValueError("cash or settlement identity changed")
    bank=bank_calendar(BROKER)
    costs={}
    LOCAL.mkdir(parents=True,exist_ok=True)
    for cost in COSTS:
        costs[cost]={}
        for window in WINDOWS:
            old=prior["costs"][cost][window]
            source=core["costs"][cost][window]
            context={d:v for d,v in full.items() if d>=date.fromisoformat(old["first"])}
            costs[cost][window]=play(cost,window,old,source,dates,panel,context,estimates,proposals,bank,curve,cap)
    (LOCAL/"METRICS.json").write_bytes(serialize({"holdout_2026_opened":False,"calibration_sha256_lf":
       checked_json(OUT/"CALIBRATION.json")[1],"price_archive_sha256":ARCHIVE_SHA256,"core_sha256_lf":core_sha,
       "prior_sha256_lf":prior_sha,"interest_sha256":curve_sha,"bank_calendar_sha256":bank_shas,"costs":costs}))
    if option.turn_id:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",option.turn_id)))


if __name__=="__main__":
    main()
