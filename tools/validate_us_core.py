"""Core-v3.4 ETF-relative comparison with causal volatility targeting and USD export."""
import argparse
from collections import defaultdict, deque
import csv
from datetime import date
from decimal import Decimal as D, InvalidOperation
import hashlib
import json
from math import sqrt
from pathlib import Path
from statistics import median, stdev

from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT
from tools.replay_c2_portfolio_optimization import audit
from tools.replay_c3_weekly_equal import month_windows, paired_window
from tools.replay_pit_return_discovery import COMMON_COSTS
from tools.replay_portfolio_prototype import SCENARIOS, replay, replay_inputs, serialize, stats

TASK="us-core-etf-relative-return-risk-validation-20261112"
C1="us-c1-portfolio-prototype-20261110"
ON_TASK="us-c2-strong-holdings-capital-reallocation-20261110"
BENCHMARKS=("SPY","QQQ","SMH")
NAMES=("ON",*BENCHMARKS)
BUDGETS=(D(".12"),D(".16"))
ZERO,ONE=D(0),D(1)
RISK_LIMIT=D(".25")


def risk_scale(past,target):
    volatility=D(str(stdev(map(float,past))*sqrt(252))) if len(past)>1 else ZERO
    return min(ONE,target/volatility) if volatility>ZERO else ONE


def windows(count,months):
    return list(range(max(0,count-months+1)))


def restore(value):
    if isinstance(value,list):
        return [restore(v) for v in value]
    if isinstance(value,dict):
        return {k:restore(v) for k,v in value.items()}
    if isinstance(value,str):
        if len(value)==10 and value[4:5]=="-" and value[7:8]=="-":
            try:
                return date.fromisoformat(value)
            except ValueError:
                pass
        try:
            return D(value)
        except InvalidOperation:
            pass
    return value


def source_accounts():
    result={cost:{} for cost in COMMON_COSTS}
    receipts={}
    for task,names,alias in ((ON_TASK,{"ON"},"ON"),(C1,set(BENCHMARKS),None)):
        public=json.loads((ROOT/"RESULTS"/task/"SOURCES.json").read_bytes())
        raw_path=LOCAL/task/"LEDGERS.jsonl"
        digest=hashlib.sha256()
        with raw_path.open("rb") as stream:
            for line in stream:
                digest.update(line)
                record=json.loads(line)
                cost,name=record["scenario"],record["name"]
                if cost not in result or name not in names:
                    continue
                if hashlib.sha256(line).hexdigest()!=public["account_sha256"][cost][name]:
                    raise ValueError(f"frozen source account changed {cost}/{name}")
                result[cost][alias or name]=restore(record["daily"])
        expected=public.get("local_ledgers_sha256",public.get("ledgers_sha256"))
        if digest.hexdigest()!=expected:
            raise ValueError(f"frozen source ledger changed {task}")
        receipts[task]={"sha256":expected,"account_sha256":public["account_sha256"]}
    if any(set(row)!=set(NAMES) for row in result.values()):
        raise ValueError("incomplete fixed baseline comparison")
    return result,receipts


def target_policy(rows,sessions,panel,target):
    lookup={row["day"]:j for j,row in enumerate(rows)}
    index={d:i for i,d in enumerate(sessions)}
    weights={}
    scales=[]
    def policy(day,info,selected,positions,monthly):
        nonlocal weights
        j=lookup[day]
        prior=rows[j-1] if j else None
        changes=bool(prior and (j==1 or prior["positions"]!=rows[j-2]["positions"]))
        if monthly or changes:
            if j>=63:
                past=[row["nav"]/row["prior_nav"]-ONE for row in rows[j-63:j]]
                fallback=False
            else:
                i=index[day]
                spy=panel["SPY"]
                past=[spy[k].close/spy[k-1].close-ONE for k in range(i-63,i)]
                fallback=True
            scale=risk_scale(past,target)
            if prior:
                weights={s:scale*q*panel[s][info["i"]-1].close/prior["nav"]
                         for s,q in prior["positions"].items() if q}
            else:
                weights={}
            scales.append({"day":day,"asof":info["marks"] and sessions[info["i"]-1],
                           "scale":scale,"fallback_spy":fallback})
        if sum(weights.values(),ZERO)>ONE+D("1e-20"):
            raise ValueError("volatility matching generated leverage")
        return tuple(weights),{},weights,{"target_volatility":target,
            "last_risk_decision":scales[-1]["day"],"risk_multiplier":scales[-1]["scale"],
            "source_asof":prior["day"] if prior else None}
    return policy,scales


