"""Replay the fixed 2x2 satellite-by-G interaction with three ledger controls."""
import argparse
from collections import defaultdict
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
from statistics import correlation

from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT, build_panel, load_prices
from tools.replay_fubon_buying_power import BrokerExecution, plain
from tools.replay_g_etf_priority import (
    RESULT as G_RESULT, WORK as G_WORK, difference_by_leg, log_components, prepare,
    settlement_audit, target_weights, verified_json,
)
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, quarter_inputs, replay
from tools.replay_gim_timing import ARCHIVE
from tools.replay_i_policy_overlap import longest_underwater
from tools.replay_quality_chip_budget import (
    CLOSE_RECEIPT, RESULT as QUALITY_RESULT, WORK as QUALITY_WORK,
    common_drawdowns, read_close_receipt, reconcile_close_marks,
)
from tools.replay_v3_batch import encode, summary

TASK = "us-c2-soxx-g-frontier-interaction-20261109"
RESULT = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
ARMS = ("A0", "A1", "C0", "C1", "QQQ", "SPY")
SYMBOLS = ("QQQ", "XLK", "XLI", "XLU", "SOXX")
PARTS = ("stock_exposure_at_qqq", "stock_mix", "fees_and_slippage", "residual")


def terminal_interaction(nav):
    return (nav["C1"]/nav["C0"]).ln()-(nav["A1"]/nav["A0"]).ln()


def mdd_mark_threshold(navs, marked_values, mdd):
    """Smallest common relative price error that can deepen a drawdown."""
    ratio = ONE+mdd
    candidates = set()
    for i in marked_values:
        candidates.update((j,i) for j in range(i))
        candidates.update((i,j) for j in range(i+1,len(navs)))
    return min(max(ZERO,navs[j]-ratio*navs[i])/
               (marked_values.get(j,ZERO)+ratio*marked_values.get(i,ZERO)) for i,j in candidates)


def qual_audit(quality, old, metrics):
    evidence = quality["preflight"]["close_mark_basis"]
    if digest(CLOSE_RECEIPT) != evidence["receipt_sha256"]:
        raise ValueError("QUAL mark-only receipt changed")
    archive = load_prices(ARCHIVE,{"QUAL":"20160104"})["QUAL"]
    dates = evidence["mark_only_days"]
    marks,basis = reconcile_close_marks(archive,read_close_receipt(CLOSE_RECEIPT),dates)
    if plain(basis) != {k:v for k,v in evidence.items() if k!="receipt_sha256"}:
        raise ValueError("QUAL close basis changed")
    prices = {f"{d[:4]}-{d[4:6]}-{d[6:]}":marks[d].close for d in dates}
    error = D(evidence["maximum_relative_basis_error"])
    result = {}
    for key,case in old.items():
        if any(order["day"] in prices for order in case["orders"]):
            raise ValueError("QUAL audit found an order on a mark-only date")
        days = case["daily"]
        if any(row["day"] in prices for row,following in zip(days,days[1:]) if row["day"][:4]!=following["day"][:4]):
            raise ValueError("QUAL gap intersects an annual valuation")
        if not key.endswith(("/B","/E")):
            continue
        navs = [CAPITAL]+[D(row["nav"]) for row in days]
        exposure = {i:D(row["positions"].get("QUAL",0))*prices[row["day"]]
                    for i,row in enumerate(days,1) if row["day"] in prices}
        mdd = D(metrics["accounts"][key]["full"]["mdd"])
        peak, mdd_without = CAPITAL,ZERO
        for i,nav in enumerate(navs):
            if i not in exposure:
                peak=max(peak,nav)
                mdd_without=min(mdd_without,nav/peak-ONE)
        threshold=mdd_mark_threshold(navs,exposure,mdd)
        if mdd_without!=mdd or threshold<=error:
            raise ValueError("QUAL mark sensitivity exceeds the admitted non-material range")
        result[key]={"mdd":mdd,"mdd_excluding_mark_days":mdd_without,
                     "min_relative_qual_price_error_for_deeper_mdd":threshold,
                     "max_nav_error_at_anchor_dispersion":max(value*error/navs[i] for i,value in exposure.items())}
    return {"decision":"NON_MATERIAL_NO_REPAIR","accounts_audited":len(old),"dates":list(prices),
            "mark_receipt_sha256":evidence["receipt_sha256"],"annual_nav_affected":False,
            "no_orders_or_retries":True,"max_close_basis_dispersion":error,"qual_exposed_cases":result,
            "scope":"MDD sensitivity treats three QUAL close marks independently; no claim about all daily risk statistics."}


