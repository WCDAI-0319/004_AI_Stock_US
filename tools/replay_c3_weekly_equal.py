"""Replay and stress the two frozen C3 candidates, without reading 2026 prices."""
import argparse
from dataclasses import replace
from datetime import date
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path

from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT
from tools.replay_c2_portfolio_optimization import audit, paired_bridge, policy_for
from tools.replay_portfolio_discovery import window
from tools.replay_portfolio_prototype import SCENARIOS, market_context, replay, replay_inputs, serialize, stats

TASK = "us-c3-weekly-refill-equal-weight-robustness-20261110"
C1 = "us-c1-portfolio-prototype-20261110"
C2 = "us-c2-autonomous-portfolio-optimization-20261110"
ARMS = ("weekly", "passive")
MAIN = "25c_10s"
PRESSURE = "50c_10s"
ZERO = D(0)
EVENTS = (
    ("2022-02-02", "EXC", "CEG distribution 1:3",
     "https://www.nasdaqtrader.com/TraderNews.aspx?id=eca2022-5"),
    ("2023-01-04", "GE", "GEHC distribution 1:3",
     "https://www.ge.com/news/press-releases/ge-completes-separation-of-ge-healthcare"),
    ("2023-05-05", "SMH", "2-for-1 split",
     "https://www.vaneck.com/us/en/press-releases/smh-vaneck-semiconductor-etf-share-split-press-release.pdf"),
    ("2024-04-02", "GE", "GEV distribution 1:4",
     "https://www.ge.com/news/reports/ge-board-of-directors-approves-spin-off-of-ge-vernova-ge-vernova-and-ge-aerospace-to-launch"),
    ("2024-06-10", "NVDA", "10-for-1 split",
     "https://investor.nvidia.com/files/doc_downloads/2024/06/nvidia-2024-stock-split_faq_investors.pdf"),
)


def month_windows(days, months=36):
    if months < 1:
        raise ValueError("window requires a positive month count")
    boundaries = [0]
    boundaries += [i for i in range(1,len(days))
                   if (days[i].year,days[i].month) != (days[i-1].year,days[i-1].month)]
    boundaries.append(len(days))
    return list(zip(boundaries[:-months],boundaries[months:],strict=True)) if len(days) else []


def paired_window(rows, years):
    return {"start":rows[0]["day"], "end":rows[-1]["day"], "sessions":len(rows),
            **window(rows,rows[0]["prior_nav"],years)}


def pair_metrics(weekly, passive):
    return {"weekly_cagr_minus_passive":weekly["cagr"]-passive["cagr"],
            "weekly_mdd_minus_passive":weekly["mdd"]-passive["mdd"],
            "weekly_nav_minus_passive":weekly["end_nav"]-passive["end_nav"]}


def rolling_pair(rows_by_arm):
    days = [r["day"] for r in rows_by_arm["weekly"]]
    if days != [r["day"] for r in rows_by_arm["passive"]]:
        raise ValueError("rolling account calendars differ")
    intervals = month_windows(days)
    if len(intervals) != 73:
        raise ValueError("incomplete 36-month rolling calendar")
    results = []
    for start,end in intervals:
        metrics = {k:paired_window(v[start:end],3) for k,v in rows_by_arm.items()}
        results.append({**metrics, **pair_metrics(*[metrics[k] for k in ARMS])})
    def wins(key):
        return sum(r[key]>ZERO for r in results)
    return {
        "windows":results, "count":len(results),
        "weekly_cagr_wins":wins("weekly_cagr_minus_passive"),
        "weekly_shallower_mdd_wins":wins("weekly_mdd_minus_passive"),
        "weekly_two_axis_wins":sum(r["weekly_cagr_minus_passive"]>0 and r["weekly_mdd_minus_passive"]>0
                                   for r in results),
        "passive_two_axis_wins":sum(r["weekly_cagr_minus_passive"]<0 and r["weekly_mdd_minus_passive"]<0
                                    for r in results),
        "nonoverlap_start_indices":[0,36,72],
    }


def arm_summary(rows):
    annual = {year:stats([r for r in rows if r["day"].year==year],1) for year in range(2017,2026)}
    return {**stats(rows,9), "annual":annual,
            "periods":{f"{a}-{b}":paired_window([r for r in rows if a<=r["day"].year<=b],b-a+1)
                       for a,b in ((2017,2021),(2022,2025))}}


