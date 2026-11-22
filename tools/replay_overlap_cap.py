"""Audit joint downside and the single QQQ/SMH limit in frozen approved accounts."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from hashlib import sha256
from io import TextIOWrapper
import json
from statistics import mean

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_etf_frontier import daily_record, mechanics, verified
from tools.replay_approved_long_history import early_curve, prepare_market, year_span
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import summarize
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, END, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_fixed_equity_budget import normalize_weights
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_lly_cap_equity_exposure import daily_weights, layer_comparison, overlay_policy
from tools.replay_portfolio_prototype import SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json
from tools.replay_simple_etf_core import (
    LOCAL as OLD_LOCAL, OUT as OLD, PERIODS, REQUIRED,
    absolute_qualification, annual_units, same_risk_qualification,
)

OUT = ROOT / "RESULTS/us-approved-universe-c2-materiality-next-20261122"
LOCAL = ROOT / "DATA/local" / OUT.name
COST = "25c_10s"
GROUP = ("QQQ", "SMH")
LIMIT = D(".30")
ZERO, ONE = D(0), D(1)
OLD_ACCOUNTS = (*[f"{b}_{mode}" for b in BENCHMARKS for mode in ("ORIG","MATCH")],
                "CAP_ORIG","CAP_MATCH","CAP_RISK","ETF_ORIG","ETF_MATCH","BROAD_SMH_MATCH")
PAIRS = {"CAP_CLUSTER_RAW":"CAP_ORIG","CAP_CLUSTER_SAME_BUDGET":"CAP_MATCH"}
RISK = "CAP_CLUSTER_RISK"


def restrict_group(weights):
    gross = sum(weights.values(), ZERO)
    group = sum((weights.get(s, ZERO) for s in GROUP), ZERO)
    shifted = group - gross*LIMIT
    eligible = {s:w for s,w in weights.items() if s not in (*GROUP,"LLY") and w > ZERO}
    if shifted <= ZERO or not eligible:
        return weights, ZERO
    released = dict(weights)
    shift_out = {s:(w-w*shifted/group) for s,w in weights.items() if s in GROUP}
    receive = sum(eligible.values(),ZERO)
    released.update({s:w+w*shifted/receive for s,w in eligible.items()})
    released.update(shift_out)
    if abs(sum(released.values(),ZERO)-gross) > D("1e-24") or set(released)!=set(weights):
        raise ValueError("concentration rule failed to conserve the equity budget")
    return released, shifted


def read_predecessor(previous, context):
    paths = defaultdict(lambda: {"net": {}, "zero": {}})
    with gzip_open(verified(OLD_LOCAL,previous["nav"]), "rt", encoding="utf-8", newline="") as stream:
        for r in DictReader(stream):
            name, day = r["account"], date.fromisoformat(r["date"])
            if name not in OLD_ACCOUNTS:
                continue
            if day in paths[name]["net"]:
                raise ValueError("duplicate source valuation")
            for mode in paths[name]:
                paths[name][mode][day] = D(r[f"nav_{mode}_usd"])
    for name in OLD_ACCOUNTS:
        for mode, sequence in paths[name].items():
            if tuple(sequence) != tuple(context):
                raise ValueError("source valuations do not cover the causal calendar")
            if sequence[max(context)] != D(previous["periods"][name][mode]["full"]["end_nav"]):
                raise ValueError("previous valuation and published results differ")
    return dict(paths)


def cap_source(previous, positions, context):
    meta = previous["reused"]["CAP_ORIG"]
    raw = ROOT/meta["path"]
    if digest(raw) != meta["sha256"]:
        raise ValueError("old raw position ledger changed")
    files = {"CAP_ORIG": (raw, meta["account"]),
             "CAP_MATCH": (verified(OLD_LOCAL, previous["ledger"]), "CAP_MATCH")}
    tapes = {}
    for label,(path,account) in files.items():
        mapped = {}
        with gzip_open(path, "rt", encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                if row["account"]!=account or row.get("scope","unscaled")!="unscaled":
                    continue
                d = date.fromisoformat(row["day"])
                if d in mapped or D(row["nav_net"])!=positions[label]["net"][d] or row["asof"]>=row["day"]:
                    raise ValueError("original position tape does not match NAV date or information clock")
                mapped[d] = row
        if tuple(mapped)!=tuple(context):
            raise ValueError("original position tape does not cover the causal calendar")
        tapes[label] = mapped
    return tapes, {n:{"filename":p.name,"sha256":digest(p),"account":a} for n,(p,a) in files.items()}


def audit_overlap(tape, panel, context, review_days):
    prior, daily, reviews = {}, {}, {}
    for day,row in tape.items():
        i = context[day]["i"]
        marks = {s:panel[s][i-1].close for s,q in prior.items() if q}
        invested = sum((prior[s]*p for s,p in marks.items()),ZERO)
        group_value = sum((prior[s]*marks[s] for s in GROUP if s in marks), ZERO)
        group_quantities = {s:prior.get(s,0) for s in GROUP}
        changes = {s:prior[s]*(panel[s][i].close-p) for s,p in marks.items()}
        together = all(q>0 for q in group_quantities.values())
        both_down = together and all(changes[s]<ZERO for s in GROUP)
        if both_down:
            loss = -sum((changes[s] for s in GROUP),ZERO)
            stock_loss = -sum((c for c in changes.values() if c<ZERO),ZERO)
        else:
            loss, stock_loss = ZERO, ZERO
        daily[day] = {"both_held":together,"both_down":both_down,"preopen_group_value":group_value,
                      "preopen_group_nav_fraction":group_value/D(row["prior_nav"]),
                      "preopen_group_stock_fraction":group_value/invested if invested else None,
                      "group_loss":loss,"gross_stock_loss":stock_loss,"opening_quantities":group_quantities}
        if day in review_days:
            original = {s:D(w) for s,w in row["targets"].items()}
            new, shifted = restrict_group(original)
            gross = sum(original.values(),ZERO)
            reviews[day] = {"day":day, "asof":row["asof"],"original":original,"candidate":new,
                            "share_of_equity_shifted":shifted/gross,
                            "reference_dollars_shifted":shifted*D(row["prior_nav"])}
        prior = row["positions"]
    return daily, reviews


def summarize_audit(rows, reviews):
    phase = {}
    for p in PERIODS:
        bounds = None if p=="full" else tuple(map(int,p.split("-")))
        within = lambda d: bounds is None or bounds[0]<=d.year<=bounds[-1]
        joint = [(d,x) for d,x in rows.items() if within(d) and x["both_down"]]
        samples = [x for d,x in reviews.items() if within(d)]
        losses = sum((x["group_loss"] for _,x in joint),ZERO)
        total = sum((x["gross_stock_loss"] for _,x in joint),ZERO)
        h = [x for d,x in rows.items() if within(d) and x["both_held"]]
        phase[p] = {"both_held":len(h),"joint_down":len(joint),
                    "avg_group_value_on_joint_down":mean(x["preopen_group_value"] for _,x in joint) if joint else None,
                    "avg_group_opening_nav_fraction":mean(x["preopen_group_nav_fraction"] for x in h) if h else None,
                    "joint_days_group_gross_loss":losses,"joint_days_all_gross_stock_loss":total,
                    "group_fraction_of_gross_loss":losses/total if total else None,
                    "reviews":len(samples),"changed_reviews":sum(x["share_of_equity_shifted"]>ZERO for x in samples),
                    "large_changes":sum(x["share_of_equity_shifted"]>=D(".02") for x in samples),
                    "reference_dollars_shifted_total":sum(x["reference_dollars_shifted"] for x in samples),
                    "worst_joint_days":[{"day":d,**x} for d,x in sorted(joint,key=lambda a:-a[1]["group_loss"])[:5]]}
    return phase


def materiality(tapes,panel,context,identity):
    months = fixed_calendar(tuple(context),"month")
    profiles, targets = {}, {}
    for name,tape in tapes.items():
        d,r = audit_overlap(tape,panel,context,months)
        profiles[name] = summarize_audit(d,r)
        targets[name] = r
        (LOCAL/f"DAILY_{name}.jsonl").write_bytes(b"".join(serialize({"day":k,**v}) for k,v in d.items()))
    training = profiles["CAP_ORIG"]["2017-2021"]
    touched = training["large_changes"] >= 12
    meaningful = training["joint_down"] >= 30 and training["group_fraction_of_gross_loss"] >= D(".25")
    ref = {"decision":"MATERIAL" if touched and meaningful else "NOT_MATERIAL",
           "source_ledgers":identity,"profiles":profiles}
    return ref, targets


def plans_for(targets,schedule,context,panel):
    plans = {name:{d.isoformat():r["candidate"] for d,r in targets[base].items()} for name,base in PAIRS.items()}
    budgets, fit = {}, {}
    unscaled = plans["CAP_CLUSTER_RAW"]
    for raw, current in schedule.items():
        day = date.fromisoformat(raw)
        i = context[day]["i"]
        composition = normalize_weights(unscaled[raw],ONE)
        sigma = annual_units(panel,i,{"group_cap":composition})["group_cap"]
        common = D(current["common"])
        budget = min(ONE,common/sigma)
        budgets[day.year] = budget
        fit[raw] = {"asof":current["asof"],"target":common,"unscaled_vol":sigma,
                    "stock_budget":budget,"estimated_vol":sigma*budget}
    plans[RISK] = {d:normalize_weights(w,budgets[date.fromisoformat(d).year]) for d,w in unscaled.items()}
    return plans, fit


def evaluate(plans, paths, prior_accounts, market, bank, curve):
    dates,panel,context = market
    period = {n:prior_accounts[n] for n in OLD_ACCOUNTS}
    args = (dates,panel,bank,{}, {min(context):{}},HISTORICAL,context,{},last_execution_day(dates,bank))
    ledger = LOCAL/"CANDIDATE_LEDGER.jsonl.gz"
    nav_file = LOCAL/"NAV_STANDARD.csv.gz"
    proofs = {}
    with ledger.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as saved:
        for name,book in plans.items():
            calendar = {date.fromisoformat(d):None for d in book}
            rows = replay("prototype",SCENARIOS[COST],*args,policy=overlay_policy(book,dict.fromkeys(context,ONE)),
                          rebalance_calendar=calendar)
            shares = audit_daily(rows,panel,context,HISTORICAL)
            stock = stats(rows,year_span(min(context),max(context).year))
            stock["filled_orders"] = sum(f["shares"] != 0 for r in rows for f in r["executions"])
            balances,cash = expected_cash_rows([json.loads(serialize(r)) for r in rows],stock,
                                               start=min(context),market_days=len(context),symbols=HISTORICAL)
            values, interest = overlay(balances,curve,lambda _:None)
            nav = {mode:{r["day"]:r["nav"] for r in values[mode]} for mode in ("zero","net")}
            paths[name] = nav
            periods = summarize(nav,stock)["modes"]
            daily = {r["day"]:daily_record(r) for r in rows}
            period[name] = {mode:{p:{**item,**mechanics(daily,None if p=="full" else tuple(map(int,p.split("-"))))}
                                 for p,item in info["periods"].items()} for mode,info in periods.items()}
            for r,(d,weights) in zip(rows,daily_weights(book,context),strict=True):
                if (r["day"]!=d or r["targets"]!=weights or r["asof"]>=d or weights.get("LLY",ZERO)>D(".10")+D("1e-24")
                        or sum((weights[s] for s in GROUP),ZERO)>sum(weights.values(),ZERO)*LIMIT+D("1e-24")):
                    raise ValueError("recorded target violated the fixed timing/size rule")
                saved.write(serialize({"account":name,"nav_net":nav["net"][d],**r}))
            proofs[name] = {"cash":cash,"positions":shares,"fills":stock["filled_orders"],
                            "interest_by_year":{y:r["net_interest"] for y,r in interest.items()}}
    with nav_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as saved, \
         TextIOWrapper(saved,encoding="utf-8",newline="\n") as stream:
        table=writer(stream,lineterminator="\n")
        table.writerow(("account","date","zero_usd","net_usd"))
        for name,v in paths.items():
            table.writerows((name,d,v["zero"][d],v["net"][d]) for d in context)
    return {"period":period,"proofs":proofs,"nav":{"file":nav_file.name,"sha256":digest(nav_file),
            "rows":len(paths)*len(context)},"new_ledger":{"file":ledger.name,"sha256":digest(ledger),
            "rows":len(plans)*len(context),"fills":sum(x["fills"] for x in proofs.values())}}


def comparison(book):
    net = {n:m["net"] for n,m in book.items()}
    effect = {}
    for n,ref in PAIRS.items():
        effect[n] = {}
        for p in PERIODS:
            a,b = net[n][p],net[ref][p]
            result = layer_comparison(a,b,a["mean_equity_exposure"],b["mean_equity_exposure"])
            days_a = a["trough_to_recovery_or_end_sessions"]
            days_b = b["trough_to_recovery_or_end_sessions"]
            result["recovery_improvement"] = days_b-days_a if a["recovery"] and b["recovery"] else None
            effect[n][p] = result
    absolute, matched = {}, {}
    for p in PERIODS:
        absolute[p] = absolute_qualification(net["CAP_CLUSTER_RAW"][p],{b:net[f"{b}_ORIG"][p] for b in BENCHMARKS})
        matched[p] = same_risk_qualification(net[RISK][p],{b:net[f"{b}_MATCH"][p] for b in BENCHMARKS})
    pair_pass = {}
    for n,results in effect.items():
        gains = all(results[p]["timing_comparable"] and results[p]["complex_minus_simple_cagr"]>ZERO for p in REQUIRED)
        recovery = all(results[p]["complex_minus_simple_mdd"]>=D(".02") or
                       (results[p]["recovery_improvement"] is not None and results[p]["recovery_improvement"]>=20)
                       for p in ("full","2022-2025"))
        pair_pass[n] = gains and recovery
    return {"same_equity_effects":effect,"position_material_increment_met":all(pair_pass.values()),
            "absolute":absolute,"matched":matched,
            "absolute_gate":all(absolute[p]["pass"] for p in REQUIRED),"matched_gate":all(matched[p]["pass"] for p in REQUIRED)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--materiality-only",action="store_true")
    modes.add_argument("--turn-id")
    modes.add_argument("--reproduce-closed",action="store_true")
    opt=parser.parse_args()
    if opt.turn_id:
        verify_dispatch(OUT/"STATE.md",opt.turn_id)
    if opt.reproduce_closed and not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed task required for reproduction")
    prior, prior_sha = checked_json(OLD/"METRICS.json")
    annual, annual_sha = checked_json(OLD/"CALIBRATION.json")
    if (prior["holdout_2026_opened"] or max(annual["annual"])>END.isoformat()
            or annual_sha!=prior["calibration_sha256_lf"] or digest(ARCHIVE)!=ARCHIVE_SHA256):
        raise ValueError("approved data identity or date boundary changed")
    dates,panel,context,_,_ = prepare_market()
    previous = prior["cases"][COST]
    nav = read_predecessor(previous,context)
    tapes, identity = cap_source(previous,nav,context)
    LOCAL.mkdir(parents=True,exist_ok=True)
    material,target = materiality(tapes,panel,context,identity)
    fingerprint = {"baseline_metrics_sha256":prior_sha,"price_archive_sha256":ARCHIVE_SHA256,**material}
    if opt.materiality_only:
        print(serialize(fingerprint).decode().strip())
        return
    if json.loads(serialize(fingerprint))!=json.loads((OUT/"MATERIALITY.json").read_bytes()):
        raise ValueError("baseline materiality or frozen evidence changed")
    if material["decision"]!="MATERIAL":
        raise ValueError("threshold does not authorize a comparison")
    plans, fit = plans_for(target,annual["annual"],context,panel)
    curve, curve_sha = early_curve()
    bank_hashes = {n:digest(BROKER/n) for n in prior["bank_dates_sha256"]}
    if curve_sha!=prior["interest_sha256"] or bank_hashes!=prior["bank_dates_sha256"]:
        raise ValueError("settlement calendars or interest input do not match")
    result = evaluate(plans,nav,previous["periods"],(dates,panel,context),bank_calendar(BROKER),curve)
    checks = comparison(result["period"])
    output = {"freeze_no_2026":True,"standard_cost":COST,"prior_metrics_sha256":prior_sha,"annual_source_sha256":annual_sha,
              "source_nav":previous["nav"],"price_archive_sha256":ARCHIVE_SHA256,"market_days":len(context),
              "cash_interest_sha256":curve_sha,"bank_dates_sha256":bank_hashes,"materiality_sha256":checked_json(OUT/"MATERIALITY.json")[1],
              "forecast":fit,"new_target_sha256":sha256(serialize(plans)).hexdigest(),
              **result,"comparison":checks}
    (LOCAL/"METRICS.json").write_bytes(serialize(output))
    if opt.turn_id:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",opt.turn_id)))
    print(len(plans),"reconciled new accounts",result["new_ledger"],flush=True)


if __name__=="__main__":
    main()
