"""Matched C2 accounts from the C1 preopen replay and fixed candidate rules."""
import argparse
from collections import Counter
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path

from tools.evaluate_watchlist_timing import CAPITAL, LOCAL
from tools.replay_g_etf_priority import log_components
from tools.replay_portfolio_discovery import prior_trend
from tools.replay_portfolio_prototype import (
    SCENARIOS, replay, replay_inputs, select_targets, serialize, stats,
)

TASK = "us-c2-autonomous-portfolio-optimization-20261110"
PREVIOUS = "us-c1-portfolio-prototype-20261110"
BASE = "25c_10s"
ZERO = D(0)
FLAT = (D('.20'),)*5
TILT = tuple(map(D, ('.25','.25','.20','.15','.15')))


def deferred_symbols(previous, holdings, rejected, trailing, prior_breaches, monthly):
    if monthly:
        return ()
    return tuple(s for s in previous if holdings.get(s, 0) > 0 and rejected.get(s) == "BELOW_TREND"
                 and s not in prior_breaches and trailing[s] >= D("-.15"))


def fill_vacancies(selected, rank, trailing, stock_group):
    used = {stock_group[s] for s in selected if s in stock_group}
    result = list(selected)
    for s in sorted(rank, key=lambda ticker: (-rank[ticker], ticker)):
        if len(result) == 5:
            break
        group = stock_group.get(s)
        if s in result or rank[s] <= ZERO or trailing[s] < D("-.15"):
            continue
        if group is not None and (group in used or len(used) == 3):
            continue
        if group is not None:
            used.add(group)
        result.append(s)
    return tuple(result)


def assign_rank_slots(previous, selected, rank, monthly, *, scheme=TILT):
    if monthly:
        active_scheme = TILT if len(selected) == 5 else FLAT
        ordered = sorted(selected, key=lambda ticker: (-rank[ticker], ticker))
        return dict(zip(ordered, active_scheme))
    slots = {s: previous[s] for s in selected if s in previous}
    free = sorted((Counter(scheme)-Counter(slots.values())).elements(), reverse=True)
    additions = [s for s in selected if s not in slots]
    if len(additions) > len(free):
        raise ValueError("rank-weight slot capacity exceeded")
    return {**slots, **dict(zip(additions, free))}


def policy_for(name, sessions, panel, stock_group):
    slots, scheme = {}, FLAT
    def policy(day, info, previous, positions, monthly):
        nonlocal slots, scheme
        i = info["i"]
        selected = select_targets(previous, info, stock_group, monthly)
        blocked = dict(info["issuer_block"])
        deferred = ()
        if name == "confirm" and not monthly:
            breaches = [s for s in previous if info["rejected"].get(s) == "BELOW_TREND"]
            prior_breaches = {s for s in breaches if not prior_trend(panel, s, i-1)}
            trailing = {s: info["marks"][s]/max(bar.close for bar in panel[s][i-63:i])-1 for s in breaches}
            deferred = deferred_symbols(previous, positions, info["rejected"], trailing, prior_breaches, monthly)
            selected += deferred
            for symbol in deferred:
                blocked.setdefault(symbol, "EXIT_CONFIRMATION_NO_ADD")
        cap = info["cap"]
        added = ()
        start_of_week = day.isocalendar()[:2] != sessions[i-1].isocalendar()[:2]
        if name in {"weekly","tilt","shallow"} and cap == 1 and start_of_week and not monthly:
            filled = fill_vacancies(selected, info["rank"], info["drawdowns"], stock_group)
            added, selected = filled[len(selected):], filled
        weight_cap = D(".75") if name == "shallow" and cap == D(".5") else cap
        weights = dict.fromkeys(selected, D(".2")*weight_cap)
        if name == "tilt":
            if monthly:
                scheme = TILT if len(selected) == 5 else FLAT
            slots = assign_rank_slots(slots,selected,info["rank"],monthly,scheme=scheme)
            weights = {s:w*cap for s,w in slots.items()}
        if sum(weights.values(),ZERO)>weight_cap:
            raise ValueError("policy breached its exposure cap")
        parked = name == "park" and cap == 1 and len(selected) < 5
        if parked:
            weights["SPY"] = D(".2")
        return selected, blocked, weights, {"deferred":deferred, "weekly_added":added, "parked":parked}
    return policy


