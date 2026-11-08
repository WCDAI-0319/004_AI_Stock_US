"""Replay the registered QUAL, SOXX and fixed 2016 risk budget hypotheses."""
import argparse
from collections import defaultdict
import csv
from datetime import date, datetime
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
from statistics import correlation, covariance, fmean, median, stdev, variance

from tools.evaluate_watchlist_timing import Bar, CAPITAL, LOCAL, ROOT, build_panel, load_prices
from tools.replay_fubon_buying_power import BrokerExecution, bank_calendar, plain
from tools.replay_g_etf_priority import (
    RESULT as PRIOR_RESULT, WORK as PRIOR_WORK, log_components, settlement_audit, target_weights, verified_json,
)
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, quarter_inputs, replay
from tools.replay_gim_timing import ARCHIVE, BROKER
from tools.replay_i_policy_overlap import longest_underwater
from tools.replay_v3_batch import encode, summary, validate_sessions

TASK = "us-c1-quality-semiconductor-riskbudget-batch-20261109"
RESULT = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
CLOSE_RECEIPT = WORK / "QUAL-visible-closes.csv"
EQUITY = ("QQQ", "SPY", "XLK", "XLI", "XLU")
PRIMARY = ("QUAL", "SOXX")
PAIRS = (("B", "A2"), ("C", "A"), ("C", "A2"), ("D", "A"), ("E", "B"),
         ("E", "C"), ("F", "C"), ("F", "D"), ("C", "QQQ"), ("F", "QQQ"))


def inverse_budget(sessions, panel, tickers):
    indices = [i for i, day in enumerate(sessions) if day.year == 2016]
    sigmas = {}
    for ticker in tickers:
        closes = [panel[ticker][i].close for i in indices]
        sigmas[ticker] = stdev([b/a-ONE for a, b in zip(closes, closes[1:])])
    if min(sigmas.values()) <= ZERO:
        raise ValueError("Fixed risk budget requires positive 2016 volatility")
    inv = {ticker: ONE/vol for ticker, vol in sigmas.items()}
    weights = {ticker: D(".30")*inv[ticker]/sum(inv.values()) for ticker in tickers[:-1]}
    weights[tickers[-1]] = D(".30")-sum(weights.values())
    return sigmas, weights


def reconcile_close_marks(archive, verified, gaps):
    anchors = sorted(archive.keys() & verified.keys())
    ratios = [archive[day].close/verified[day] for day in anchors]
    if len(ratios) < 3:
        raise ValueError("Insufficient anchors for close basis")
    basis = median(ratios)
    error = max(abs(r/basis-ONE) for r in ratios)
    if error > D(".00005") or not set(gaps) <= verified.keys():
        raise ValueError("No consistent close basis or missing reviewed mark")
    # Secondary source never supplies an opening or an executable price.
    patch = {day: Bar(None, verified[day]*basis, None) for day in gaps}
    return patch, {"basis":basis,"anchors":anchors,"maximum_relative_basis_error":error,"mark_only_days":list(gaps)}


