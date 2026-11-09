"""Audit fixed 004 frontiers without restarting any rolling-window account."""
import argparse
from datetime import date
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import median

from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT, build_panel, load_prices
from tools.replay_fubon_buying_power import BrokerExecution, plain
from tools.replay_g_etf_priority import prepare, settlement_audit, target_weights, verified_json
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, quarter_inputs, replay
from tools.replay_gim_timing import ARCHIVE
from tools.replay_i_policy_overlap import longest_underwater
from tools.replay_quality_chip_budget import common_drawdowns
from tools.replay_soxx_g_interaction import RESULT as C2_RESULT, WORK as C2_WORK
from tools.replay_v3_batch import encode, summary

TASK = "us-c3-frontier-rolling-cost-source-materiality-20261109"
RESULT = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
ARMS = ("A0", "A1", "C0", "QQQ")
ETFS = ("SOXX","QQQ","XLK","XLI","XLU")
HORIZONS = (252,504,756)
BASE = "25c_10s"
PRESSURE = "50c_10s"


def window_metrics(navs, dates, start, horizon):
    """Use the existing prior-close anchor, then exactly horizon daily returns."""
    end=start+horizon
    peak=trough=deep_peak=start
    mdd=ZERO
    recovered=start
    for i in range(start+1,end+1):
        if navs[i]>navs[peak]:
            peak=i
        loss=navs[i]/navs[peak]-ONE
        if loss<mdd:
            mdd,deep_peak,trough,recovered=loss,peak,i,None
        elif recovered is None and navs[i]>=navs[deep_peak]:
            recovered=i
    factor=navs[end]/navs[start]
    return {"first_session":dates[start+1],"prior_close":dates[start],"last_session":dates[end],
            "start_nav":navs[start],"end_nav":navs[end],"return":factor-ONE,
            "annualized":factor**(D(252)/horizon)-ONE,"mdd":mdd,
            "peak":dates[deep_peak],"trough":dates[trough],
            "recovery":dates[recovered] if recovered is not None else None,
            "recovery_sessions":recovered-deep_peak if recovered is not None else None}


def rolling(cases):
    all_windows,diagnostics={},{}
    dates=[None]+[row["day"] for row in cases[ARMS[0]]["daily"]]
    series={}
    for arm,case in cases.items():
        if [row["day"] for row in case["daily"]]!=dates[1:]:
            raise ValueError("Unequal rolling account calendar")
        series[arm]=[CAPITAL]+[row["nav"] for row in case["daily"]]
    for horizon in HORIZONS:
        n=len(dates)-horizon
        windows={arm:[window_metrics(navs,dates,start,horizon) for start in range(n)]
                 for arm,navs in series.items()}
        all_windows[str(horizon)]=windows
        stats={}
        for arm,rows in windows.items():
            recovered=[row["recovery_sessions"] for row in rows if row["recovery_sessions"] is not None]
            stats[arm]={"negative_fraction":D(sum(r["return"]<ZERO for r in rows))/n,
                        "median_annualized":median(r["annualized"] for r in rows),
                        "worst_return_window":min(rows,key=lambda r:r["return"]),
                        "deepest_mdd_window":min(rows,key=lambda r:r["mdd"]),
                        "median_mdd":median(r["mdd"] for r in rows),
                        "unrecovered_windows":n-len(recovered),
                        "median_recovered_sessions":median(recovered) if recovered else None,
                        "maximum_recovered_sessions":max(recovered,default=None)}
        for left,right in combinations(ARMS,2):
            pairs=list(zip(windows[left],windows[right],strict=True))
            deltas=[((ONE+a["return"])/(ONE+b["return"])).ln() for a,b in pairs]
            left_wins=sum(d>ZERO for d in deltas)
            right_wins=sum(d<ZERO for d in deltas)
            worst=min(range(n),key=lambda i:deltas[i])
            stats[f"{left}_vs_{right}"]={
                "left_win_fraction":D(left_wins)/n,"right_win_fraction":D(right_wins)/n,
                "ties":n-left_wins-right_wins,
                "left_shallower_mdd_fraction":D(sum(a["mdd"]>b["mdd"] for a,b in pairs))/n,
                "right_shallower_mdd_fraction":D(sum(b["mdd"]>a["mdd"] for a,b in pairs))/n,
                "median_log_growth_difference":median(deltas),
                "worst_log_growth_difference":deltas[worst],
                "median_delta_usd_per_100k_normalized":median((a["return"]-b["return"])*CAPITAL for a,b in pairs),
                "worst_relative_window":{left:pairs[worst][0],right:pairs[worst][1]}}
        diagnostics[str(horizon)]={"window_count":n,"statistics":stats}
    return diagnostics,all_windows


