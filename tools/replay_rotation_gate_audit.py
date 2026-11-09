"""Audit gate failures and matched cash on the original sector rotation clock."""
from collections import Counter
from datetime import date
from decimal import Decimal as D
from itertools import combinations
import json
from pathlib import Path
import sys

from tools.evaluate_watchlist_timing import LOCAL, ROOT
from tools.replay_fubon_buying_power import BrokerExecution
from tools.replay_g_etf_priority import prepare, verified_json
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, quarter_inputs, replay
from tools.replay_g_downside_gate import annual_detail, compare, daily_economics
from tools.replay_quality_chip_budget import common_drawdowns
from tools.replay_sector_rotation_leaders import ANCHORS, COSTS, DESTINATIONS, SLOT, rotation
from tools.replay_v3_batch import encode, summary

TASK = "us-c1-sector-rotation-gate-audit-20261109"
WORK = LOCAL / TASK
PREVIOUS = "us-c1-sector-rotation-stock-leaders-20261109"
EXPANDED = (*DESTINATIONS, "XLB", "XLY")


def month_clock(study):
    first = {}
    for day in study:
        first.setdefault((day.year,day.month),day)
    return dict.fromkeys(first.values())


def audit_counts(book):
    states, primary, independent, common = Counter(), Counter(), Counter(), Counter()
    first, gates, together, market, source = Counter(), Counter(), Counter(), Counter(), Counter()
    transfers = 0
    prior = dict.fromkeys(ANCHORS)
    for decision in book.values():
        for anchor, slot in decision["slots"].items():
            states[slot["status"]] += 1
            primary[slot["first_block"] or "TRANSFER"] += 1
            independent.update(slot.get("market_blocks",()))
            common.update("+".join(pair) for pair in combinations(slot.get("market_blocks",()),2))
            if slot["status"]=="TRANSFER" and prior[anchor]!=slot["target"]:
                transfers += 1
            prior[anchor] = slot["target"] if slot["status"]=="TRANSFER" else None
            if slot["status"]=="BASE":
                source.update(name for name,blocked in (
                    ("TREND_OK",slot["source_trend_ok"]),("DOWNSIDE_NOT_ELEVATED",not slot["source_downside_elevated"])) if blocked)
            for check in slot["candidates"].values():
                first[check["first_block"] or "PASS"] += 1
                gates.update(check["failures"])
                together.update("+".join(pair) for pair in combinations(check["failures"],2))
                market["MARKET_ALLOWED" if not slot["market_blocks"] else "MARKET_BLOCKED"] += 1
    return {"slot_count":sum(states.values()),"slot_status":states,"slot_first_block":primary,
            "market_denominator":states["CASH"]+states["TRANSFER"],"market_independent":independent,"market_joint":common,
            "base_independent":source,"candidate_count":sum(first.values()),"candidate_first_block":first,
            "candidate_independent":gates,"candidate_joint":together,"candidate_market_split":market,"transfer_starts":transfers}


def target_for(entry, scale):
    result = {"QQQ":D(".70")}
    for anchor,row in entry["slots"].items():
        dest = row["target"]
        if dest is not None:
            result[dest] = SLOT if dest==anchor else SLOT*scale
    return result


def strip_audit(book):
    return {str(day):{"signal_day":str(r["signal_day"]),"breadth":r["breadth"],
                      "slots":{s:{"target":a["target"],"status":a["status"],
                                  "candidates":{t:{k:c[k] for k in ("score","trend_ok","co_down","eligible")}
                                                for t,c in a["candidates"].items()}}
                               for s,a in r["slots"].items()}}
            for day,r in book.items()}


def normalized(orders):
    return [{**r,"target":{s:D(w) for s,w in r["target"].items() if D(w)}} for r in orders]