def preflight():
    g = json.loads((G_RESULT/"SOURCES.json").read_bytes())
    quality = json.loads((QUALITY_RESULT/"SOURCES.json").read_bytes())
    sessions,panel,path,bank,frozen,_,_ = prepare()
    if plain(frozen)!=g["signal"]:
        raise ValueError("G cap clock changed")
    old_g = verified_json(G_WORK/"seed17/LEDGERS.json",g["local_ledger_sha256"])
    verified_json(G_RESULT/"METRICS.json",g["metrics_sha256"])
    old = verified_json(QUALITY_WORK/"seed17/LEDGERS.json",quality["local_ledger_sha256"])
    metrics = verified_json(QUALITY_RESULT/"METRICS.json",quality["metrics_sha256"])
    audit = qual_audit(quality,old,metrics)
    starts={"SOXX":"20160104","SPY":"20160104"}
    prices=load_prices(ARCHIVE,starts)
    soxx_sha=hashlib.sha256(encode({day:vars(bar) for day,bar in prices["SOXX"].items()})).hexdigest()
    if soxx_sha!=quality["preflight"]["coverage"]["SOXX"]["archive_series_sha256"]:
        raise ValueError("SOXX differs from the admitted C0 history")
    _,added=build_panel(prices,starts)
    panel["SOXX"]=added["SOXX"]
    for bps in (0,10,25):
        if old[f"{bps}/A"]!=old_g[f"QQQ/{bps}/A"]:
            raise ValueError("A0 archives differ")
    receipt={"archive_sha256":frozen["archive_sha256"],"cap_path_sha256":frozen["path_sha256"],
             "cap_counts":frozen["cap_days"],"changes":frozen["changes"],
             "bank_calendar_sha256":frozen["bank_calendar_sha256"],
             "prior_g_metrics_sha256":g["metrics_sha256"],"prior_g_ledgers_sha256":g["local_ledger_sha256"],
             "prior_c1_metrics_sha256":quality["metrics_sha256"],"prior_c1_ledgers_sha256":quality["local_ledger_sha256"],
             "soxx_series_sha256":soxx_sha,"qual_materiality":audit,"soxx_holdings_snapshot":quality["holdings_snapshot"]}
    return (sessions,panel,path,bank,old,old_g),receipt


def pair_log_parts(left,right,panel,index):
    before=[{"nav":CAPITAL,"positions":{}}]*2
    orders=[{order["day"]:order["fills"] for order in case["orders"]} for case in (left,right)]
    years=defaultdict(lambda:[ZERO]*len(PARTS))
    for rows in zip(left["daily"],right["daily"],strict=True):
        day=rows[0]["day"]
        if day!=rows[1]["day"]:
            raise ValueError("Matched attribution calendars differ")
        i=index[day]
        closes={s:panel[s][i-1].close for s in SYMBOLS}
        opens={s:panel[s][i].opening for s in SYMBOLS}
        terminal={s:panel[s][i].close for s in SYMBOLS}
        exposure=mix=ZERO
        for positions,start,end in ((before,closes,opens),(rows,opens,terminal)):
            w=[{s:row["positions"].get(s,0)*start[s]/prev["nav"] for s in SYMBOLS}
               for row,prev in zip(positions,before,strict=True)]
            moves={s:end[s]/start[s]-ONE for s in SYMBOLS}
            e,c=difference_by_leg(*w,moves,moves["QQQ"])
            exposure+=e
            mix+=c
        costs=[sum((f["fee"]+abs(f["units"])*abs(f["price"]-opens[f["ticker"]])
                    for f in ledger.get(day,[])),ZERO)/prev["nav"]
               for ledger,prev in zip(orders,before,strict=True)]
        returns=[row["nav"]/prev["nav"]-ONE for row,prev in zip(rows,before,strict=True)]
        cost_effect=costs[1]-costs[0]
        residual=returns[0]-returns[1]-exposure-mix-cost_effect
        if abs(residual)>D("1e-22"):
            raise ValueError("Matched portfolio P&L does not reconcile")
        for k,value in enumerate(log_components(*returns,(exposure,mix,cost_effect,residual))):
            years[day.year][k]+=value
        before=rows
    total=[sum(year[k] for year in years.values()) for k in range(len(PARTS))]
    exact=(before[0]["nav"]/before[1]["nav"]).ln()
    if abs(exact-sum(total))>D("1e-22"):
        raise ValueError("Annual attribution does not close")
    return {"log_delta":exact,"full":dict(zip(PARTS,total)),
            "annual":{str(y):dict(zip(PARTS,parts)) for y,parts in years.items()}}