def read_close_receipt(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return {row["date"]: D(row["close"]) for row in csv.DictReader(stream)}


def preflight():
    prior = json.loads((PRIOR_RESULT/"SOURCES.json").read_bytes())
    frozen = prior["signal"]
    if digest(ARCHIVE) != frozen["archive_sha256"]:
        raise ValueError("Frozen research archive changed")
    for name, expected in frozen["bank_calendar_sha256"].items():
        if digest(BROKER/name) != expected:
            raise ValueError(f"Bank calendar changed: {name}")
    starts = dict.fromkeys(EQUITY, "20160104")
    prices = load_prices(ARCHIVE, starts)
    marks = {}
    coverage = {}
    for ticker in PRIMARY:
        try:
            series = load_prices(ARCHIVE, {ticker:"20160104"})[ticker]
        except ValueError as exc:
            coverage[ticker] = {"status":"SOURCE_LIMITED","reason":str(exc)}
            continue
        gaps = sorted(set(prices["SPY"])-set(series))
        record = {"archive_sessions":len(series),"missing_archive_dates":gaps,
                  "archive_series_sha256":hashlib.sha256(encode({d:vars(b) for d,b in series.items()})).hexdigest()}
        if gaps:
            if ticker != "QUAL" or not CLOSE_RECEIPT.exists():
                coverage[ticker] = {**record,"status":"SOURCE_LIMITED"}
                continue
            try:
                patch, marks = reconcile_close_marks(series, read_close_receipt(CLOSE_RECEIPT), gaps)
            except ValueError as exc:
                coverage[ticker] = {**record, "status": "SOURCE_LIMITED", "reason": str(exc)}
                continue
            marks["receipt_sha256"] = digest(CLOSE_RECEIPT)
            series.update(patch)
        prices[ticker] = series
        starts[ticker] = "20160104"
        coverage[ticker] = {**record,"status":"EXPLORATORY_PROXY","admitted_sessions":len(series)}
    days,panel = build_panel(prices,starts)
    sessions = tuple(datetime.strptime(day,"%Y%m%d").date() for day in days)
    validate_sessions(sessions)
    d_vol,d_weights = inverse_budget(sessions,panel,("XLK","XLI","XLU"))
    allocations = {
        "A":target_weights("QQQ","A",ONE),
        "A2":{"QQQ":D(".70"),"SPY":D(".30")},
        "B":{"QQQ":D(".70"),"QUAL":D(".30")},
        "C":{"QQQ":D(".70"),"SOXX":D(".30")},
        "D":{"QQQ":D(".70"),**d_weights},
        "E":{"QQQ":D(".70"),"QUAL":D(".15"),"SOXX":D(".15")},
        "QQQ":{"QQQ":ONE},
        "SPY":{"SPY":ONE},
    }
    risk = {"D":{"daily_return_sample_stddev":d_vol,"weights":d_weights}}
    if "SOXX" in panel:
        f_vol,f_weights = inverse_budget(sessions,panel,("SOXX","XLI","XLU"))
        allocations["F"] = {"QQQ":D(".70"),**f_weights}
        risk["F"] = {"daily_return_sample_stddev":f_vol,"weights":f_weights}
    deferred = [arm for arm, weights in allocations.items() if not weights.keys() <= panel.keys()]
    if "F" not in allocations:
        deferred.append("F")
    allocations = {arm:w for arm,w in allocations.items() if arm not in deferred}
    mark_dates = {date.fromisoformat(f"{d[:4]}-{d[4:6]}-{d[6:]}") for d in marks.get("mark_only_days",[])}
    if mark_dates & quarter_inputs(sessions,{}).keys():
        raise ValueError("Close-only observation falls on a scheduled trading date")
    out = {"coverage":coverage,"close_mark_basis":marks,"risk_budget_2016":risk,
           "warmup_sessions":sum(day.year == 2016 for day in sessions),"study_sessions":2262,
           "targets":allocations,"source_limited_arms":deferred,
           "archive_sha256":frozen["archive_sha256"],"prior_ledger_sha256":prior["local_ledger_sha256"],
           "prior_metrics_sha256":prior["metrics_sha256"],"bank_calendar_sha256":frozen["bank_calendar_sha256"]}
    old = verified_json(PRIOR_WORK/"seed17/LEDGERS.json", prior["local_ledger_sha256"])
    verified_json(PRIOR_RESULT/"METRICS.json", prior["metrics_sha256"])
    return (sessions,panel,bank_calendar(BROKER),allocations,old,mark_dates),out


def pnl_attribution(left, right, panel, index):
    """Exact paired log contribution, using quotes only where a fill occurred."""
    totals = defaultdict(lambda: ZERO)
    empty = {"nav":CAPITAL,"positions":{}}
    previous = [empty,empty]
    orders = [{r["day"]:r["fills"] for r in account["orders"]} for account in (left,right)]
    for rows in zip(left["daily"],right["daily"],strict=True):
        day = rows[0]["day"]
        if day != rows[1]["day"]:
            raise ValueError("Comparison calendar differs")
        i = index[day]
        contributions = defaultdict(lambda: ZERO)
        returns = []
        for sign,row,prev,book in zip((ONE,-ONE),rows,previous,orders,strict=True):
            returns.append(row["nav"]/prev["nav"]-ONE)
            for ticker,units in prev["positions"].items():
                move = panel[ticker][i].close-panel[ticker][i-1].close
                contributions[ticker] += sign*units*move/prev["nav"]
            for fill in book.get(day,[]):
                ticker,units = fill["ticker"],fill["units"]
                mark = panel[ticker][i]
                contributions[ticker] += sign*units*(mark.close-mark.opening)/prev["nav"]
                modeled_cost = fill["fee"] + abs(units)*abs(fill["price"]-mark.opening)
                contributions["fees_and_slippage"] -= sign*modeled_cost/prev["nav"]
        residual = returns[0]-returns[1]-sum(contributions.values())
        if abs(residual) > D("1e-22"):
            raise ValueError("Paired contributions do not reconcile")
        contributions["rounding_residual"] = residual
        for ticker,value in zip(contributions,log_components(*returns,contributions.values()),strict=True):
            totals[ticker] += value
        previous = rows
    actual = (previous[0]["nav"]/previous[1]["nav"]).ln()
    if abs(actual-sum(totals.values())) > D("1e-22"):
        raise ValueError("Cumulative attribution does not close")
    return {"log_wealth_delta":actual,"log_contribution_by_leg":dict(totals),
            "terminal_nav_delta_usd":previous[0]["nav"]-previous[1]["nav"]}


def daily_returns(account):
    values = [CAPITAL]+[row["nav"] for row in account["daily"]]
    return [float(b/a-ONE) for a,b in zip(values,values[1:])]


def factor_fit(returns, factors):
    """Descriptive OLS with centered Gram-Schmidt and original factor units."""
    basis, expansions = [], []
    for values in factors.values():
        mean = fmean(values)
        centered = [v-mean for v in values]
        projection = [covariance(centered,q)/variance(q) for q in basis]
        basis.append([v-sum(c*q[i] for c,q in zip(projection,basis)) for i,v in enumerate(centered)])
        expansions.append(projection)
    beta = [covariance(returns,q)/variance(q) for q in basis]
    for i in range(len(beta)-1,-1,-1):
        for j,coefficient in enumerate(expansions[i]):
            beta[j] -= beta[i]*coefficient
    residual = [y-sum(b*x for b,x in zip(beta,row,strict=True))
                for y,row in zip(returns,zip(*factors.values(),strict=True),strict=True)]
    return {"coefficients":dict(zip(factors,beta)),
            "annualized_intercept":252*fmean(residual),
            "r_squared":1-variance(residual)/variance(returns)}


def common_drawdowns(wallets, names):
    ref = wallets["10/A"]["daily"]
    result = {}
    for year in (2018,2020,2022,2023,2025):
        ix = [i for i,r in enumerate(ref) if r["day"].year==year]
        peak, trough, max_loss = ix[0]-1, ix[0], ZERO
        max_peak = peak
        for i in ix:
            if ref[i]["nav"]>ref[peak]["nav"]:
                peak = i
            loss = ONE-ref[i]["nav"]/ref[peak]["nav"]
            if loss>max_loss:
                max_loss,max_peak,trough = loss,peak,i
        out = {}
        for name in names:
            rows = wallets[f"10/{name}"]["daily"]
            out[name] = {"peak_to_trough":rows[trough]["nav"]/rows[max_peak]["nav"]-ONE,
                         "trough_to_year_end":rows[ix[-1]]["nav"]/rows[trough]["nav"]-ONE}
        result[str(year)] = {"a_peak":ref[max_peak]["day"],"a_trough":ref[trough]["day"],
                        "year_end":ref[ix[-1]]["day"],"cases":out}
    result["2022_trough_to_2023_end"] = {
        name:next(r["nav"] for r in reversed(wallets[f"10/{name}"]["daily"]) if r["day"].year==2023)/
             next(r["nav"] for r in wallets[f"10/{name}"]["daily"] if r["day"]==result["2022"]["a_trough"])-ONE
        for name in names}
    return result


def run(data):
    sessions,panel,bank,allocations,old,mark_dates = data
    index = {day:i for i,day in enumerate(sessions)}
    path = {day:(ONE,False) for day in sessions if day.year>=2017}
    quarters = quarter_inputs(sessions,{})
    wallets = {}
    for bps in (0,10,25):
        for arm,weights in allocations.items():
            case = replay(sessions,panel,quarters,{},path,arm,bps,False,
                          execution=BrokerExecution(sessions,bank,"B_PHASE"),
                          weight_builder=lambda *_: weights)
            if any(r["day"] in mark_dates for r in case["orders"]):
                raise ValueError("Order attempted on a mark-only date")
            key = f"{bps}/{arm}"
            wallets[key] = case
            if arm == "A" and plain(case)!=old[f"QQQ/{bps}/A"]:
                raise ValueError("Archived A ledger did not reproduce")
            if arm in {"QQQ","SPY"} and bps==10 and plain(case)!=old[f"{arm}/10/benchmark"]:
                raise ValueError("Archived standalone benchmark ledger did not reproduce")
    first = index[next(iter(path))]
    asset_returns = {ticker:[float(b.close/a.close-ONE) for a,b in zip(bars[first-1:],bars[first:])]
                     for ticker,bars in panel.items()}
    spy,tech = (asset_returns[s] for s in ("SPY","XLK"))
    factors = {"SPY":spy,"XLK_minus_SPY":[x-y for x,y in zip(tech,spy,strict=True)]}
    if "SOXX" in asset_returns:
        factors["SOXX_minus_XLK"] = [x-y for x,y in zip(asset_returns["SOXX"],tech,strict=True)]
    accounts,pairs,returns = {},{},{}
    for key,case in wallets.items():
        bps,arm = key.split("/")
        stats = summary(case,wallets[f"{bps}/SPY"]["daily"],wallets[f"{bps}/A"]["daily"],panel,index)
        daily = case["daily"]
        returns[key] = daily_returns(case)
        weights = [{s:row["positions"].get(s,0)*panel[s][index[row["day"]]].close/row["nav"]
                    for s in allocations[arm]} for row in daily]
        ann_vol = stdev(returns[key])*252**0.5
        stats.update(factor_fit=factor_fit(returns[key],factors),
                     annualized_realized_volatility=ann_vol,
                     annualized_mean_return_to_volatility_at_zero_rate=252*fmean(returns[key])/ann_vol,
                     longest_underwater=longest_underwater(daily),
                     max_direct_stock_weight=ZERO,
                     largest_single_etf_weight=max(row["largest_direct"] for row in daily),
                     mean_etf_weight={s:sum(row[s] for row in weights)/len(weights) for s in allocations[arm]},
                     mean_qqq_xlk_soxx_weight=sum(sum(row.get(s,ZERO) for s in ("QQQ","XLK","SOXX"))
                                                   for row in weights)/len(weights),
                     settlement_lag_fill_counts=settlement_audit(case,sessions,index))
        accounts[key] = stats
    for bps in (0,10,25):
        for left,right in PAIRS:
            if left not in allocations or right not in allocations:
                continue
            l,r = f"{bps}/{left}",f"{bps}/{right}"
            diff = [x-y for x,y in zip(returns[l],returns[r],strict=True)]
            x = pnl_attribution(wallets[l],wallets[r],panel,index)
            x.update(factor_fit=factor_fit(diff,factors),
                     cagr_difference={period:accounts[l][period]["cagr"]-accounts[r][period]["cagr"]
                                      for period in ("full","2017_2021","2022_2025")},
                     mdd_difference=accounts[l]["full"]["mdd"]-accounts[r]["full"]["mdd"])
            pairs[f"{bps}/{left}_vs_{right}"] = x
    front = {}
    for bps in (0,10,25):
        pts = {name:(accounts[f"{bps}/{name}"]["full"]["cagr"],accounts[f"{bps}/{name}"]["full"]["mdd"])
               for name in allocations}
        front[bps] = [name for name,(cagr,mdd) in pts.items()
                      if not any(other>=cagr and risk>=mdd and (other>cagr or risk>mdd)
                                 for other,risk in pts.values())]
    return {"study_sessions":len(path),"accounts":accounts,"pairs":pairs,"frontier_by_bps":front,
            "drawdowns":common_drawdowns(wallets,allocations),
            "asset_return_correlations_to_qqq":{s:correlation(r,asset_returns["QQQ"]) for s,r in asset_returns.items()},
            "classification":"EXPLORATORY_PROXY_AND_RETROSPECTIVE_CONDITIONAL","holdout":"2026_SEALED",
            "archived_ledger_parity":"A at 0/10/25 and QQQ/SPY at 10 bps"}, wallets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--preflight",action="store_true")
    action.add_argument("--output",type=Path)
    args = parser.parse_args()
    data,receipt = preflight()
    if args.preflight:
        print(encode(receipt).decode(),end="")
        return
    sources = json.loads((RESULT/"SOURCES.json").read_bytes())
    if plain(receipt)!=sources["preflight"]:
        raise ValueError("Replay inputs differ from pre-outcomes receipt")
    output = args.output.resolve()
    if output == WORK.resolve() or not output.is_relative_to(WORK.resolve()):
        parser.error("Output must be in this task's ignored local directory")
    metrics,wallets = run(data)
    output.mkdir(parents=True,exist_ok=True)
    ledger = output/"LEDGERS.json"
    ledger.write_bytes(encode(wallets))
    metrics["local_ledger_sha256"] = digest(ledger)
    (output/"METRICS.json").write_bytes(encode(metrics))
    print(f"{len(wallets)} accounts x {metrics['study_sessions']} sessions")


if __name__ == "__main__":
    main()