def nav_error_for_mdd_tie(mdd_left,mdd_right):
    return abs(mdd_left-mdd_right)/(2+mdd_left+mdd_right)


def annual_mean_weights(case,panel,index,assets,year):
    rows=[row for row in case["daily"] if row["day"].year==year]
    return {s:sum(row["positions"].get(s,0)*panel[s][index[row["day"]]].close/row["nav"]
                  for row in rows)/len(rows) for s in assets}


def materiality(cases,metrics,panel,index,setting=BASE):
    """Fixed-holdings diagnostics, no substituted cash flows or new execution."""
    baseline={arm:metrics[f"{setting}/{arm}"] for arm in ARMS}
    nav={arm:D(row["final_nav"]) for arm,row in baseline.items()}
    log_gap=(nav["C0"]/nav["QQQ"]).ln()
    sensitivity={}
    for first,last in ((2017,2020),(2021,2025)):
        exposure={}
        for arm in ("C0","QQQ"):
            year_weights=[annual_mean_weights(cases[arm],panel,index,("SOXX","QQQ"),y)
                          for y in range(first,last+1)]
            exposure[arm]={s:sum(r[s] for r in year_weights) for s in ("SOXX","QQQ")}
        soxx=log_gap/exposure["C0"]["SOXX"]
        qqq=log_gap/(exposure["QQQ"]["QQQ"]-exposure["C0"]["QQQ"])
        sensitivity[f"{first}_{last}"]={
            "exposure_years":exposure,"constant_soxx_log_error_per_year_to_erase":-soxx,
            "constant_qqq_log_error_per_year_to_erase":qqq,
            "equivalent_soxx_price_return_haircut_per_year":ONE-(-soxx).exp(),
            "equivalent_qqq_price_return_lift_per_year":qqq.exp()-ONE}
    thresholds={}
    for lower,higher in zip(("A1","A0","QQQ"),("A0","QQQ","C0"),strict=True):
        shallow,deep=(D(baseline[k]["full"]["mdd"]) for k in (lower,higher))
        stats=baseline[lower]["full"]
        by_date={r["day"]:r for r in cases[lower]["daily"]}
        end=by_date[date.fromisoformat(str(stats["trough"]))]
        start=by_date[date.fromisoformat(str(stats["peak_day"]))]
        asset_threshold={}
        for asset in ETFS:
            w0=start["positions"].get(asset,0)*panel[asset][index[start["day"]]].close/start["nav"]
            w1=end["positions"].get(asset,0)*panel[asset][index[end["day"]]].close/end["nav"]
            denom=(ONE+shallow)*w1+(ONE+deep)*w0
            if denom>ZERO:
                asset_threshold[asset]=(shallow-deep)/denom
        thresholds[f"{lower}_to_{higher}"]={
            "mdd_margin":shallow-deep,"lower_return_arm_peak":stats["peak_day"],
            "lower_return_arm_trough":stats["trough"],"minimum_symmetric_nav_error_one_arm":
            nav_error_for_mdd_tie(shallow,deep),
            "trough_only_nav_haircut_one_arm":ONE-(ONE+deep)/(ONE+shallow),
            "symmetric_asset_mark_error_one_arm_fixed_holdings":asset_threshold,
            "note":"Higher-return arm held fixed; the lower-return arm's original peak and trough are perturbed. Shared data errors may affect both."}
    return {"c0_minus_qqq_terminal_usd":nav["C0"]-nav["QQQ"],"c0_minus_qqq_terminal_log":log_gap,
            "c0_terminal_haircut_to_tie":ONE-nav["QQQ"]/nav["C0"],
            "qqq_terminal_lift_to_tie":nav["C0"]/nav["QQQ"]-ONE,
            "fixed_exposure_source_sensitivity":sensitivity,"mdd_frontier_thresholds":thresholds}


def annual_sources(panel,sessions,issuer):
    rows={}
    for asset in ETFS:
        closes={day.year:bar.close for day,bar in zip(sessions,panel[asset],strict=True)}
        rows[asset]={}
        for y in range(2017,2026):
            proxy=closes[y]/closes[y-1]-ONE
            source=issuer[asset]["calendar_returns"].get(str(y))
            rows[asset][str(y)]={"archive_close_return":proxy,
                "issuer_return":D(source["value_pct"])/100 if source else None,
                "basis":source["basis"] if source else "UNKNOWN",
                "url":source.get("url",issuer[asset].get("url")) if source else None,
                "archive_minus_issuer":proxy-D(source["value_pct"])/100 if source else None}
    return rows