def restore_receipts(case,control,path):
    rows,base=case["daily"],control["daily"]
    orders={o["day"]:o for o in case["orders"]}
    receipts=[]
    for i in range(1,len(rows)):
        day=rows[i]["day"]
        cap=path[day][0]
        if cap<=path[rows[i-1]["day"]][0]:
            continue
        end=next((j for j in range(i+1,len(rows)) if path[rows[j]["day"]][0]!=cap),len(rows))
        first_buy=next((j for j in range(i,end)
                        if any(f["units"]>0 for f in orders.get(rows[j]["day"],{}).get("fills",[]))),None)
        stop=min(i+4,len(rows)-1)
        today=orders.get(day,{})
        receipts.append({"date":day,"from_cap":path[rows[i-1]["day"]][0],"to_cap":cap,
                         "close_equity_exposure":rows[i]["exposure"],"close_cash_balance":rows[i]["cash"],
                         "cash_available":rows[i]["available"],"same_open_buying_power_shortage":
                         sorted(s for s,reason in today.get("skipped",{}).items() if reason=="INSUFFICIENT_SETTLED_CASH"),
                         "first_buy_on_original_recovery_state":rows[first_buy]["day"] if first_buy is not None else None,
                         "first_buy_lag_sessions":first_buy-i if first_buy is not None else None,
                         "five_day_return_delta_vs_no_g":
                         rows[stop]["nav"]/rows[i-1]["nav"]-base[stop]["nav"]/base[i-1]["nav"]})
    return receipts


