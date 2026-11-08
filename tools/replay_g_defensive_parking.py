"""Matched replay of a frozen G path with cash, BIL and SHY parking."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path

from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT, build_panel, load_prices
from tools.replay_fubon_buying_power import BrokerExecution, plain
from tools.replay_g_etf_priority import (
    RESULT as PRIOR_RESULT, WORK as PRIOR_WORK, difference_by_leg, log_components, prepare,
    target_weights, verified_json,
)
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, load_series, quarter_inputs, replay
from tools.replay_gim_timing import ARCHIVE, phases
from tools.replay_i_policy_overlap import longest_underwater
from tools.replay_v3_batch import encode, summary

TASK = "us-c1-g-defensive-parking-carry-matched-20261109"
RESULT = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
RATE = LOCAL / "us-gim-satellite-defense-matched-20261108/DTB3.csv"
EQUITY = ("QQQ", "XLK", "XLI", "XLU")
PARK = ("BIL", "SHY")
NAMES = ("A", "G0", *PARK, "QQQ", "SPY")


def known_rates(sessions):
    rates = load_series(RATE)
    observed = sorted(day for day, rate in rates.items() if rate is not None)
    result = {}
    for i, day in enumerate(sessions[2:], start=2):
        value = rates[observed[bisect_right(observed, sessions[i-2])-1]]
        elapsed = (day-sessions[i-1]).days
        result[day] = value * elapsed / D(36500)
    return result


def preflight():
    receipt = json.loads((PRIOR_RESULT/"SOURCES.json").read_bytes())
    rate_receipt = json.loads((ROOT/"RESULTS/us-v3-goal-driven-batch-research-20261109/SOURCES.json").read_bytes())
    if digest(RATE) != rate_receipt["archive_input_sha256"]["DTB3.csv"]:
        raise ValueError("Archived rate input changed")
    sessions, panel, path, bank, frozen, _, _ = prepare()
    if plain(frozen) != receipt["signal"]:
        raise ValueError("Frozen G clock changed")
    prior = verified_json(PRIOR_WORK/"seed17/LEDGERS.json", receipt["local_ledger_sha256"])
    prior_metrics = verified_json(PRIOR_RESULT/"METRICS.json", receipt["metrics_sha256"])
    starts = {"SPY":"20160104", **dict.fromkeys(PARK, "20160104")}
    prices = load_prices(ARCHIVE, starts)
    _, market = build_panel(prices, starts)
    panel.update({s: market[s] for s in PARK})
    rates = known_rates(sessions)
    bars = {s: hashlib.sha256(encode({k: vars(v) for k, v in prices[s].items()})).hexdigest()
            for s in PARK}

    days = prior["QQQ/10/C"]["daily"]
    budget_days, indicative_cash_days, gross, added_nav = ZERO, ZERO, ZERO, ZERO
    annual, counts = {}, Counter()
    prev = CAPITAL
    previous_budget = ZERO
    for row, (session, (expected_cap, _)) in zip(days, path.items(), strict=True):
        day, nav, cap = date.fromisoformat(row["day"]), D(row["nav"]), D(row["cap"])
        if day != session or cap != expected_cap:
            raise ValueError("Archived G0 cap mismatch")
        budget_days += ONE-cap
        indicative_cash_days += max(ZERO, min(ONE-cap, D(row["cash"])/nav))
        interest = previous_budget * rates[day]
        gross += interest
        added_nav = added_nav * nav/prev + interest
        annual[str(day.year)] = {"g0_nav": nav, "no_cost_no_delay_rate_proxy_nav": nav+added_nav}
        prev, previous_budget = nav, nav*(ONE-cap)
        counts[str(cap)] += 1
    for y, row in annual.items():
        previous_year = annual.get(str(int(y)-1))
        base = previous_year["no_cost_no_delay_rate_proxy_nav"] if previous_year else CAPITAL
        row["no_cost_no_delay_rate_proxy_return"] = row["no_cost_no_delay_rate_proxy_nav"]/base-ONE
    out = {
        "cap_path_sha256": frozen["path_sha256"], "cap_counts": counts, "total_days":len(days),
        "defense_sessions":sum(n for c,n in counts.items() if D(c)<ONE),
        "full_account_equivalent_cap_days":budget_days,
        "mean_target_budget_fraction":budget_days/len(days),
        "cash_balance_clipped_equivalent_days":indicative_cash_days,
        "gross_discount_yield_accrual_usd":gross, "terminal_rate_proxy_delta_usd":added_nav,
        "no_g_vs_g0_terminal_gap_usd":D(prior["QQQ/10/A"]["daily"][-1]["nav"])-prev,
        "rate_proxy_annual":annual,
        "rate_label":"UNTRADEABLE_DIAGNOSTIC: discount-rate accrual on prior-close target budget, no fees or settlement.",
        "stock_archive_sha256":frozen["archive_sha256"], "bond_in_range_price_sha256":bars,
        "rate_sha256":digest(RATE), "prior_ledgers_sha256":receipt["local_ledger_sha256"],
        "prior_metrics_sha256":receipt["metrics_sha256"], "bank_calendar_sha256":frozen["bank_calendar_sha256"],
        "calendar_year_asset_returns":{
            s:{y: prices[s][max(k for k in prices[s] if k[:4]==str(y))].close/
                  prices[s][max(k for k in prices[s] if k[:4]==str(y-1))].close-ONE
               for y in range(2017,2026)} for s in PARK},
    }
    return (sessions, panel, path, bank, prior, prior_metrics, rates), out


def measured_exposures(case, asset, panel, index):
    rows = []
    for row in case["daily"]:
        mark = panel[asset][index[row["day"]]].close if asset else ZERO
        defense = row["positions"].get(asset, 0)*mark/row["nav"]
        if row["exposure"] > ONE+D("1e-24") or (row["cap"] == ONE and defense):
            raise ValueError("Improper leverage or parking at full equity cap")
        rows.append((row["exposure"]-defense, defense))
    return rows


def attribution(case, control, asset, panel, index, rates):
    components = ["equity_exposure_at_qqq", "equity_mix", "treasury_rate_carry",
                  "bond_total_return_minus_rate_carry", "fees_and_slippage", "residual"]
    total = [ZERO]*len(components)
    years = defaultdict(lambda: [ZERO]*len(components))
    usd = Counter()
    cash = {"nav":CAPITAL,"positions":{}}
    orders = {row["day"]:row["fills"] for row in case["orders"]}
    control_orders = {row["day"]:row["fills"] for row in control["orders"]}
    prev, base = cash, cash
    for own, other in zip(case["daily"], control["daily"], strict=True):
        day = own["day"]
        if day != other["day"] or own["cap"] != other["cap"]:
            raise ValueError("Paired G paths differ")
        i = index[day]
        exposure = mix = bond = ZERO
        for row, ref, first, last in ((prev,base,"prev","open"),(own,other,"open","close")):
            def marks(s):
                return panel[s][i-1].close if first=="prev" else panel[s][i].opening
            returns = {s:(panel[s][i].opening if last=="open" else panel[s][i].close)/marks(s)-ONE
                       for s in EQUITY}
            w = {s:row["positions"].get(s,0)*marks(s)/prev["nav"] for s in EQUITY}
            ref_w = {s:ref["positions"].get(s,0)*marks(s)/base["nav"] for s in EQUITY}
            e, c = difference_by_leg(w, ref_w, returns, returns["QQQ"])
            exposure += e
            mix += c
            terminal = panel[asset][i].opening if last=="open" else panel[asset][i].close
            bond += row["positions"].get(asset,0)*(terminal-marks(asset))/prev["nav"]
        carry = prev["positions"].get(asset,0)*panel[asset][i-1].close*rates[day]/prev["nav"]
        def costs(fills, nav):
            return sum((f["fee"] + abs(f["units"])*abs(f["price"]-panel[f["ticker"]][i].opening)
                        for f in fills), ZERO)/nav
        fees = costs(control_orders.get(day,[]),base["nav"])-costs(orders.get(day,[]),prev["nav"])
        left, right = own["nav"]/prev["nav"]-ONE, other["nav"]/base["nav"]-ONE
        parts = exposure,mix,carry,bond-carry,fees
        residual = left-right-sum(parts)
        for k, value in enumerate(log_components(left,right,(*parts,residual))):
            total[k] += value
            years[day.year][k] += value
        usd["bond_adjusted_price_pnl"] += bond*prev["nav"]
        usd["synthetic_rate_carry_on_held_bond"] += carry*prev["nav"]
        usd["bond_excess_to_carry_proxy"] += (bond-carry)*prev["nav"]
        prev, base = own, other
    exact = (prev["nav"]/base["nav"]).ln()
    if abs(sum(total)-exact)>D("1e-23"):
        raise ValueError("Daily attribution does not reconcile")
    return {"log_wealth_delta":exact, "terminal_nav_delta_usd":prev["nav"]-base["nav"],
            "log_components":dict(zip(components,total)),
            "year_log_components":{y:dict(zip(components,items)) for y,items in years.items()},
            "bond_leg_pnl_usd":dict(usd)}


def settlement_and_reentry(case, control, asset, journal, index, exposures, base_exposures):
    daily = case["daily"]
    orders = {row["day"]:row for row in case["orders"]}
    sales = {f["id"]:f for f in journal if f["symbol"]==asset and f["shares"]<0}
    if any(credit in sales for f in journal for credit,_ in f["matched"]):
        raise ValueError("Prepaid a defensive ETF sale")
    if any(f["matched"] for f in journal if f["symbol"]==asset and f["shares"]>0):
        raise ValueError("Used unposted cash to buy defense")
    windows = []
    for start, end in phases(daily):
        if end is None:
            continue
        restore = daily[end]["day"]
        close_sale = sales.get(f"{restore}-{asset}")
        bank_due = close_sale["bank_due"] if close_sale else None
        until = next((i for i in range(end,len(daily)) if daily[i]["day"]>=bank_due),end) if bank_due else end
        parked_days = sum(exposures[i][1]>ZERO for i in range(start,end))
        first_bond = next((daily[i]["day"] for i in range(start,end) if exposures[i][1]>ZERO),None)
        next_defense = next((i for i in range(end+1, len(daily)) if daily[i]["cap"] < ONE), len(daily))
        first_post_buy = next((daily[i]["day"] for i in range(until, next_defense)
                               if any(f["units"]>0 and f["ticker"] in EQUITY
                                      for f in orders.get(daily[i]["day"],{}).get("fills",[]))),None) if close_sale else None
        funding_wait = sum(exposures[i][0]<base_exposures[i][0]-D(".01") for i in range(end,until))
        look = min(end+4,len(daily)-1)
        from_nav, base_nav = daily[end-1]["nav"],control["daily"][end-1]["nav"]
        windows.append({"g_reduction":daily[start]["day"],"first_parked":first_bond,
                        "first_parked_lag_sessions":index[first_bond]-index[daily[start]["day"]] if first_bond else None,
                        "parked_sessions":parked_days,"g_restore":restore,
                        "bond_market_settlement":close_sale["market_due"] if close_sale else None,
                        "bond_bank_posting":bank_due,"first_equity_buy_on_or_after_posting":first_post_buy,
                        "sessions_waiting_for_bond_posting":until-end,
                        "equity_exposure_shortfall_over_1pp_until_posting_sessions":funding_wait,
                        "five_session_restore_return_delta_vs_g0":
                          daily[look]["nav"]/from_nav-control["daily"][look]["nav"]/base_nav})
    return {"windows":windows,"sale_receipts":list(sales.values()),"no_park_purchase_used_unsettled":True,
            "no_bond_sale_prepaid":True,
            "bond_buy_count":sum(f["symbol"]==asset and f["shares"]>0 for f in journal),
            "equity_buy_wait_exposure_days":sum(w["equity_exposure_shortfall_over_1pp_until_posting_sessions"] for w in windows)}


def run(data):
    sessions,panel,path,bank,prior,prior_metrics,rates=data
    index={day:i for i,day in enumerate(sessions)}
    quarters=quarter_inputs(sessions,{})
    neutral=dict.fromkeys(path,(ONE,False))
    wallets, journals = {}, {}
    for bps in (0,10,25):
        for name in NAMES:
            benchmark=name in ("QQQ","SPY")
            asset=name if name in PARK else None
            mode="A" if name=="A" else "C"
            execution=BrokerExecution(sessions,bank,"B_PHASE",settled_only_asset=asset)
            def allocate(_, cap):
                target=target_weights("QQQ",mode,cap)
                if asset:
                    target[asset]=ONE-cap
                return target
            case=replay(sessions,panel,quarters,{},neutral if name=="A" or benchmark else path,
                        name if benchmark else "sector",bps,False,execution=execution,
                        weight_builder=None if benchmark else lambda *_: target_weights("QQQ","A",ONE),
                        cap_allocator=None if benchmark else allocate)
            key=f"{bps}/{name}"
            wallets[key]=case
            journals[key]=execution.book.journal
            if name in ("A","G0") or (benchmark and bps==10):
                prior_key=f"{name}/10/benchmark" if benchmark else f"QQQ/{bps}/{mode}"
                if plain(case)!=prior[prior_key]:
                    raise ValueError(f"Archived ledger parity failed: {prior_key}")
                if D(prior_metrics["accounts"][prior_key]["final_nav"])!=case["daily"][-1]["nav"]:
                    raise ValueError("Archived final NAV differs")
    result, pairs = {}, {}
    for key,case in wallets.items():
        bps,name=key.split("/")
        asset=name if name in PARK else None
        control=wallets[f"{bps}/G0"]
        exposures=measured_exposures(case,asset,panel,index)
        stats=summary(case,wallets[f"{bps}/SPY"]["daily"],wallets[f"{bps}/A"]["daily"],panel,index)
        stats.update(average_equity_exposure=sum(e for e,_ in exposures)/len(exposures),
                     average_defense_exposure=sum(d for _,d in exposures)/len(exposures),
                     parked_sessions=sum(d>ZERO for _,d in exposures),
                     longest_underwater=longest_underwater(case["daily"]),max_direct_stock_weight=ZERO)
        result[key]=stats
        if asset:
            matched=measured_exposures(control,None,panel,index)
            gaps=[abs(a[0]-b[0]) for a,b in zip(exposures,matched,strict=True)]
            pair=attribution(case,control,asset,panel,index,rates)
            pair.update(equity_exposure_gap_mean=sum(gaps)/len(gaps),
                        equity_exposure_gap_days_over_1pp=sum(x>D(".01") for x in gaps),
                        settlement=settlement_and_reentry(case,control,asset,journals[key],index,exposures,matched))
            pairs[key]=pair
    return {"accounts":result,"pairs_vs_g0":pairs,"holdout":"2026_SEALED",
            "classification":"EXPLORATORY_PROXY","study_sessions":len(path),
            "exact_archived_ledger_parity":"A/G0 at 0/10/25 bps; QQQ and SPY at 10 bps"}, wallets, journals


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    action=parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--preflight",action="store_true")
    action.add_argument("--output",type=Path)
    args=parser.parse_args()
    data, receipt=preflight()
    if args.preflight:
        print(encode(receipt).decode(),end="")
        return
    sources=json.loads((RESULT/"SOURCES.json").read_bytes())
    if plain(receipt)!=sources["preflight"]:
        raise ValueError("Replay inputs differ from published pre-outcome receipt")
    output=args.output.resolve()
    if output==WORK.resolve() or not output.is_relative_to(WORK.resolve()):
        parser.error("Output must be under this task's ignored data directory")
    result, wallets, journals=run(data)
    output.mkdir(parents=True,exist_ok=True)
    for name,values in (("LEDGERS",wallets),("JOURNALS",journals)):
        file=output/f"{name}.json"
        file.write_bytes(encode(values))
        result[f"local_{name.lower()}_sha256"]=digest(file)
    (output/"METRICS.json").write_bytes(encode(result))
    print(f"{len(wallets)} accounts x {result['study_sessions']} sessions")


if __name__=="__main__":
    main()
