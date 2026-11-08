"""Replay CFTC institutional futures positioning against fixed G regimes."""
from collections import Counter
from decimal import Decimal as D
import json
from statistics import StatisticsError, correlation

from CODE.cftc_positioning import available, load, signals
from tools.evaluate_watchlist_timing import LOCAL
from tools.replay_fubon_buying_power import BrokerExecution, bank_calendar, summarize
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, replay
from tools.replay_gim_timing import BROKER, ROOT, TASK as PREVIOUS, inputs, phases, restore, timing_path


TASK = "us-institutional-flow-g-reentry-20261108"
REGIMES = {"old": (False,False), "exit": (True,False), "entry": (False,True), "both": (True,True)}
ARMS = ("position", "breadth", "joint")
STEP = D(".25")


def price_flags(sessions, panel, risks):
    spy = panel["SPY"]
    flags = {}
    for i, day in enumerate(sessions):
        if day not in risks:
            continue
        last = spy[i-1]
        past = last.close/spy[i-6].close-ONE
        above = risks[day][2]
        previous = risks.get(sessions[i-5])
        support = previous is not None and past > ZERO and above >= 4 and above >= previous[2]+1
        volume = last.volume > sum((b.volume for b in spy[i-20:i]), ZERO)/20
        flags[day] = past,support,volume
    return flags


def risk_allows(previous, cap, unknown, risk):
    _, _, _, vix, spread = risk
    return not unknown and cap < ONE and cap >= previous and vix < 30 and spread < D(".50")


def overlay(base, risks, flow, price, arm, threshold):
    cap, previous = ONE, ONE
    path = {}
    for day,(shadow,unknown) in base.items():
        if not unknown:
            signal = flow.get(day)
            position = signal is not None and min(signal.asset_changes) >= threshold
            breadth = price[day][1]
            active = (position if arm == "position" else breadth if arm == "breadth" else position and breadth)
            cap = min(D(".75"),shadow+STEP) if active and risk_allows(previous,shadow,unknown,risks[day]) else shadow
        previous = shadow
        path[day] = cap,unknown
    return path


def event_audit(base, candidate, control, flow, prices):
    reference = restore(base["daily"])
    own = candidate["daily"]
    hold = restore(control["daily"])
    order_map = {o["day"]: o for o in candidate["orders"]}
    out = []
    for start, end in phases(reference):
        last = len(reference)-1 if end is None else end-1
        first = next((i for i in range(start,last+1) if own[i]["cap"] > reference[i]["cap"]),None)
        additions = [i for i in range(start,last+1) if own[i]["cap"] > reference[i]["cap"]]
        first_buy = next((i for i in additions if any(f["units"] > 0 for f in
                          order_map.get(own[i]["day"],{}).get("fills",[]))),None)
        next_step = next((i for i in range(start+1,last+1) if reference[i]["cap"] > reference[i-1]["cap"]),end)
        rebound_low = min(range(max(0,start-1),last+1),key=lambda i:hold[i]["nav"])
        end_index = end if end is not None else last
        g_rebound = reference[end_index]["nav"]/reference[rebound_low]["nav"]-ONE
        candidate_rebound = own[end_index]["nav"]/own[rebound_low]["nav"]-ONE
        hold_rebound = hold[end_index]["nav"]/hold[rebound_low]["nav"]-ONE
        relative = (own[end_index]["nav"]/own[max(0,start-1)]["nav"] /
                    (reference[end_index]["nav"]/reference[max(0,start-1)]["nav"])).ln()
        day = None if first is None else own[first]["day"]
        signal = flow.get(day)
        withdrawal = sum(any(own[j]["cap"] <= reference[j]["cap"] for j in range(i+1,min(last+1,i+11)))
                         for i in additions if i == start or own[i-1]["cap"] <= reference[i-1]["cap"])
        out.append(dict(start=reference[start]["day"], end=reference[last]["day"], first_add=day,
                        first_buy=None if first_buy is None else own[first_buy]["day"],
                        shadow_first_recovery=None if next_step is None else reference[next_step]["day"],
                        lead_sessions=None if first_buy is None or next_step is None else next_step-first_buy,
                        observation=None if signal is None else signal.observed,
                        earliest_cutoff=None if signal is None else signal.cutoff,
                        market_support=None if day is None else prices[day][1],
                        extra_cap_sessions=len(additions), withdrawal_within_10=withdrawal,
                        candidate_minus_base_log=relative,
                        original_rebound_gap=hold_rebound-g_rebound,
                        candidate_rebound_gap=hold_rebound-candidate_rebound,
                        false_alarm=min(hold[i]["nav"]/hold[max(0,start-1)]["nav"]-ONE
                                        for i in range(start,last+1)) >= D("-.02")))
    return out