def fifo_quality(rows):
    lots=defaultdict(deque)
    returns=[]
    profits=[]
    for row in rows:
        for fill in row["executions"]:
            s,q=fill["symbol"],fill["shares"]
            if not q:
                continue
            fee=fill["fee"]
            if q>0:
                lots[s].append([q,fill["price"]+fee/q])
                continue
            count=-q
            proceeds=fill["price"]-fee/count
            while count:
                if not lots[s]:
                    raise ValueError("FIFO exit exceeds opening fills")
                shares,cost=lots[s][0]
                closed=min(count,shares)
                returns.append(proceeds/cost-ONE)
                profits.append(closed*(proceeds-cost))
                count-=closed
                lots[s][0][0]-=closed
                if lots[s][0][0]==0:
                    lots[s].popleft()
    return {"closed_pairs":len(returns),"open_units":sum(q for queue in lots.values() for q,_ in queue),
            "positive_fraction":D(sum(v>0 for v in returns))/len(returns) if returns else None,
            "median_net_return":median(returns) if returns else None,
            "realized_net_pnl":sum(profits,ZERO),
            "unit":"FIFO matched fill fragment, not independent strategy trade"}


def account_metrics(rows):
    returns=[r["nav"]/r["prior_nav"]-ONE for r in rows]
    down=[min(ZERO,v) for v in returns]
    ordered=sorted(returns)
    tail_count=max(1,int(len(ordered)*.05))
    full=stats(rows,9)
    annual={y:stats([r for r in rows if r["day"].year==y],1) for y in range(2017,2026)}
    yreturns=[v["net_return"] for v in annual.values()]
    daily=[r["day"] for r in rows]
    rolling={}
    for span in (12,36):
        intervals=month_windows(daily,span)
        data=[paired_window(rows[a:b],D(span)/12) for a,b in intervals]
        values=[v["net_return"] for v in data]
        rolling[span]={"count":len(data),"median_net_return":median(values),
                       "positive_fraction":D(sum(v>0 for v in values))/len(values),
                       "worst_net_return":min(values),"windows":data}
    return {**full,"annual":annual,
            "periods":{f"{a}-{b}":paired_window([r for r in rows if a<=r["day"].year<=b],b-a+1)
                       for a,b in ((2017,2018),(2019,2021),(2022,2025))},
            "realized_volatility":D(str(stdev(map(float,returns))*sqrt(252))),
            "downside_deviation":D(str(sqrt(sum(float(v*v) for v in down)/len(down))*sqrt(252))),
            "var_5pct_daily":ordered[tail_count-1],
            "es_5pct_daily":sum(ordered[:tail_count],ZERO)/tail_count,
            "annual_median_net_return":median(yreturns),
            "annual_positive_fraction":D(sum(v>0 for v in yreturns))/len(yreturns),
            "rolling":rolling,"trade_quality":fifo_quality(rows)}


def qualification(metrics):
    result={}
    for cost,accounts in metrics.items():
        raw=accounts["ON_raw"]
        best=max(accounts[f"{s}_raw"]["cagr"] for s in BENCHMARKS)
        result[cost]={"absolute_return_pass":raw["cagr"]>best and raw["mdd"]>=-RISK_LIMIT,
                      "absolute_cagr_gap":raw["cagr"]-best}
        for budget in BUDGETS:
            suffix=f"{int(budget*100)}v"
            a=accounts[f"ON_{suffix}"]
            beats=all(a["cagr"]>accounts[f"{s}_{suffix}"]["cagr"] for s in BENCHMARKS)
            slices={p:all(a["periods"][p]["cagr"]>=accounts[f"{s}_{suffix}"]["periods"][p]["cagr"]
                          for s in BENCHMARKS) for p in ("2019-2021","2022-2025")}
            result[cost][suffix]={"full_period_beats_all":beats,"mdd_budget_pass":a["mdd"]>=-RISK_LIMIT,
                                 "periods_beats_all":slices,
                                 "pass":beats and a["mdd"]>=-RISK_LIMIT and all(slices.values())}
    return result