def events(rows_by_arm, panel, index):
    result = []
    for stamp, symbol, terms, source in EVENTS:
        day = date.fromisoformat(stamp)
        i = index[day]
        detail = {}
        for name,rows in rows_by_arm.items():
            at = next(j for j,row in enumerate(rows) if row["day"]==day)
            pre, row = rows[at-1], rows[at]
            prior_weight = pre["positions"].get(symbol,0)*panel[symbol][i-1].close/pre["nav"]
            detail[name] = {"prior_session":pre["day"],"prior_proxy_weight":prior_weight,
                            "signed_asset_pnl_fraction":row["pnl"].get(symbol,ZERO)/pre["nav"],
                            "opening_orders":sum(t["symbol"]==symbol for t in row["tickets"]),
                            "opening_fills":sum(f["symbol"]==symbol and bool(f["shares"]) for f in row["executions"])}
        result.append({"symbol":symbol,"day":stamp,"terms":terms,"source":source,
                       "independent_broker_entitlement_verified":False,"arms":detail})
    return result


def run_arm(name, scenario, args):
    sessions,panel,_,_,_,_,_,groups,_ = args
    if name=="weekly":
        return replay("prototype",scenario,*args,policy=policy_for("weekly",sessions,panel,groups))
    return replay("passive",scenario,*args)


def turnover_anchor(rows):
    def turnover(row):
        return sum((abs(f["shares"])*f["price"] for f in row["executions"] if f["shares"]),ZERO)/row["prior_nav"]
    return max(rows[1:],key=turnover)["day"]


def shocks(baselines, rows):
    peaks = {baselines[name]["peak"] for name in ARMS}
    troughs = {baselines[name]["trough"] for name in ARMS}
    if None in peaks | troughs or peaks & troughs:
        raise ValueError("extrema for same-direction stress not identifiable")
    trade_days = {turnover_anchor(rows[name]) for name in ARMS}
    jump = D(".005")
    extrema = {**dict.fromkeys(peaks,jump), **dict.fromkeys(troughs,-jump)}
    turnover = dict.fromkeys(trade_days,jump)
    return {"peak_up_trough_down":extrema,
            "peak_down_trough_up":{d:-v for d,v in extrema.items()},
            "turnover_days_up":turnover,"turnover_days_down":{d:-v for d,v in turnover.items()}}


def shocked_inputs(args, index, changes):
    sessions,panel,bank,pool,facts,candidates,_,groups,end = args
    modified = {s:list(bars) for s,bars in panel.items()}
    for day,change in changes.items():
        i = index[day]
        for symbol in candidates:
            bar = panel[symbol][i]
            modified[symbol][i] = replace(bar, opening=bar.opening*(1+change), close=bar.close*(1+change))
    context,_ = market_context(sessions,modified,pool,facts,candidates)
    return sessions,modified,bank,pool,facts,candidates,context,groups,end


def encode_account(name, fee, rows):
    return serialize({"name":name,"scenario":fee,"daily":rows})


