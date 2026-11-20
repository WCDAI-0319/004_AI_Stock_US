"""Historical healthcare attribution and downside-conditioned ETF core comparison."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gz
from io import TextIOWrapper
from math import hypot, log, sqrt
from statistics import covariance, mean, variance
import json

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_long_history import early_curve, estimated_risk, prepare_market, year_span
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import market_covariance, scaled_policy, summarize
from tools.replay_etf_core_stock_sleeve import OUT as SLEEVE
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day, load_prices,
)
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_portfolio_prototype import SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json
from tools.replay_stock_etf_replacement import (
    CONTROLS, LOCAL as PRIOR_LOCAL, OUT as PRIOR_OUT, PERIODS, SCOPES, WINDOWS,
    fit_mix, realized_factors,
)

OUT = ROOT / "RESULTS/us-approved-sector-benchmark-position-longrun-20261120"
LOCAL = ROOT / "DATA/local" / OUT.name
REUSED = (*CONTROLS, "LLY_EQ", "LLY_FIT")
NEW = ("XLV_DIRECT", "XLV_FIT", "DOWN", "CAL_STATIC", "AVG_STATIC")
ZERO, ONE, HALF = D(0), D(1), D(".5")
ADJUSTED, DEFENSIVE = D(".35"), ("SPY", "QQQ", "SMH")


def triangle_mix(points, target):
    a,b,c = points
    bx,by = b[0]-a[0], b[1]-a[1]
    cx,cy = c[0]-a[0], c[1]-a[1]
    x,y = target[0]-a[0],target[1]-a[1]
    det = bx*cy-by*cx
    if abs(det)>1e-15:
        v,w = (x*cy-y*cx)/det, (bx*y-by*x)/det
        if v>=0 and w>=0 and v+w<=1:
            return {"weights":(1-v-w,v,w), "distance":0.0}
    choices=[]
    for i,j in ((0,1),(0,2),(1,2)):
        found=fit_mix(points[i],points[j],target)
        weights=[0.0]*3
        weights[i],weights[j]=1-found["smh_weight"],found["smh_weight"]
        choices.append({"weights":tuple(weights),"distance":found["distance"]})
    return min(choices,key=lambda item:item["distance"])


def transition(reduced, recent, risk_share):
    if risk_share is None:
        return reduced
    if reduced:
        return max(recent)<0 and risk_share>0.55
    return max(recent)<0 and risk_share>=0.60


def core_weights(base, smh_fraction):
    core=base["QQQ"]+base["SMH"]
    smh=core*smh_fraction
    return {**base, "QQQ":core-smh,"SMH":smh}


def xl_weights(base, portions):
    book=base.copy()
    slot=book.pop("LLY")
    smh,xlv=(slot*D(str(x)) for x in portions[1:])
    book["QQQ"]+=slot-smh-xlv
    book["SMH"]+=smh
    if xlv:
        book["XLV"]=xlv
    return book


def with_xlv(dates,panel,context):
    known={date.fromisoformat(d):bar for d,bar in load_prices(ARCHIVE, {"XLV":"20160101"})["XLV"].items()}
    if set(dates) != known.keys():
        raise ValueError("XLV calendar differs from source sessions")
    bars=[known[d] for d in dates]
    panel["XLV"]=bars
    for info in context.values():
        i=info["i"]
        info["marks"]["XLV"]=bars[i-1].close
        info["adv"]["XLV"]=sum((b.volume for b in bars[i-20:i]),ZERO)/20
        info["eligible"]=(*info["eligible"],"XLV")
    return {"first":dates[0],"last":dates[-1],"daily_bars":len(bars),
            "crosscheck_adjusted_close_returns":{f"{y-1}-09-30 to {y}-09-30":
                known[max(d for d in known if d<=date(y,9,30))].close /
                known[max(d for d in known if d<=date(y-1,9,30))].close - ONE for y in (2021,2024,2025)}}


def monthly_down(panel, context, calendar):
    output={}
    reduced=False
    for day in calendar:
        i=context[day]["i"]
        closed=tuple(float(panel[s][i-1].close / panel[s][i-22].close - ONE) for s in DEFENSIVE)
        sample=[[log(float(panel[s][j].close/panel[s][j-1].close)) for s in DEFENSIVE]
                for j in range(i-63,i)]
        q=[a[1] for a in sample if a[0]<0]
        h=[a[2] for a in sample if a[0]<0]
        risk=None
        if len(q)>=10:
            cross=covariance(q,h)
            vq,vh=variance(q),variance(h)
            total=vq+vh+2*cross
            if total>0:
                risk=(vh+cross)/total
        reduced=transition(reduced,closed,risk)
        output[day]={"core_smh":ADJUSTED if reduced else HALF, "reduced":reduced,
                     "lookback_returns_21d":dict(zip(DEFENSIVE,closed)),
                     "negative_market_days":len(q),"baseline_semi_downside_risk_share":risk}
    return output


def target_weight(context, schedule, sleeve):
    active=None
    weighted,total=ZERO,ZERO
    for day in context:
        if day in schedule:
            active=day
        base=sleeve["monthly_signals"][active.isoformat()]["desired_weights"]["FIXED"]
        etf=D(base["QQQ"])+D(base["SMH"])
        weighted += etf*schedule[active]["core_smh"]
        total += etf
    return weighted/total


def make_plan(context, schedule, sleeve, estimates, calibration):
    output, details = {scope:{} for scope in SCOPES}, {}
    average=target_weight(context,schedule,sleeve)
    for day in fixed_calendar(tuple(context),"month"):
        key=day.isoformat()
        source=sleeve["monthly_signals"][key]
        risk=sleeve["monthly_risk"][key]
        est=estimates[day]
        if not source["asof"]==risk["asof"]==est["asof"].isoformat()<key:
            raise ValueError("decision clocks differ")
        names=est["symbols"]
        matrix=est["cov"]
        spy,health=names.index("SPY"),names.index("XLV")
        v=matrix[spy][spy]
        slope=matrix[health][spy]/v
        unit=sqrt(v*(matrix[health][health]-slope*matrix[health][spy]))
        factors={s:(row[spy]/v,(row[health]-slope*row[spy])/unit) for s,row in zip(names,matrix)}
        points=[factors[s] for s in ("QQQ","SMH","XLV")]
        target=factors["LLY"]
        choice=triangle_mix(points,target)
        base={s:D(x) for s,x in source["desired_weights"]["FIXED"].items()}
        raw={"XLV_DIRECT":xl_weights(base,(0,0,1)),"XLV_FIT":xl_weights(base,choice["weights"]),
             "DOWN":core_weights(base,schedule[day]["core_smh"]),
             "CAL_STATIC":core_weights(base,calibration), "AVG_STATIC":core_weights(base,average)}
        matched={}
        predicted_gaps={}
        for n,w in raw.items():
            if any(x<0 for x in w.values()) or abs(sum(w.values())-ONE)>D("1e-24"):
                raise ValueError("invalid target weights")
            if n in ("DOWN","CAL_STATIC","AVG_STATIC") and {s:x for s,x in w.items() if s not in DEFENSIVE} != {
                    s:x for s,x in base.items() if s not in DEFENSIVE}:
                raise ValueError("core weights changed fixed stock slots")
            sigma=D(str(estimated_risk(w,matrix,names)*sqrt(252)))
            scale=min(ONE,D(risk["risk_target"])/sigma)
            matched[n]={s:x*scale for s,x in w.items()}
            predicted_gaps[n]=float(sigma*scale-D(risk["risk_target"]))
        for scope,w in zip(SCOPES,(raw,matched)):
            output[scope][day]={"asof":est["asof"],"desired_weights":w}
        details[key]={"asof":source["asof"],"downside":schedule[day],"factors":factors,
                     "portfolio_weights":{"unscaled":raw,"matched":matched},"predicted_risk_gap":predicted_gaps,
                     "fit":choice,"without_xlv":fit_mix(*points[:2],target)["distance"],
                     "xlv_only":hypot(*(a-b for a,b in zip(points[2],target)))}
    return output,details,average


def read_previous(case, context):
    file=PRIOR_LOCAL/case["nav"]["file"]
    if digest(file)!=case["nav"]["sha256"]:
        raise ValueError("prior NAV hash changed")
    paths=defaultdict(lambda:{"net":{},"zero":{}})
    with gz(file,"rt",encoding="utf-8",newline="") as f:
        for r in DictReader(f):
            if r["account"] in REUSED:
                p=paths[r["scope"],r["account"]]
                day=date.fromisoformat(r["valuation_date_us"])
                for mode in p:
                    p[mode][day]=D(r[f"nav_{mode}_usd"])
    accounts={(s,n):case["accounts"][s][n] for s in SCOPES for n in REUSED}
    for key,record in accounts.items():
        for mode,nav in paths[key].items():
            if tuple(nav)!=tuple(context) or nav[max(context)]!=D(record["modes"][mode]["periods"]["full"]["end_nav"]):
                raise ValueError("prior account parity failed")
    return dict(paths),accounts


def performance(accounts, paths, regimes, factors, phases, smh_up):
    result={}
    for (scope,name),a in accounts.items():
        if name in (*BENCHMARKS,"ETF_HALF"):
            continue
        net=a["modes"]["net"]["periods"]
        comparisons={}
        for label,p in net.items():
            rows={}
            for reference in (*BENCHMARKS,"FIXED"):
                other=accounts[scope,reference]["modes"]["net"]["periods"][label]
                rows[reference]={"cagr_gap":D(p["cagr"])-D(other["cagr"]),"mdd_gap":D(p["mdd"])-D(other["mdd"]),
                    "ann_vol_gap":p["volatility"]-other["volatility"],
                    "recovery_sessions_gap":p["trough_to_recovery_or_end_sessions"]-other["trough_to_recovery_or_end_sessions"]}
            comparisons[label]=rows
        full=net["full"]
        higher=all(comparisons["full"][b]["cagr_gap"]>0 for b in BENCHMARKS)
        previous=D(100000)
        compound={key:ONE for key in ("sector_ahead","sector_behind","defensive_smh_up","defensive_smh_down")}
        for d,value in paths[scope,name]["net"].items():
            key="sector_ahead" if regimes[d] else "sector_behind"
            change=value/previous
            compound[key]*=change
            if phases[d]:
                compound["defensive_smh_up" if smh_up[d] else "defensive_smh_down"] *= change
            previous=value
        result.setdefault(scope,{})[name]={
            "comparisons":comparisons,"conditional_compounded_return":{k:v-ONE for k,v in compound.items()},
            "realized_market_health_factors":realized_factors(paths[scope,name]["net"],factors,None),
            "absolute_pass":scope=="unscaled" and higher and full["volatility"]<=0.25 and D(full["mdd"])>=D("-.30"),
            "matched_pass":scope=="matched" and higher and all(abs(comparisons["full"][b]["ann_vol_gap"])<=.01 for b in BENCHMARKS)}
    return result


def play(cost,key,old,sleeve,dates,panel,context,schedule,estimates,calibration,bank,curve):
    plans, details, average=make_plan(context,schedule,sleeve,estimates,calibration)
    paths,accounts=read_previous(old,context)
    label=f"{key.upper()}_{cost}"
    ledger=LOCAL/f"LEDGER_{label}.jsonl.gz"
    navfile=LOCAL/f"NAV_{label}.csv.gz"
    args=(dates,panel,bank,{}, {min(context):{}}, HISTORICAL,context,{},last_execution_day(dates,bank))
    reviews=fixed_calendar(tuple(context),"month")
    counts={"ledger":0,"fills":0}
    realized={}
    with ledger.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as ar:
        for scope in SCOPES:
            realized[scope]={}
            for name in NEW:
                rows=replay("prototype",SCENARIOS[cost],*args,policy=scaled_policy(name,plans[scope]),
                            rebalance_calendar=reviews)
                allowed=tuple(s for s in HISTORICAL if s!="LLY" or name not in ("XLV_DIRECT","XLV_FIT"))
                if name.startswith("XLV_"):
                    allowed=(*allowed,"XLV")
                audit_daily(rows,panel,context,allowed)
                account=stats(rows,year_span(min(context),max(context).year))
                fills=sum(x["shares"]!=0 for r in rows for x in r["executions"])
                account["filled_orders"]=fills
                loaded=[json.loads(serialize(r)) for r in rows]
                balances,cash=expected_cash_rows(loaded,account,start=min(context),market_days=len(context),symbols=allowed)
                values,interest=overlay(balances,curve,lambda _:None)
                nav={mode:{r["day"]:r["nav"] for r in seq} for mode,seq in values.items()}
                by_symbol=defaultdict(list)
                approx_ll=ZERO
                for r in rows:
                    d=r["day"]
                    if d in plans[scope]:
                        check=plans[scope][d]
                        if check["desired_weights"][name]!=r["targets"] or check["asof"]!=r["asof"]<d:
                            raise ValueError("execution target differs")
                    for s in ("QQQ","SMH","XLV"):
                        bar=panel[s][context[d]["i"]]
                        by_symbol[s].append(r["positions"].get(s,0)*bar.close/nav["net"][d])
                    approx_ll=max(approx_ll,by_symbol["XLV"][-1])
                    ar.write(serialize({"scope":scope,"account":name,"nav_net":nav["net"][d],**r}))
                realized[scope][name]={"mean_weight":{s:mean(x) for s,x in by_symbol.items()},
                    "xlv_peak_weight":approx_ll,"cash_proof":cash,"net_interest":{y:x["net_interest"] for y,x in interest.items()}}
                basis=summarize(nav,account)
                for mode in basis["modes"].values():
                    for r in mode["rolling"].values():
                        del r["returns"]
                accounts[scope,name]=basis
                paths[scope,name]=nav
                counts["ledger"]+=len(rows)
                counts["fills"]+=fills
    with navfile.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as ar, \
         TextIOWrapper(ar,encoding="utf-8",newline="") as stream:
        csv=writer(stream,lineterminator="\n")
        csv.writerow(("scope","account","date","nav_zero_usd","nav_net_usd"))
        for (scope,n),nav in paths.items():
            csv.writerows((scope,n,d,nav["zero"][d],nav["net"][d]) for d in context)
    regime,phase,factors,smh_move={},{},{},{}
    active=None
    for d,r in context.items():
        if d in plans["unscaled"]:
            active=d
        phase[d]=schedule[active]["reduced"]
        i=r["i"]
        r63=lambda s:panel[s][i-1].close/panel[s][i-64].close
        regime[d]=r63("XLV")>r63("SPY")
        factors[d]=tuple(log(float(panel[s][i].close/panel[s][i-1].close)) for s in ("SPY","XLV"))
        smh_move[d]=panel["SMH"][i].close>panel["SMH"][i-1].close
    effects=performance(accounts,paths,regime,factors,phase,smh_move)
    fit_items=list(details.values())
    fits={k:{"share_in_tolerance":mean(x<=.20 for x in z),"mean_distance":mean(z)}
          for k,z in (("with_xlv",[r["fit"]["distance"] for r in fit_items]),
                      ("xlv_only",[r["xlv_only"] for r in fit_items]),
                      ("without_xlv",[r["without_xlv"] for r in fit_items]))}
    print(cost,key,len(accounts),"accounts",fits["with_xlv"]["share_in_tolerance"],flush=True)
    return {"dates":{"first":min(context),"last":max(context),"sessions":len(context)},
            "calibrated_smh_fraction_in_core":calibration,"diagnostic_mean_smh_fraction_in_core":average,
            "decision_calendar":details,"fit_summary":fits,"reused_prior_nav_sha256":old["nav"]["sha256"],
            "defensive_months":sum(x["downside"]["reduced"] for x in fit_items),
            "defensive_session_count":sum(phase.values()),"sector_ahead_sessions":sum(regime.values()),
            "realized":realized,"accounts":{s:{n:v for (sc,n),v in accounts.items() if s==sc} for s in SCOPES},
            "effects":effects,"nav":{"file":navfile.name,"sha256":digest(navfile),"rows":len(context)*len(accounts)},
            "ledger":{"file":ledger.name,"sha256":digest(ledger),"rows":counts["ledger"],"fills":counts["fills"]}}


def run():
    prior,sha=checked_json(PRIOR_OUT/"METRICS.json")
    sleeve,sleevehash=checked_json(SLEEVE/"METRICS.json")
    if prior["holdout_2026_opened"] or sleeve["holdout_2026_opened"] or digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("prior data boundary or archive changed")
    bank_shas={name:digest(BROKER/name) for name in prior["bank_calendar_sha256"]}
    curve,curve_sha=early_curve()
    if bank_shas!=prior["bank_calendar_sha256"] or curve_sha!=prior["interest_sha256"]:
        raise ValueError("prior settlement or rate basis changed")
    bank=bank_calendar(BROKER)
    # The fixed LLY account is the pre-set branch trigger and already fails both v3.4 routes.
    if any(c["effects"]["unscaled"]["FIXED"]["absolute_pass"] or c["effects"]["matched"]["FIXED"]["risk_pass"]
           for cases in prior["costs"].values() for c in cases.values()):
        raise ValueError("re-evaluate the scope of the conditional core experiment")
    dates,panel,full,_,_=prepare_market()
    xl=with_xlv(dates,panel,full)
    calendar=fixed_calendar(tuple(full),"month")
    design={d:r for d,r in full.items() if d.year<=2021}
    train=monthly_down(panel,design,tuple(d for d in calendar if d in design))
    calibration=target_weight(design,train,sleeve["costs"][COSTS[0]]["long"])
    schedule=monthly_down(panel,full,calendar)
    if any(schedule[d]!=x for d,x in train.items()):
        raise ValueError("later data changed the 2017-2021 calibration")
    estimates=market_covariance(dates,panel,full,calendar)
    LOCAL.mkdir(parents=True,exist_ok=True)
    costs={}
    for cost in COSTS:
        costs[cost]={}
        for window in WINDOWS:
            old=prior["costs"][cost][window]
            context={d:r for d,r in full.items() if d>=date.fromisoformat(old["first"])}
            costs[cost][window]=play(cost,window,old,sleeve["costs"][cost][window],dates,panel,context,
                                     schedule,estimates,calibration,bank,curve)
    (LOCAL/"METRICS.json").write_bytes(serialize({"holdout_2026_opened":False,"prior_sha256_lf":sha,
        "sleeve_sha256_lf":sleevehash,"price_archive_sha256":ARCHIVE_SHA256,"xlv_history":xl,
        "interest_sha256":curve_sha,"bank_calendar_sha256":bank_shas,"costs":costs}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--turn-id")
    modes.add_argument("--reproduce-closed",action="store_true")
    option=parser.parse_args()
    if option.turn_id:
        (OUT/"NATIVE_START.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",option.turn_id)))
    elif not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed task required for reproduction")
    run()
    if option.turn_id:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",option.turn_id)))