def paired_bridge(left, right, panel, index):
    names = ("held_mark","intraday","commission","section31","slippage")
    amounts = dict.fromkeys(names,ZERO)
    old = [{}, {}]
    for a,b in zip(left,right,strict=True):
        if a["day"] != b["day"]:
            raise ValueError("paired clocks diverge")
        i = index[a["day"]]
        fractions, nets = [], []
        for k,row in enumerate((a,b)):
            holding = sum((q*(panel[s][i].close-panel[s][i-1].close) for s,q in old[k].items()),ZERO)
            fills = [f for f in row["executions"] if f["shares"]]
            intraday = sum((f["shares"]*(panel[f["symbol"]][i].close-f["open_reference"]) for f in fills),ZERO)
            costs = [sum((f[c] for f in fills),ZERO) for c in names[2:]]
            values = (holding,intraday,*(-v for v in costs))
            change = row["nav"]-row["prior_nav"]
            if abs(change-sum(values,ZERO)) > D("1e-17"):
                raise ValueError("paired attribution did not reconcile")
            fractions.append([v/row["prior_nav"] for v in values])
            nets.append(change/row["prior_nav"])
            old[k] = row["positions"]
        differences = [x-y for x,y in zip(*fractions,strict=True)]
        for label,value in zip(names,log_components(*nets,differences),strict=True):
            amounts[label] += value
    actual = (left[-1]["nav"]/right[-1]["nav"]).ln()
    if abs(actual-sum(amounts.values(),ZERO)) > D("1e-20"):
        raise ValueError("terminal wealth bridge did not reconcile")
    return {"terminal_log_gap":actual, "contribution":amounts}


def diagnostics(rows):
    exits, quick, held_days = 0, 0, Counter()
    last_exit, old = {}, {}
    for i,r in enumerate(rows):
        positions = r["positions"]
        for s,q in old.items():
            if q and not positions.get(s,0):
                exits += 1
                last_exit[s] = i
        for s,q in positions.items():
            if q:
                held_days[s] += 1
                if not old.get(s,0) and s in last_exit and i-last_exit.pop(s) <= 20:
                    quick += 1
        old = positions
    return {"full_exits":exits, "quick_reentries":quick, "position_days":dict(held_days),
            "deferred_positions":sum(len(r.get("policy_trace",{}).get("deferred",())) for r in rows),
            "vacancies_in_full_g_days":sum(r["g_cap"]==1 and len(r["selected"])<5 for r in rows),
            "weekly_additions":sum(len(r.get("policy_trace",{}).get("weekly_added",())) for r in rows),
            "park_target_days":sum(r.get("policy_trace",{}).get("parked",False) for r in rows),
            "full_g_days":sum(r["g_cap"]==1 for r in rows),
            "half_g_days":sum(r["g_cap"]!=1 for r in rows)}


def full_stats(rows):
    groups = {"2017-2021":(2017,2021), "2022-2025":(2022,2025)}
    return {**stats(rows,9), "diagnostics":diagnostics(rows),
            "annual":{y:stats([r for r in rows if r["day"].year==y],1) for y in range(2017,2026)},
            "periods":{k:stats([r for r in rows if a<=r["day"].year<=b],b-a+1) for k,(a,b) in groups.items()}}


def run(output, arms):
    *args, frozen = replay_inputs()
    sessions, panel, _, _, _, _, _, groups, _ = args
    index = {d:i for i,d in enumerate(sessions)}
    old = LOCAL/PREVIOUS
    predecessor = json.loads((old/"RECEIPT.json").read_bytes())
    old_metrics = json.loads((old/"METRICS.json").read_bytes())["accounts"]
    output.mkdir(parents=True,exist_ok=True)
    metrics, fingerprints = {}, {}
    with (output/"LEDGERS.jsonl").open("wb") as stream:
        digest = hashlib.sha256()
        for fee,scenario in SCENARIOS.items():
            original = replay("prototype",scenario,*args)
            original_bytes = serialize({"scenario":fee,"name":"prototype","daily":original})
            if hashlib.sha256(original_bytes).hexdigest()!=predecessor["account_sha256"][fee]["prototype"]:
                raise ValueError("C1 prototype replay fingerprint changed")
            metrics[fee] = {"baseline":full_stats(original), "controls":old_metrics[fee]}
            fingerprints[fee] = {}
            for name in arms:
                rows = replay("prototype",scenario,*args,policy=policy_for(name,sessions,panel,groups))
                if len(rows)!=2262 or max(len(r["tickets"]) for r in rows)>15:
                    raise ValueError("candidate violated calendar or ticket contract")
                metrics[fee][name] = {**full_stats(rows), "bridge":paired_bridge(rows,original,panel,index)}
                encoded = serialize({"scenario":fee,"name":name,"daily":rows})
                stream.write(encoded)
                digest.update(encoded)
                fingerprints[fee][name] = hashlib.sha256(encoded).hexdigest()
                if fee==BASE:
                    x = metrics[fee][name]
                    print(name, "CAGR", round(x["cagr"]*100,3), "MDD", round(x["mdd"]*100,3),
                          "NAV", round(x["end_nav"],2), "diagnostics", x["diagnostics"])
    target = CAPITAL*D("1.5")**9
    result = serialize({"accounts":metrics,"target_nav":target})
    (output/"METRICS.json").write_bytes(result)
    (output/"RECEIPT.json").write_bytes(serialize({
        "frozen":frozen, "baseline_metrics_sha256":predecessor["metrics_sha256"],
        "baseline_ledger_sha256":predecessor["local_ledgers_sha256"],
        "metrics_sha256":hashlib.sha256(result).hexdigest(),"ledgers_sha256":digest.hexdigest(),
        "account_sha256":fingerprints,"arms":arms,
    }))