def run(out):
    sessions,panel,clock,bank,frozen,_,_ = prepare()
    panel = {s:panel[s] for s in ("SPY","QQQ",*ANCHORS,*EXPANDED)}
    quarters = quarter_inputs(sessions,{})
    dates = {"Q":quarters, "M":month_clock(clock)}
    prior_source = json.loads((ROOT/"RESULTS"/PREVIOUS/"SOURCES.json").read_bytes())["output_sha256"]
    prior_dir = LOCAL/PREVIOUS/"seed17"
    previous = verified_json(prior_dir/"LEDGERS.json",prior_source["LEDGERS.json"])
    earlier_signals = verified_json(prior_dir/"SIGNALS.json",prior_source["SIGNALS.json"])["rotation"]
    signals = {f"{pool}_{when}":rotation(sessions,panel,clock,decisions,destinations=members,audit=True)
               for pool,members in (("ORIGINAL",DESTINATIONS),("EXPANDED",EXPANDED))
               for when,decisions in dates.items()}
    if json.loads(encode(strip_audit(signals["ORIGINAL_Q"]))) != earlier_signals:
        raise ValueError("Original signal audit differs")
    counts = {k:audit_counts(v) for k,v in signals.items()}
    if counts["ORIGINAL_Q"]["slot_status"] != {"BASE":76,"CASH":27,"TRANSFER":5}:
        raise ValueError("Original decision counts differ")

    index = {day:i for i,day in enumerate(sessions)}
    baseline = {"QQQ":D(".70"), **dict.fromkeys(ANCHORS,SLOT)}
    neutral = dict.fromkeys(clock,(ONE,False))
    metrics, ledgers, attribution, crisis = {}, {}, {}, {}
    cases = {k:("CASH","FULL","HALF") if row["transfer_starts"]>=5 else ("CASH","FULL") for k,row in counts.items()}

    def make(name,commission,slip):
        path = neutral if name in ("SPY","QQQ","A0") else clock
        weights = {name:ONE} if name in ("SPY","QQQ") else baseline
        fixed = lambda *_: weights
        schedules = None
        if "/" in name:
            kind, size = name.split("/")
            scale = {"CASH":ZERO,"HALF":D(".5"),"FULL":ONE}[size]
            schedules, allocation = {}, None
            for day in clock:
                if day in signals[kind]:
                    allocation = target_for(signals[kind][day],scale)
                schedules[day] = allocation
            fixed = lambda *_: baseline
        def schedule(day,_):
            cap = clock[day][0]
            return dict.fromkeys(panel,ZERO) | {s:w*cap for s,w in schedules[day].items()}
        return replay(sessions,panel,quarters,{},path,name,slip,False,execution=BrokerExecution(
            sessions,bank,"B_PHASE",commission_bps=commission),weight_builder=fixed,
            weight_schedule=schedule if schedules is not None else None)

    for commission,slip in COSTS:
        cost = f"{commission}c_{slip}s"
        names = ("SPY","QQQ","A0","A",*(f"{k}/{s}" for k,sizes in cases.items() for s in sizes))
        # Use the same G path for every ETF rotation and cash arm.
        batch = {name:make(name,commission,slip) for name in names}
        for a,b in (("A","A"),("A0","A0"),("QQQ","QQQ"),("ORIGINAL_Q/FULL","C"),("ORIGINAL_Q/CASH","CASH")):
            new,old = batch[a],previous[cost][b]
            raw = json.loads(encode(new))
            if raw["daily"]!=old["daily"] or normalized(raw["orders"])!=normalized(old["orders"]):
                raise ValueError(f"Original {cost}/{a} did not replay")
        ledgers[cost] = batch
        economics = {k:daily_economics(c,panel,sessions,index,commission) for k,c in batch.items()}
        metrics[cost] = {k:{**summary(c,batch["SPY"]["daily"],batch["A0"]["daily"],panel,index),
                            "annual_detail":annual_detail(c,economics[k])} for k,c in batch.items()}
        windows = {"full":(date(2017,1,3),date(2025,12,31)),
                   "2017_2021":(date(2017,1,3),date(2021,12,31)),
                   "2022_2025":(date(2022,1,1),date(2025,12,31))}
        # common_drawdowns reserves 10/A for the anchor account.
        reference = {"10/A":batch["A0"]} | {f"10/{k}":v for k,v in batch.items() if k!="A"}
        crisis[cost] = common_drawdowns(reference,tuple(k for k in batch if k!="A"))
        crisis[cost]["fixed_with_G"] = common_drawdowns({"10/A":batch["A0"],"10/FIXED":batch["A"]},("FIXED",))
        pairs = []
        for k,sizes in cases.items():
            for size in sizes[1:]:
                pairs.extend(((f"{k}/{size}",f"{k}/CASH"),(f"{k}/{size}","A")))
            if "HALF" in sizes:
                pairs.append((f"{k}/HALF",f"{k}/FULL"))
        attribution[cost] = {f"{a}-{b}":{w:compare(batch[a],batch[b],economics[a],economics[b],*span)
                                          for w,span in windows.items()} for a,b in pairs}
    decision = {f"{k}/{size}":all(all(row["log_growth_difference"]>ZERO for row in
                     attribution[cost][f"{k}/{size}-{k}/CASH"].values()) for cost in attribution)
                for k,sizes in cases.items() for size in sizes[1:]}
    out.mkdir(parents=True,exist_ok=True)
    (out/"LEDGERS.json").write_bytes(encode(ledgers))
    (out/"SIGNALS.json").write_bytes(encode({k:{str(day):r for day,r in v.items()} for k,v in signals.items()}))
    original_decisions = {}
    for day,row in signals["ORIGINAL_Q"].items():
        original_decisions[str(day)] = {"signal_day":row["signal_day"],"breadth":row["breadth"],"slots":{}}
        for anchor,slot in row["slots"].items():
            candidates = {s:{k:c[k] for k in ("failures","first_block","sample_sizes")}
                          for s,c in slot["candidates"].items()}
            original_decisions[str(day)]["slots"][anchor] = {**slot,"candidates":candidates}
    data = {"accounts":metrics,"audit":counts,"matched_pairs":attribution,"common_drawdowns":crisis,
            "original_decisions":original_decisions,
            "retain_vs_cash":decision,"costs":COSTS,"pools":{"original":DESTINATIONS,"expanded":EXPANDED},
            "holdout":"2026_SEALED","frozen":frozen,"prior_sha256":prior_source,
            "local_sha256":{n:digest(out/n) for n in ("LEDGERS.json","SIGNALS.json")}}
    (out/"METRICS.json").write_bytes(encode(data))
    print(f"{sum(map(len,metrics.values()))} replays; exact original day-by-day and normalized-order parity")


if __name__=="__main__":
    output = Path(sys.argv[1]).resolve()
    if not output.is_relative_to(WORK):
        raise ValueError("Use an ignored local output directory")
    run(output)