def run(output):
    *args,frozen = replay_inputs()
    sessions,panel,_,_,_,candidates,_,_,_ = args
    index = {day:i for i,day in enumerate(sessions)}
    prior1 = json.loads((ROOT/"RESULTS"/C1/"SOURCES.json").read_bytes())
    prior2 = json.loads((ROOT/"RESULTS"/C2/"SOURCES.json").read_bytes())
    controls_bytes = (ROOT/"RESULTS"/C1/"METRICS.json").read_bytes()
    if hashlib.sha256(controls_bytes).hexdigest() != prior1["metrics_sha256"]:
        raise ValueError("original control metric fingerprint changed")
    controls = json.loads(controls_bytes)["accounts"]
    output.mkdir(parents=True,exist_ok=True)
    accounts,fingerprints,stress,roll,main_events,attribution = {},{},{},{},[],{}
    ledger_digest,stress_digest = hashlib.sha256(),hashlib.sha256()
    with (output/"LEDGERS.jsonl").open("wb") as baseline_stream, (output/"STRESS_LEDGERS.jsonl").open("wb") as stress_stream:
        for fee,scenario in SCENARIOS.items():
            rows = {name:run_arm(name,scenario,args) for name in ARMS}
            expected = {"weekly":prior2["account_sha256"][fee]["weekly"],
                        "passive":prior1["account_sha256"][fee]["passive"]}
            fingerprints[fee] = {}
            for name,account in rows.items():
                data = encode_account(name,fee,account)
                value = hashlib.sha256(data).hexdigest()
                if len(account)!=2262 or value != expected[name]:
                    raise ValueError(f"original ledger parity failed: {fee}/{name}")
                fingerprints[fee][name] = value
                baseline_stream.write(data)
                ledger_digest.update(data)
            baseline = {name:arm_summary(value) for name,value in rows.items()}
            accounts[fee] = baseline
            roll[fee] = rolling_pair(rows)
            if fee not in (MAIN,PRESSURE):
                continue
            attribution[fee] = paired_bridge(rows["weekly"],rows["passive"],panel,index)
            if fee==MAIN:
                main_events = events(rows,panel,index)
            stress[fee] = {}
            for label,changes in shocks(baseline,rows).items():
                adjusted = shocked_inputs(args,index,changes)
                scenario_metrics, hashes = {},{}
                for name in ARMS:
                    updated = run_arm(name,scenario,adjusted)
                    data = encode_account(name,fee+"/"+label,updated)
                    stress_stream.write(data)
                    stress_digest.update(data)
                    hashes[name] = hashlib.sha256(data).hexdigest()
                    scenario_metrics[name] = stats(updated,9)
                stress[fee][label] = {
                    "opening_close_fraction_by_day":{str(day):v for day,v in changes.items()},
                    "accounts":scenario_metrics,"account_sha256":hashes,
                    **pair_metrics(*[scenario_metrics[k] for k in ARMS]),
                }
    keep = ("SPY","QQQ","SMH","etf_70_30","quality_70_30")
    metrics = serialize({"accounts":accounts,"rolling":roll,"corporate_action_exposure":main_events,
                         "matched_controls":{fee:{k:c[k] for k in keep} for fee,c in controls.items()},
                         "attribution":attribution,"synthetic_stress":stress,"target_nav":CAPITAL*D("1.5")**9})
    (output/"METRICS.json").write_bytes(metrics)
    (output/"RECEIPT.json").write_bytes(serialize({"arms":ARMS,"candidates":candidates,"frozen":frozen,
        "account_sha256":fingerprints,"metrics_sha256":hashlib.sha256(metrics).hexdigest(),
        "ledgers_sha256":ledger_digest.hexdigest(),"stress_ledgers_sha256":stress_digest.hexdigest()}))


def audit_all(output):
    audit(output)
    receipt = json.loads((output/"RECEIPT.json").read_bytes())
    metrics = json.loads((output/"METRICS.json").read_bytes())
    expected = {(f"{fee}/{case}",name):(record["account_sha256"][name],record["accounts"][name])
                for fee,cases in metrics["synthetic_stress"].items() for case,record in cases.items() for name in ARMS}
    seen, digest, max_tickets = set(), hashlib.sha256(), 0
    with (output/"STRESS_LEDGERS.jsonl").open("rb") as stream:
        for line in stream:
            digest.update(line)
            record = json.loads(line)
            key = (record["scenario"],record["name"])
            days = record["daily"]
            fingerprint, final = expected[key]
            max_tickets = max(max_tickets,max(len(row["tickets"]) for row in days))
            if (key in seen or len(days)!=2262 or max_tickets>15
                    or hashlib.sha256(line).hexdigest()!=fingerprint or D(days[-1]["nav"])!=D(final["end_nav"])
                    or any(D(r["buying_power"])<ZERO for r in days)):
                raise ValueError("stress replay failed saved identity or accounting checks")
            seen.add(key)
    if seen!=expected.keys() or len(seen)!=16 or digest.hexdigest()!=receipt["stress_ledgers_sha256"]:
        raise ValueError("stress ledger coverage mismatch")
    evidence = json.loads((output/"AUDIT.json").read_bytes())
    evidence.update(stress_accounts=len(seen),stress_account_days=len(seen)*2262,stress_max_tickets=max_tickets)
    (output/"AUDIT.json").write_bytes(serialize(evidence))
    print(json.dumps(evidence,sort_keys=True))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=LOCAL/TASK)
    parser.add_argument("--audit",action="store_true")
    opts=parser.parse_args()
    if opts.audit:
        audit_all(opts.output)
    else:
        run(opts.output)