def audit(output, *, scenarios=SCENARIOS):
    receipt = json.loads((output/"RECEIPT.json").read_bytes())
    metrics_bytes = (output/"METRICS.json").read_bytes()
    if hashlib.sha256(metrics_bytes).hexdigest() != receipt["metrics_sha256"]:
        raise ValueError("C2 metrics identity mismatch")
    metrics = json.loads(metrics_bytes)["accounts"]
    seen, maximum, digest = set(), 0, hashlib.sha256()
    with (output/"LEDGERS.jsonl").open("rb") as stream:
        for line in stream:
            digest.update(line)
            account = json.loads(line)
            fee, name, rows = account["scenario"], account["name"], account["daily"]
            key = (fee,name)
            if key in seen or len(rows)!=2262 or hashlib.sha256(line).hexdigest()!=receipt["account_sha256"][fee][name]:
                raise ValueError("C2 saved account identity mismatch")
            seen.add(key)
            previous, nav = None, CAPITAL
            totals = dict.fromkeys(("commission","section31","slippage"),ZERO)
            for row in rows:
                prior, end = D(row["prior_nav"]), D(row["nav"])
                if (prior != nav or row["previous_day"] != previous or (previous and row["asof"] != previous)
                        or row["asof"] >= row["day"] or D(row["buying_power"]) < ZERO
                        or abs(end-prior-sum(map(D,row["pnl"].values()),ZERO))>D("1e-17")):
                    raise ValueError("C2 saved NAV or timing mismatch")
                tickets, fills = row["tickets"], row["executions"]
                maximum = max(maximum,len(tickets))
                if len(tickets)>15 or sum(D(t["reserve"]) for t in tickets)>D(row["opening_buying_power"]):
                    raise ValueError("C2 saved ticket or cash mismatch")
                for t,f in zip(tickets,fills,strict=True):
                    q = f["shares"]
                    if (t["id"] != f["id"] or t["symbol"] != f["symbol"]
                            or t["shares"] != q+f["remainder"] or q*t["shares"] < 0
                            or abs(q)>min(abs(t["shares"]), row["planned_capacity"][t["symbol"]])):
                        raise ValueError("C2 saved execution changed a frozen ticket")
                    if q:
                        if (q > 0 and (D(f["price"]) > D(t["limit"])
                                       or q*D(f["price"])+D(f["fee"]) > D(t["reserve"]))) or (
                                q < 0 and D(f["price"]) < D(t["limit"])):
                            raise ValueError("C2 execution crossed limit")
                        for label in totals:
                            totals[label] += D(f[label])
                previous, nav = row["day"], end
            account_metrics = metrics[fee][name]
            if nav!=D(account_metrics["end_nav"]) or any(v!=D(account_metrics[k]) for k,v in totals.items()):
                raise ValueError("C2 fees or terminal NAV did not reconcile")
    if seen!={(fee,arm) for fee in scenarios for arm in receipt["arms"]} or digest.hexdigest()!=receipt["ledgers_sha256"]:
        raise ValueError("C2 saved ledger coverage mismatch")
    evidence = {"status":"PASS","accounts":len(seen),"account_days":2262*len(seen),"max_tickets":maximum}
    (output/"AUDIT.json").write_bytes(serialize(evidence))
    print(json.dumps(evidence,sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=LOCAL/TASK/"round1")
    parser.add_argument("--arms", nargs="+", choices=("confirm","weekly","park","tilt","shallow"), default=["confirm"])
    parser.add_argument("--audit", action="store_true")
    options = parser.parse_args()
    if options.audit:
        audit(options.output)
    else:
        run(options.output,options.arms)