def issuer_basis_diagnostic(cases,panel,index,annual):
    result={}
    for arm,case in cases.items():
        by_year={}
        for y in range(2017,2026):
            weights=annual_mean_weights(case,panel,index,ETFS,y)
            records=[annual[s][str(y)] for s in ETFS if weights[s]]
            if any(row["issuer_return"] is None for row in records):
                by_year[str(y)]=None
                continue
            by_year[str(y)]=sum(weights[s]*((ONE+annual[s][str(y)]["issuer_return"])/
                                          (ONE+annual[s][str(y)]["archive_close_return"])).ln()
                                for s in ETFS if weights[s])
        result[arm]={"by_year":by_year,"total_log_wealth_sensitivity":
                     sum(by_year.values()) if all(x is not None for x in by_year.values()) else None}
    return result


def leave_one_year_out(metrics):
    annual={k:{int(y):(ONE+a["return"]).ln() for y,a in metrics[f"{BASE}/{k}"]["annual"].items()} for k in ARMS}
    return {str(y):{"annual_contribution_log_c0_minus_qqq":annual["C0"][y]-annual["QQQ"][y],
                    "retained_log_c0_minus_qqq":sum(annual["C0"][v]-annual["QQQ"][v] for v in annual["C0"] if v!=y),
                    "remaining_annualized_diagnostic":{arm:(sum(v for k,v in values.items() if k!=y)/8).exp()-ONE
                                                        for arm,values in annual.items()}}
            for y in annual["C0"]}


def prepare_inputs():
    sources=json.loads((C2_RESULT/"SOURCES.json").read_bytes())
    sessions,panel,path,bank,frozen,_,_=prepare()
    if (frozen["path_sha256"]!=sources["preflight"]["cap_path_sha256"]
            or frozen["archive_sha256"]!=sources["preflight"]["archive_sha256"]):
        raise ValueError("C2 G path or historical archive changed")
    start={"SPY":"20160104","SOXX":"20160104"}
    prices=load_prices(ARCHIVE,start)
    soxx_hash=sha256(encode({day:vars(bar) for day,bar in prices["SOXX"].items()})).hexdigest()
    if soxx_hash!=sources["preflight"]["soxx_series_sha256"]:
        raise ValueError("C2 SOXX data changed")
    _,added=build_panel(prices,start)
    panel["SOXX"]=added["SOXX"]
    old=verified_json(C2_WORK/"seed17/LEDGERS.json",sources["local_ledgers_sha256"])
    metrics=verified_json(C2_RESULT/"METRICS.json",sources["metrics_sha256"])
    audit=sources["preflight"]["qual_materiality"]
    if audit["decision"]!="NON_MATERIAL_NO_REPAIR":
        raise ValueError("Unexpected QUAL audit state")
    idx={d:i for i,d in enumerate(sessions)}
    base={k:old[f"10/{k}"] for k in ARMS}
    # Read sealed fields into Decimal/date for analytical use only.
    for k,case in base.items():
        base[k]={**case,"daily":[{**row,"day":date.fromisoformat(row["day"]),
                                "nav":D(row["nav"])} for row in case["daily"]]}
    main_metrics={f"{BASE}/{k}":metrics["accounts"][f"10/{k}"] for k in ARMS}
    thresholds=materiality(base,main_metrics,panel,idx)
    receipt={"archive_sha256":frozen["archive_sha256"],"g_cap_path_sha256":frozen["path_sha256"],
             "soxx_series_sha256":soxx_hash,"c2_ledger_sha256":sources["local_ledgers_sha256"],
             "c2_metrics_sha256":sources["metrics_sha256"],"bank_calendar_sha256":frozen["bank_calendar_sha256"],
             "qual_decision":audit["decision"],"materiality":thresholds}
    return (sessions,panel,path,bank,old,metrics),receipt