def run(output):
    shadows,source=source_accounts()
    *args,frozen=replay_inputs()
    sessions,panel,*_=args
    output.mkdir(parents=True,exist_ok=True)
    accounts,fingerprints,risk_decisions,stress={}, {},{},{}
    ledger_digest=hashlib.sha256()
    nav_path=output/"USD_NAV_EXPORT.csv"
    with (output/"LEDGERS.jsonl").open("wb") as ledger,nav_path.open("w",newline="",encoding="utf-8") as nav_file:
        export=csv.writer(nav_file)
        export.writerow(("scenario","account","day","currency","nav","net_daily_return","commission","section31","slippage","exposure"))
        for cost in COMMON_COSTS:
            scenario=SCENARIOS[cost]
            accounts[cost],fingerprints[cost],risk_decisions[cost]={},{},{}
            book={}
            for name in NAMES:
                book[f"{name}_raw"]=shadows[cost][name]
                for budget in BUDGETS:
                    suffix=f"{name}_{int(budget*100)}v"
                    policy,decisions=target_policy(shadows[cost][name],sessions,panel,budget)
                    book[suffix]=replay("prototype",scenario,*args,policy=policy)
                    risk_decisions[cost][suffix]=decisions
            for name,rows in book.items():
                accounts[cost][name]=account_metrics(rows)
                data=serialize({"scenario":cost,"name":name,"daily":rows})
                ledger.write(data)
                ledger_digest.update(data)
                fingerprints[cost][name]=hashlib.sha256(data).hexdigest()
                for row in rows:
                    fills=[f for f in row["executions"] if f["shares"]]
                    fees=[sum((f[k] for f in fills),ZERO) for k in ("commission","section31","slippage")]
                    export.writerow((cost,name,row["day"],"USD",row["nav"],row["nav"]/row["prior_nav"]-ONE,*fees,row["exposure"]))
            stress[cost]={}
            for suffix in ("raw","12v","16v"):
                a=book[f"ON_{suffix}"]
                for benchmark in BENCHMARKS:
                    b=book[f"{benchmark}_{suffix}"]
                    pairs=[(x["nav"]/x["prior_nav"]-ONE,y["nav"]/y["prior_nav"]-ONE)
                           for x,y in zip(a,b,strict=True)]
                    stressful=[(x,y) for x,y in pairs if y<=D("-.02")]
                    stress[cost][f"ON_vs_{benchmark}_{suffix}"]={
                        "benchmark_below_minus_2pct_days":len(stressful),
                        "candidate_negative_fraction":D(sum(x<0 for x,y in stressful))/len(stressful) if stressful else None,
                        "candidate_mean_return":sum((x for x,y in stressful),ZERO)/len(stressful) if stressful else None}
            print(cost,[(k,round(v["cagr"]*100,3),round(v["mdd"]*100,3)) for k,v in accounts[cost].items()],flush=True)
    payload=serialize({"accounts":accounts,"qualification":qualification(accounts),"stress_co_declines":stress})
    (output/"METRICS.json").write_bytes(payload)
    (output/"RISK_DECISIONS.json").write_bytes(serialize(risk_decisions))
    (output/"EXPORT_METADATA.json").write_bytes(serialize({
        "currency":"USD","initial_capital":CAPITAL,"timezone":"US exchange session date",
        "execution":"004 frozen preopen one batch, maximum 15 tickets; BANK_ONLY",
        "fees":"public commission scenarios; date-specific Section31; named slippage, actual personal fees UNKNOWN",
        "cash_asset":"zero interest USD modeled cash","dividends":"embedded in vendor adjusted proxy; no independent withholding",
        "fx":"UNKNOWN_NOT_CONVERTED","source":"frozen Stooq 2016 warmup/2017-2025","seal":"2026_SEALED"}))
    (output/"RECEIPT.json").write_bytes(serialize({"arms":tuple(accounts[COMMON_COSTS[0]]),
        "frozen":frozen,"source":source,"budgets":BUDGETS,"risk_limit":RISK_LIMIT,
        "account_sha256":fingerprints,"ledgers_sha256":ledger_digest.hexdigest(),
        "metrics_sha256":hashlib.sha256(payload).hexdigest(),
        "local_exports_sha256":{n:hashlib.sha256((output/n).read_bytes()).hexdigest()
                               for n in ("USD_NAV_EXPORT.csv","RISK_DECISIONS.json","EXPORT_METADATA.json")}}))


def audit_all(output):
    audit(output,scenarios=COMMON_COSTS)
    receipt=json.loads((output/"RECEIPT.json").read_bytes())
    for name,expected in receipt["local_exports_sha256"].items():
        if hashlib.sha256((output/name).read_bytes()).hexdigest()!=expected:
            raise ValueError(f"USD export changed: {name}")
    decisions=json.loads((output/"RISK_DECISIONS.json").read_bytes())
    decision_count=0
    for cases in decisions.values():
        for rows in cases.values():
            for row in rows:
                if row["asof"]>=row["day"] or not ZERO<D(row["scale"])<=ONE:
                    raise ValueError("risk control used a future or leveraged input")
                decision_count+=1
    sums=defaultdict(lambda:[0,None,ZERO,ZERO,ZERO])
    with (output/"USD_NAV_EXPORT.csv").open(encoding="utf-8",newline="") as stream:
        for row in csv.DictReader(stream):
            key=(row["scenario"],row["account"])
            count,last,*_=sums[key]
            if row["currency"]!="USD" or (last and last>=row["day"]):
                raise ValueError("USD export clock or currency mismatch")
            sums[key][0]+=1
            sums[key][1]=row["day"]
            for i,n in enumerate(("commission","section31","slippage"),2):
                sums[key][i]+=D(row[n])
    metrics=json.loads((output/"METRICS.json").read_bytes())["accounts"]
    if len(sums)!=len(COMMON_COSTS)*12:
        raise ValueError("missing exported account")
    for (cost,arm),values in sums.items():
        count,last,*totals=values
        expected=metrics[cost][arm]
        if count!=2262 or last!="2025-12-31" or any(
                value!=D(expected[name]) for name,value in zip(("commission","section31","slippage"),totals)):
            raise ValueError("export accounting mismatch")
    path=output/"AUDIT.json"
    result=json.loads(path.read_bytes())
    result.update(usd_export_rows=sum(x[0] for x in sums.values()),risk_decisions=decision_count,
                  export_status="PASS",causal_risk_clock="PASS")
    path.write_bytes(serialize(result))
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=LOCAL/TASK)
    parser.add_argument("--audit",action="store_true")
    opts=parser.parse_args()
    if opts.audit:
        audit_all(opts.output)
    else:
        run(opts.output)