def run(data):
    sessions,panel,path,bank,old,old_g=data
    index={day:i for i,day in enumerate(sessions)}
    neutral=dict.fromkeys(path,(ONE,False))
    quarters=quarter_inputs(sessions,{})
    ledgers,metrics,results={}, {}, {}
    for bps in (0,10,25):
        for arm in ARMS:
            long_only=arm in ("QQQ","SPY")
            chip=arm in ("C0","C1")
            active=arm in ("A1","C1")
            base={"QQQ":D(".70"),"SOXX":D(".30")} if chip else target_weights("QQQ","A",ONE)
            def allocate(target,cap):
                if chip:
                    qqq=target["QQQ"]*cap
                    return {"QQQ":qqq,"SOXX":cap-qqq}
                return target_weights("QQQ","C" if active else "A",cap)
            case=replay(sessions,panel,quarters,{},path if active else neutral,arm,bps,False,
                        execution=BrokerExecution(sessions,bank,"B_PHASE"),
                        weight_builder=None if long_only else lambda *_:base,
                        cap_allocator=None if long_only else allocate)
            if arm in ("A0","C0","QQQ","SPY"):
                old_arm={"A0":"A","C0":"C"}.get(arm,arm)
                archived=old[f"{bps}/{old_arm}"]
            elif arm=="A1":
                archived=old_g[f"QQQ/{bps}/C"]
            else:
                archived=None
            if archived is not None and plain(case)!=archived:
                raise ValueError(f"Full archived ledger parity failed for {bps}/{arm}")
            ledgers[f"{bps}/{arm}"]=case

        get=lambda arm:ledgers[f"{bps}/{arm}"]
        for arm in ARMS:
            case=get(arm)
            own_control=get("C0" if arm in ("C0","C1") else "A0")
            stats=summary(case,get("SPY")["daily"],own_control["daily"],panel,index)
            daily=case["daily"]
            stats.update(longest_underwater=longest_underwater(daily),
                         max_direct_stock_weight=ZERO,
                         largest_single_etf_weight=max(row["largest_direct"] for row in daily),
                         average_soxx_exposure=sum(row["positions"].get("SOXX",0)*panel["SOXX"][index[row["day"]]].close/
                                                   row["nav"] for row in daily)/len(daily),
                         settlement_lag_fill_counts=settlement_audit(case,sessions,index))
            metrics[f"{bps}/{arm}"]=stats
        a,c=(pair_log_parts(get(f"{name}1"),get(f"{name}0"),panel,index) for name in ("A","C"))
        nav={arm:get(arm)["daily"][-1]["nav"] for arm in ARMS}
        interaction=terminal_interaction(nav)
        if abs(interaction-(c["log_delta"]-a["log_delta"]))>D("1e-22"):
            raise ValueError("2x2 interaction does not reconcile")
        ad,cd=(get(k)["daily"] for k in ("A1","C1"))
        if [(r["day"],r["cap"],r["unknown"]) for r in ad]!=[(r["day"],r["cap"],r["unknown"]) for r in cd]:
            raise ValueError("Same G cap path required")
        gaps=[abs(x["exposure"]-y["exposure"]) for x,y in zip(ad,cd,strict=True)]
        coordinates={k:(metrics[f"{bps}/{k}"]["full"]["cagr"],metrics[f"{bps}/{k}"]["full"]["mdd"]) for k in ARMS}
        frontier=[k for k,(ret,risk) in coordinates.items()
                  if not any(r>=ret and d>=risk and (r>ret or d>risk) for r,d in coordinates.values())]
        results[str(bps)]={"g_effect_on_a":a,"g_effect_on_c":c,"interaction_log":interaction,
                           "interaction_log_components":{k:c["full"][k]-a["full"][k] for k in PARTS},
                           "equity_exposure_gap_mean_absolute":sum(gaps)/len(gaps),
                           "equity_exposure_gap_maximum":max(gaps),
                           "equity_exposure_gap_over_1pp_sessions":sum(g>D(".01") for g in gaps),
                           "frontier":frontier,
                           "recovery_receipts":{k:restore_receipts(get(k),get(k[0]+"0"),path) for k in ("A1","C1")}}
    first=index[next(iter(path))]
    rets={s:[float(b.close/a.close-ONE) for a,b in zip(panel[s][first-1:],panel[s][first:])]
          for s in ("QQQ","XLK","SOXX")}
    metrics_out={"study_sessions":len(path),"holdout":"2026_SEALED","accounts":metrics,"paired":results,
                 "parity":"A0/C0 from quality batch and A1 from original G equal proportion, QQQ/SPY references at all 3 cost settings",
                 "common_drawdowns":common_drawdowns({**ledgers,"10/A":ledgers["10/A0"]},ARMS),
                 "soxx_daily_correlation":{"QQQ":correlation(rets["SOXX"],rets["QQQ"]),
                                           "XLK":correlation(rets["SOXX"],rets["XLK"])}}
    return metrics_out,ledgers


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight",action="store_true")
    mode.add_argument("--output",type=Path)
    args=parser.parse_args()
    data,receipt=preflight()
    if args.preflight:
        print(encode(receipt).decode(),end="")
        return
    saved=json.loads((RESULT/"SOURCES.json").read_bytes())
    if plain(receipt)!=saved["preflight"]:
        raise ValueError("Research inputs differ from pre-outcomes receipt")
    output=args.output.resolve()
    if output==WORK.resolve() or not output.is_relative_to(WORK.resolve()):
        parser.error("Output must be under this task's ignored local directory")
    metrics,ledgers=run(data)
    output.mkdir(parents=True,exist_ok=True)
    ledger=output/"LEDGERS.json"
    ledger.write_bytes(encode(ledgers))
    metrics["local_ledger_sha256"]=digest(ledger)
    (output/"METRICS.json").write_bytes(encode(metrics))
    print(f"3 new C1 accounts plus 15 matched controls x {metrics['study_sessions']} sessions")


if __name__=="__main__":
    main()