def run(data,issuer,thresholds):
    sessions,panel,path,bank,old,prior=data
    index={day:i for i,day in enumerate(sessions)}
    quarters=quarter_inputs(sessions,{})
    neutral=dict.fromkeys(path,(ONE,False))
    wallets={}
    # Only the four preregistered high-fee accounts are new research outcomes.
    for commission,setting in ((25,BASE),(50,PRESSURE)):
        for arm in ARMS:
            active=arm=="A1"
            base={"QQQ":D(".70"),"SOXX":D(".30")} if arm=="C0" else target_weights("QQQ","A",ONE)
            case=replay(sessions,panel,quarters,{},path if active else neutral,arm,10,False,
                        execution=BrokerExecution(sessions,bank,"B_PHASE",commission_bps=commission),
                        weight_builder=None if arm=="QQQ" else lambda *_:base,
                        cap_allocator=(lambda _,cap:target_weights("QQQ","C",cap)) if active else None)
            if setting==BASE:
                if plain(case)!=old[f"10/{arm}"]:
                    raise ValueError(f"Commission integration broke archived parity: {arm}")
            wallets[f"{setting}/{arm}"]=case
    metrics,roll,detail,front,crisis={},{},{},{},{}
    # Preserve the locked SPY return stream as the descriptive beta reference.
    spy=[{"day":date.fromisoformat(row["day"]),"nav":D(row["nav"])} for row in old["10/SPY"]["daily"]]
    for setting in (BASE,PRESSURE):
        cases={arm:wallets[f"{setting}/{arm}"] for arm in ARMS}
        roll[setting],detail[setting]=rolling(cases)
        crisis[setting]=common_drawdowns({"10/A":cases["A0"],**{f"10/{k}":v for k,v in cases.items()}},ARMS)
        for arm,case in cases.items():
            stats=summary(case,spy,cases["A0"]["daily"],panel,index)
            stats["longest_underwater"]=longest_underwater(case["daily"])
            stats["settlement_lag_fill_counts"]=settlement_audit(case,sessions,index)
            stats["gross_filled_notional_usd"]=sum(abs(f["units"])*f["price"]
                                                   for row in case["orders"] for f in row["fills"])
            metrics[f"{setting}/{arm}"]=stats
    for bps in (0,25):
        for arm in ARMS:
            metrics[f"25c_{bps}s/{arm}"]=prior["accounts"][f"{bps}/{arm}"]
    for setting in ("25c_0s",BASE,"25c_25s",PRESSURE):
        pts={arm:(D(metrics[f"{setting}/{arm}"]["full"]["cagr"]),D(metrics[f"{setting}/{arm}"]["full"]["mdd"]))
             for arm in ARMS}
        front[setting]={arm:[other for other,(ret,risk) in pts.items() if ret>=cagr and risk>=mdd and
                             (ret>cagr or risk>mdd)] for arm,(cagr,mdd) in pts.items()}
    # Report fee sensitivity on actual gross traded amount, without a further fee sweep.
    costs={arm:{"extra_commission_usd":metrics[f"{PRESSURE}/{arm}"]["modeled_cost"]["commission"]-
                                       metrics[f"{BASE}/{arm}"]["modeled_cost"]["commission"],
                "terminal_nav_delta":metrics[f"{PRESSURE}/{arm}"]["final_nav"]-metrics[f"{BASE}/{arm}"]["final_nav"],
                "fixed_base_fill_25bps_extra_commission_usd":D(".0025")*
                    metrics[f"{BASE}/{arm}"]["gross_filled_notional_usd"]} for arm in ARMS}
    annual=annual_sources(panel,sessions,issuer)
    base_cases={arm:wallets[f"{BASE}/{arm}"] for arm in ARMS}
    stress_cases={arm:wallets[f"{PRESSURE}/{arm}"] for arm in ARMS}
    return {"study_sessions":len(path),"accounts":metrics,"rolling":roll,"dominators":front,
            "issuer_annual_checks":annual,"cost_sensitivity":costs,
            "issuer_annual_basis_sensitivity_fixed_exposure":issuer_basis_diagnostic(base_cases,panel,index,annual),
            "fee_stress_materiality":materiality(stress_cases,metrics,panel,index,PRESSURE),
            "crisis":crisis,"spy_archived_background":prior["accounts"]["10/SPY"],"leave_one_calendar_year_out":leave_one_year_out(metrics),
            "materiality":thresholds,"holdout":"2026_SEALED"},detail,wallets


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    action=parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--preflight",action="store_true")
    action.add_argument("--output",type=Path)
    args=parser.parse_args()
    data,receipt=prepare_inputs()
    if args.preflight:
        print(encode(receipt).decode(),end="")
        return
    source=json.loads((RESULT/"SOURCES.json").read_bytes())
    if plain(receipt)!=source["preflight"]:
        raise ValueError("Inputs differ from the pre-outcomes receipt")
    output=args.output.resolve()
    if output==WORK.resolve() or not output.is_relative_to(WORK.resolve()):
        parser.error("Output must be under this task's ignored local directory")
    metrics,windows,wallets=run(data,source["issuer_returns"],receipt["materiality"])
    output.mkdir(parents=True,exist_ok=True)
    for name,values in (("ROLLING",windows),("LEDGERS",wallets)):
        path=output/f"{name}.json"
        path.write_bytes(encode(values))
        metrics[f"local_{name.lower()}_sha256"]=digest(path)
    (output/"METRICS.json").write_bytes(encode(metrics))
    print("4 new fee-stress accounts, 4 exact ledger controls, 8 locked slippage references")


if __name__=="__main__":
    main()
