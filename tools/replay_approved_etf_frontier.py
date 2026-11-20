"""Compare previously qualified portfolios with a bounded ETF/cash frontier."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gz
from io import TextIOWrapper
from math import sqrt
from statistics import stdev
import json

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_long_history import (
    LOCAL as RAW_LOCAL, early_curve, estimated_risk, prepare_market, year_span,
)
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import (
    LOCAL as CORE_LOCAL, OUT as CORE_OUT, market_covariance, scaled_policy, summarize,
)
from tools.replay_etf_core_stock_sleeve import LOCAL as SLEEVE_LOCAL, OUT as SLEEVE_OUT
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_portfolio_prototype import SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json

OUT=ROOT/"RESULTS/us-approved-etf-frontier-value-20261120"
LOCAL=ROOT/"DATA/local"/OUT.name
SCOPES=("unscaled","matched")
WINDOWS=("long","restart")
CORE=("QQQ","SMH")
HALF=D(".5")
ZERO,ONE=D(0),D(1)
TOL=D(".01")
COMPLEX=("INV_BAND","COV_BAND","INV_BAND__EXCLUDE__LLY","COV_BAND__EXCLUDE__LLY")
PREVIOUS=(*COMPLEX,"EQUAL_MONTHLY","ETF_HALF",*BENCHMARKS)
SIMPLE_SPECS={"ETF50_INV":(HALF,"INV_BAND"),"QQQ70_INV":(D(".7"),"INV_BAND"),
              "SMH70_INV":(D(".3"),"INV_BAND"),"ETF50_COV":(HALF,"COV_BAND")}


def fraction(target,unit_risk,cap=ONE):
    if target<=0 or unit_risk<=0:
        raise ValueError("calibration needs positive volatility")
    return min(cap,D(str(target))/D(str(unit_risk)))


def etf_weights(qqq_share,gross):
    return {"QQQ":qqq_share*gross,"SMH":(ONE-qqq_share)*gross}


def classify_pair(complex_book,simple_book):
    vol=D(str(complex_book["volatility"]))-D(str(simple_book["volatility"]))
    cagr=D(complex_book["cagr"])-D(simple_book["cagr"])
    mdd=D(complex_book["mdd"])-D(simple_book["mdd"])
    close=abs(vol)<=TOL
    return {"complex_minus_simple_cagr":cagr,"complex_minus_simple_mdd":mdd,
            "complex_minus_simple_end_nav":D(complex_book["end_nav"])-D(simple_book["end_nav"]),
            "complex_minus_simple_vol":vol,"risk_comparable":close,
            "simple_replicates":close and cagr<=D(".005") and mdd<=D(".02"),
            "complex_edge":close and cagr>=D(".01") and mdd>=D("-.02")}


def calibrate(dates,panel,history):
    training=[i for i,d in enumerate(dates) if 2017<=d.year<=2021]
    levels=history["accounts"]["unscaled"]
    output={}
    for name,(weight,anchor) in SIMPLE_SPECS.items():
        series=[]
        for i in training:
            q,h=(panel[s][i].close/panel[s][i-1].close-ONE for s in CORE)
            series.append(float(q*weight+h*(ONE-weight)))
        sigma=stdev(series)*sqrt(252)
        target=levels[anchor]["modes"]["net"]["periods"]["2017-2021"]["volatility"]
        output[name]={"qqq_share":weight,"target":anchor,"target_volatility":target,
                      "unit_etf_volatility":sigma,"stock_fraction":fraction(target,sigma),
                      "sessions":len(training),"last_date":dates[training[-1]]}
    return output


def verified(root,meta):
    path=root/meta["file"]
    if digest(path)!=meta["sha256"]:
        raise ValueError(f"predecessor file hash changed: {path.name}")
    return path


def read_nav(path,account_names,wanted_scopes,net_column):
    paths=defaultdict(lambda:{"zero":{},"net":{}})
    with gz(path,"rt",encoding="utf-8",newline="") as stream:
        for r in DictReader(stream):
            scope,n=r["scope"],r["account"]
            if scope not in wanted_scopes or n not in account_names:
                continue
            values=paths[scope,n]
            day=date.fromisoformat(r["valuation_date_us"])
            if day in values["net"]:
                raise ValueError("duplicate date in prior NAV")
            values["net"][day]=D(r[net_column])
            values["zero"][day]=D(r["nav_zero_usd"])
    return dict(paths)


def old_accounts(core,sleeve,context):
    first=verified(CORE_LOCAL,core["all_nav"])
    second=verified(SLEEVE_LOCAL,sleeve["nav"])
    nav=read_nav(first,PREVIOUS,SCOPES,"nav_conservative_interest_usd")
    nav.update(read_nav(second,("FIXED",),("unscaled",),"nav_net_usd"))
    accounts={(s,n):core["accounts"][s][n] for s in SCOPES for n in PREVIOUS}
    accounts["unscaled","FIXED"]=sleeve["accounts"]["unscaled"]["FIXED"]
    for k,summary in accounts.items():
        for mode,values in nav[k].items():
            if tuple(values)!=tuple(context) or values[max(context)]!=D(summary["modes"][mode]["periods"]["full"]["end_nav"]):
                raise ValueError("old account identity differs from published summary")
    return nav,accounts


def make_plans(calendar,core,sleeve,estimates,calibration):
    out={scope:{} for scope in SCOPES}
    for day in calendar:
        key=day.isoformat()
        snapshot=core["sizing"][key]
        est=estimates[day]
        if snapshot["asof"]!=est["asof"].isoformat() or est["asof"]>=day:
            raise ValueError("preopen risk timing changed")
        budget=D(snapshot["risk_target"])
        raw={n:etf_weights(D(x["qqq_share"]),D(x["stock_fraction"])) for n,x in calibration.items()}
        scaled={}
        # NEW matched FIXED uses the same covariance and budget as all reused matched ETF accounts.
        w={s:D(v) for s,v in sleeve["monthly_signals"][key]["desired_weights"]["FIXED"].items()}
        for n,weights in {**raw,"FIXED":w}.items():
            unit=estimated_risk(weights,est["cov"],est["symbols"])*sqrt(252)
            factor=fraction(budget,unit)
            scaled[n]={s:v*factor for s,v in weights.items()}
        for s,weights in zip(SCOPES,(raw,scaled)):
            out[s][day]={"asof":est["asof"],"desired_weights":weights,"shared_risk_target":budget}
    return out


def collect_daily(path,keys,nav):
    result=defaultdict(dict)
    with gz(path,"rt",encoding="utf-8") as stream:
        for line in stream:
            row=json.loads(line)
            identity=(row.get("scope","unscaled"),row["account"])
            if identity not in keys:
                continue
            day=date.fromisoformat(row["day"])
            if day in result[identity] or D(row["nav_net"])!=nav[identity]["net"][day]:
                raise ValueError("old position ledger does not reproduce verified NAV")
            result[identity][day]=daily_record(row)
    return dict(result)


def daily_record(row):
    fees=sum((D(f[k]) for f in row["executions"] if f["shares"]!=0
              for k in ("commission","slippage","section31")),ZERO)
    turnover=sum((abs(f["shares"])*D(f["price"]) for f in row["executions"] if f["shares"]!=0),ZERO)/D(row["prior_nav"])
    return D(row["exposure"]),D(row["buying_power"]),fees,turnover


def old_daily(core,sleeve,nav):
    sources=defaultdict(set)
    for s in SCOPES:
        for n in PREVIOUS:
            idn=core["account_identity"][s][n]
            if idn["type"]=="REUSED_EXACT":
                path=verified(RAW_LOCAL,{"file":idn["predecessor_ledger"],"sha256":idn["predecessor_ledger_sha256"]})
            else:
                path=verified(CORE_LOCAL,core["new_ledger"])
            sources[path].add((s,n))
    sources[verified(SLEEVE_LOCAL,sleeve["new_ledger"])].add(("unscaled","FIXED"))
    daily={}
    for path,keys in sources.items():
        daily.update(collect_daily(path,keys,nav))
    if set(daily)!=set(nav) or any(tuple(x)!=tuple(nav[k]["net"]) for k,x in daily.items()):
        raise ValueError("missing daily position proof in prior ledger")
    return daily,{str(path.name):digest(path) for path in sources}


def mechanics(days,parts):
    subset=[v for d,v in days.items() if parts is None or parts[0]<=d.year<=parts[-1]]
    return {"mean_equity_exposure":sum(v[0] for v in subset)/len(subset),
        "mean_idle_cash_ratio":ONE-sum(v[0] for v in subset)/len(subset),
        "mean_buying_power_usd":sum(v[1] for v in subset)/len(subset),
        "cost_usd":sum(v[2] for v in subset),
        "total_two_way_turnover":sum(v[3] for v in subset)}


def play(cost,window,core,sleeve,dates,panel,context,estimates,calibration,bank,curve):
    paths,accounts=old_accounts(core,sleeve,context)
    daily,ledger_hashes=old_daily(core,sleeve,paths)
    calendar=fixed_calendar(tuple(context),"month")
    plans=make_plans(calendar,core,sleeve,estimates,calibration)
    name=f"{window.upper()}_{cost}"
    ledger=LOCAL/f"LEDGER_{name}.jsonl.gz"
    nav_file=LOCAL/f"NAV_{name}.csv.gz"
    counts={"rows":0,"fills":0}
    cash_proofs={}
    args=(dates,panel,bank,{}, {min(context):{}}, HISTORICAL,context,{},last_execution_day(dates,bank))
    with ledger.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as stream:
        for scope in SCOPES:
            order=tuple(calibration)+(("FIXED",) if scope=="matched" else ())
            for n in order:
                rows=replay("prototype",SCENARIOS[cost],*args,
                            policy=scaled_policy(n,plans[scope]),rebalance_calendar=calendar)
                allowed=HISTORICAL if n=="FIXED" else CORE
                stock_check=audit_daily(rows,panel,context,allowed)
                stock=stats(rows,year_span(min(context),max(context).year))
                stock["filled_orders"]=sum(f["shares"]!=0 for r in rows for f in r["executions"])
                loaded=[json.loads(serialize(r)) for r in rows]
                balances,proof=expected_cash_rows(loaded,stock,start=min(context),market_days=len(context),symbols=allowed)
                values,interest=overlay(balances,curve,lambda _:None)
                nav={mode:{r["day"]:r["nav"] for r in seq} for mode,seq in values.items()}
                key=(scope,n)
                paths[key]=nav
                account=summarize(nav,stock)
                for data in account["modes"].values():
                    for roll in data["rolling"].values():
                        del roll["returns"]
                accounts[key]=account
                daily[key]={r["day"]:daily_record(r) for r in rows}
                for r in rows:
                    d=r["day"]
                    if d in plans[scope]:
                        policy=plans[scope][d]
                        if policy["asof"]!=r["asof"] or r["asof"]>=d or policy["desired_weights"][n]!=r["targets"]:
                            raise ValueError("new ledger differs from pre-open target")
                    stream.write(serialize({"scope":scope,"account":n,"nav_net":nav["net"][d],**r}))
                counts["rows"]+=len(rows)
                counts["fills"]+=stock["filled_orders"]
                cash_proofs[f"{scope}/{n}"]={"pos":stock_check,"cash":proof,
                    "annual_net_interest":{y:x["net_interest"] for y,x in interest.items()}}
    with nav_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as packed, \
         TextIOWrapper(packed,encoding="utf-8",newline="") as stream:
        table=writer(stream,lineterminator="\n")
        table.writerow(("scope","account","date","nav_zero_usd","nav_net_usd"))
        for (scope,n),nav in paths.items():
            table.writerows((scope,n,d,nav["zero"][d],nav["net"][d]) for d in context)
    ops,pairs,v34={s:{} for s in SCOPES},{s:{} for s in SCOPES},{s:{} for s in SCOPES}
    for (scope,n),account in accounts.items():
        periods=account["modes"]["net"]["periods"]
        ops[scope][n]={p:mechanics(daily[scope,n],None if p=="full" else tuple(map(int,p.split("-")))) for p in periods}
        if n in BENCHMARKS:
            continue
        v34[scope][n]={}
        for p,a in periods.items():
            tests={b:classify_pair(a,accounts[scope,b]["modes"]["net"]["periods"][p]) for b in BENCHMARKS}
            better=all(x["complex_minus_simple_cagr"]>0 for x in tests.values())
            v34[scope][n][p]={"comparisons":tests,
                "absolute_pass":scope=="unscaled" and better and a["volatility"]<=.25 and D(a["mdd"])>=D("-.30"),
                "same_risk_pass":scope=="matched" and better and all(x["risk_comparable"] for x in tests.values())}
        if n in (*COMPLEX,"FIXED","EQUAL_MONTHLY"):
            pairs[scope][n]={b:{p:classify_pair(a,accounts[scope,b]["modes"]["net"]["periods"][p])
                 for p,a in periods.items()} for b in ("ETF_HALF",*calibration)}
    print(cost,window,len(accounts),"accounts",counts,flush=True)
    return {"first":min(context),"last":max(context),"days":len(context),
        "accounts":{s:{n:a for (ss,n),a in accounts.items() if ss==s} for s in SCOPES},
        "cash_day_summary":ops,"v34":v34,"pairs":pairs,"cash_proofs":cash_proofs,
        "plans":{scope:{day.isoformat():row for day,row in plan.items()} for scope,plan in plans.items()},
        "reused_nav_sha256":[core["all_nav"]["sha256"],sleeve["nav"]["sha256"]],
        "reused_ledgers_sha256":ledger_hashes,
        "nav":{"file":nav_file.name,"sha256":digest(nav_file),"rows":len(accounts)*len(context)},
        "ledger":{"file":ledger.name,"sha256":digest(ledger),**counts}}


def across(costs):
    result={}
    for scope in SCOPES:
        result[scope]={}
        for name in COMPLEX:
            cases=[r["pairs"][scope][name] for windows in costs.values() for k,r in windows.items()
                   for period in ("full","2022-2025") if k=="long"]
            cases.extend(r["pairs"][scope][name] for w in costs.values() for k,r in w.items() if k=="restart")
            periods=[p for _ in costs for p in ("full","2022-2025")]+["full"]*len(costs)
            arms=tuple(SIMPLE_SPECS)
            table=[[p[n][period] for n in arms] for p,period in zip(cases,periods)]
            comparable=[[r for r in row if r["risk_comparable"]] for row in table]
            result[scope][name]={
                "risk_covered_cases":sum(bool(group) for group in comparable),
                "total_cases":len(table),
                "simple_replicators":[arm for i,arm in enumerate(arms) if all(row[i]["simple_replicates"] for row in table)],
                "complex_edge_in_all_cases":all(group and all(x["complex_edge"] for x in group) for group in comparable)}
    return result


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
    core,core_hash=checked_json(CORE_OUT/"METRICS.json")
    sleeve,sleeve_hash=checked_json(SLEEVE_OUT/"METRICS.json")
    if core["holdout_2026_opened"] or sleeve["holdout_2026_opened"] or digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("prior data boundary changed")
    dates,panel,full,_,_=prepare_market()
    calibration=calibrate(dates,panel,core["costs"][COSTS[0]]["long"])
    if option.calibrate_only:
        print(serialize(calibration).decode("utf-8").strip())
        return
    frozen=json.loads((OUT/"CALIBRATION.json").read_bytes())
    if frozen!=json.loads(serialize(calibration)):
        raise ValueError("calibration differs from the pre-frozen file")
    bank_shas={name:digest(BROKER/name) for name in core["bank_calendar_sha256"]}
    curve,curve_sha=early_curve()
    if bank_shas!=core["bank_calendar_sha256"] or curve_sha!=core["earlier_interest_sha256_lf"]:
        raise ValueError("settlement or cash interest identity differs")
    bank=bank_calendar(BROKER)
    estimates=market_covariance(dates,panel,full,fixed_calendar(tuple(full),"month"))
    LOCAL.mkdir(parents=True,exist_ok=True)
    costs={}
    for cost in COSTS:
        costs[cost]={}
        for window in WINDOWS:
            source=core["costs"][cost][window]
            context={d:i for d,i in full.items() if d>=date.fromisoformat(source["first_day"])}
            costs[cost][window]=play(cost,window,source,sleeve["costs"][cost][window],dates,panel,
                                     context,estimates,calibration,bank,curve)
    (LOCAL/"METRICS.json").write_bytes(serialize({"core_metrics_sha256_lf":core_hash,"sleeve_metrics_sha256_lf":sleeve_hash,
        "price_archive_sha256":ARCHIVE_SHA256,"interest_sha256":curve_sha,"bank_calendar_sha256":bank_shas,
        "holdout_2026_opened":False,"calibration":calibration,"costs":costs,"across_required_cases":across(costs)}))
    if option.turn_id:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",option.turn_id)))


if __name__=="__main__":
    main()