def predictive(sessions, panel, risks, prices, flow, old):
    spy = panel["SPY"]
    rows = []
    seen = set()
    for i,day in enumerate(sessions):
        signal = flow.get(day)
        if day.year < 2017 or signal is None or signal.observed in seen or day not in old:
            continue
        seen.add(signal.observed)
        cap, unknown = old[day]
        prev_cap = old[sessions[i-1]][0]
        trend, _, above, vix, spread = risks[day]
        past, support, volume = prices[day]
        row = dict(day=day, observed=signal.observed, cutoff=signal.cutoff, lag_days=(day-signal.observed).days,
                   net_change=signal.asset_changes, leveraged_change=signal.leveraged_changes,
                   trend=trend, breadth=above, vix=vix, spread=spread,
                   position=min(signal.asset_changes) >= D(".005"), price_support=support, volume_support=volume,
                   spy_past_5=past, risk_ok=risk_allows(prev_cap,cap,unknown,risks[day]),
                   forward={str(n): spy[i+n-1].close/spy[i].opening-ONE if i+n <= len(spy) else None
                            for n in (1,5,20)})
        rows.append(row)
    groups = {}
    for label, sample in (("all",rows),("defense_risk_ok",[r for r in rows if r["risk_ok"]])):
        groups[label] = {}
        for key, predicate in (("position",lambda r:r["position"]),("no_position",lambda r:not r["position"]),
                               ("breadth",lambda r:r["price_support"]),("joint",lambda r:r["position"] and r["price_support"]),
                               ("price_volume_breadth",lambda r:r["price_support"] and r["volume_support"])):
            picked = [r for r in sample if predicate(r)]
            avg = {}
            for n in ("1","5","20"):
                values = [r["forward"][n] for r in picked if r["forward"][n] is not None]
                avg[n] = dict(n=len(values),mean=None if not values else sum(values,ZERO)/len(values),
                              positive=None if not values else D(sum(x>0 for x in values))/len(values))
            groups[label][key] = dict(n=len(picked),average=avg)
    correl = {}
    for name in ("spy_past_5","vix","breadth","spread"):
        known = [r for r in rows if r[name] is not None]
        try:
            correl[name] = correlation([float(min(r["net_change"])) for r in known],
                                       [float(r[name]) for r in known],method="ranked")
        except StatisticsError:
            correl[name] = None
    return dict(rows=rows,groups=groups,rank_correlation=correl)


def main():
    local = LOCAL / TASK
    sessions,panel,quarters,pool,risks,_,original,_ = inputs()
    prior_file = LOCAL / PREVIOUS / "ledger.json"
    manifest = json.loads((ROOT/"RESULTS"/PREVIOUS/"SOURCES.json").read_text(encoding="utf-8"))
    if digest(prior_file) != manifest["local_output_sha256"]["ledger.json"]:
        raise ValueError("predecessor timing ledger mismatch")
    prior = json.loads(prior_file.read_text(encoding="utf-8"))
    prior_stat = json.loads((LOCAL/PREVIOUS/"metrics.json").read_text(encoding="utf-8"))
    if digest(LOCAL/PREVIOUS/"metrics.json") != manifest["local_output_sha256"]["metrics.json"]:
        raise ValueError("predecessor timing metrics mismatch")
    weeks,positions = load(local)
    releases = signals(weeks,positions)
    flow = available(sessions,releases)
    lagged = available(sessions,releases,lag=1)
    price = price_flags(sessions,panel,risks)
    bank = bank_calendar(BROKER)
    reference = restore(original["cases"]["SPY/hold/10"]["daily"])
    indices = {d:i for i,d in enumerate(sessions)}
    paths = {key:timing_path(risks,*rules) for key,rules in REGIMES.items()}
    prediction = predictive(sessions,panel,risks,price,flow,paths["old"])
    metrics = {}
    ledgers = {}
    def run(wallet,bps,regime,arm,*,threshold=D(".005"),lag=False,issuer=False):
        mode = lagged if lag else flow
        path = overlay(paths[regime],risks,mode,price,arm,threshold)
        execution = BrokerExecution(sessions,bank,"B_PHASE") if wallet == "B" else None
        case = replay(sessions,panel,quarters,pool,path,"quality",bps,issuer,execution=execution)
        suffix = "/I" if issuer else ""
        base_name = f"{wallet}/{bps}/{regime}{suffix}"
        hold_name = f"{wallet}/{bps}/hold{suffix}"
        base = prior[base_name]
        hold = prior[hold_name]
        base_daily = restore(base["daily"])
        daily = case["daily"]
        for x,y in zip(base_daily,daily,strict=True):
            if (x["day"],x["unknown"],x["issuer_gate"]) != (y["day"],y["unknown"],y["issuer_gate"]):
                raise ValueError("matched inputs diverged")
            if y["cap"] > max(x["cap"],D(".75")):
                raise ValueError("overlay exceeds cap")
        volume = sum((abs(f["units"])*panel[f["ticker"]][indices[o["day"]]].opening
                      for o in case["orders"] for f in o["fills"]),ZERO)
        shortages = ([v for o in case["orders"] for v in o["skipped"].values()
                      if v == "INSUFFICIENT_SETTLED_CASH"] if execution is None else execution.shortages)
        stat = summarize(case,reference,restore(hold["daily"]),volume,shortages,execution)
        del stat["quarter_ends"]
        stat["comparison"] = dict(base=base_name,hold=hold_name,
            base_log_effect=(daily[-1]["nav"]/base_daily[-1]["nav"]).ln(),
            hold_log_effect=(daily[-1]["nav"]/D(hold["daily"][-1]["nav"])).ln())
        stat["event_audit"] = event_audit(base,case,hold,mode,price)
        stat["exposure_days"] = dict(Counter(str(row["cap"]) for row in daily))
        stat["year_end_nav"] = {row["day"].year:row["nav"] for row in daily}
        name = f"{wallet}/{bps}/{regime}/{arm}{suffix}"
        if lag:
            name += "/lag"
        if threshold > D(".005"):
            name += "/tight"
        metrics[name] = stat
        if execution is not None:
            case["funding_journal"] = execution.book.journal
        ledgers[name] = case
    for wallet in ("A","B"):
        for bps in (0,10,25):
            for regime in REGIMES:
                for arm in ARMS:
                    run(wallet,bps,regime,arm)
    for regime in REGIMES:
        run("B",10,regime,"position",lag=True)
        run("B",10,regime,"position",threshold=D(".01"))
    for regime in ("old","both"):
        for arm in ARMS:
            run("B",10,regime,arm,issuer=True)
    interaction = {}
    for wallet in ("A","B"):
        for bps in (0,10,25):
            def gain(regime,arm):
                return metrics[f"{wallet}/{bps}/{regime}/{arm}"]["comparison"]["base_log_effect"]
            interaction[f"{wallet}/{bps}"] = dict(
                flow_x_exit_old_recovery=gain("exit","position")-gain("old","position"),
                flow_x_exit_staged_recovery=gain("both","position")-gain("entry","position"),
                flow_x_staged_recovery_old_exit=gain("entry","position")-gain("old","position"),
                flow_x_staged_recovery_early_exit=gain("both","position")-gain("exit","position"),
                flow_given_breadth={k:gain(k,"joint")-gain(k,"breadth") for k in REGIMES},
                joint_minus_individual={k:gain(k,"joint")-gain(k,"breadth")-gain(k,"position") for k in REGIMES},
            )
    coverage = Counter(day.year for day in weeks)
    usable = Counter(day.year for day,value in flow.items() if day.year>=2017 and value is not None)
    result = dict(coverage=coverage, usable_sessions=usable, observations=len(weeks), valid_four_week_reports=len(releases),
                  metrics=metrics, interaction=interaction, predictive=prediction,
                  archived_controls={k:{n:v[n] for n in ("final","metrics","longest_underwater")}
                                     for k,v in prior_stat["cases"].items()
                                     if k.split("/")[2] in {"hold",*REGIMES}})
    for file,obj in (("metrics.json",result),("ledger.json",ledgers)):
        (local/file).write_text(json.dumps(obj,default=str,separators=(",",":")),encoding="utf-8")
    print(f"{len(weeks)} weekly reports; {len(ledgers)} new wallets × {len(reference)} sessions")


if __name__ == "__main__":
    main()
