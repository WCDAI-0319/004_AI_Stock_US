"""Check the frozen policies on an independent evaluation-only price panel."""
import argparse
from csv import reader, writer
from datetime import date, datetime
from decimal import Decimal as D
from gzip import GzipFile
from io import TextIOWrapper

from tools.audit_longrun_sources import SOURCE, get_bars
from tools.evaluate_watchlist_timing import Bar
from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_long_history import early_curve, prepare_market
from tools.replay_fixed_approved import BENCHMARKS, BROKER, END, bank_calendar, digest, fixed_calendar
from tools.replay_fixed_equity_budget import normalize_weights
from tools.replay_overlap_cap import cap_source, read_predecessor
from tools.replay_portfolio_prototype import SCENARIOS, serialize
from tools.replay_portfolio_risk_cycle import checked_json
from tools.replay_roadmap_longrun import (
    COST, LOCAL, OLD, OUT, budget_plans, build_review, compare, new_case,
)
from tools.replay_simple_etf_core import CAP_OUT, FRONT_OUT, annual_schedule, primary_reviews

ONE = D(1)
QUOTE_PRECISION = D(".000001")


def second_panel(dates, original, context, provenance):
    independent, scales = {}, {}
    for symbol, series in original.items():
        path = SOURCE / f"{symbol}_adjusted.csv"
        expected = provenance["symbols"][symbol]["regular_price_source"]["adjusted"]["sha256"]
        if digest(path) != expected:
            raise ValueError(f"independent source changed for {symbol}")
        checked = get_bars(path)
        if series.keys() - checked.keys():
            raise ValueError(f"adjusted evaluation has gap after issuer entry {symbol}")
        first = min(series)
        scale = series[first].close / checked[first][1]
        scales[symbol] = {"first": first, "normalized_scale": scale}
        volumes = {}
        with path.open(newline="", encoding="ascii") as stream:
            for row in reader(stream):
                day = datetime.strptime(row[0], "%m/%d/%Y").date()
                if day in series:
                    volumes[day] = (D(row[-1]) / scale).quantize(ONE)
        bars = {
            day: Bar(
                (checked[day][0] * scale).quantize(QUOTE_PRECISION),
                (checked[day][1] * scale).quantize(QUOTE_PRECISION),
                volumes[day],
            )
            for day in series
        }
        independent[symbol] = [bars.get(day) for day in dates]
    replacement = {}
    for day, original_row in context.items():
        index = original_row["i"]
        marks = {symbol: independent[symbol][index - 1].close for symbol in original_row["marks"]}
        average = {
            symbol: sum(bar.volume for bar in independent[symbol][index - 20:index]) / 20
            for symbol in original_row["adv"]
        }
        replacement[day] = {**original_row, "marks": marks, "adv": average}
    return independent, replacement, scales


def run():
    provenance, proof_sha = checked_json(OUT / "SOURCE_EVALUATION.json")
    old, _ = checked_json(OLD / "METRICS.json")
    if old["holdout_2026_opened"] or provenance["scope_last"] != END.isoformat():
        raise ValueError("authorized history changed")
    dates,_,base,original,_=prepare_market()
    prior=old["cases"][COST]
    paths=read_predecessor(prior,base)
    tape,_=cap_source(prior,paths,base)
    panel,context,scales=second_panel(dates,original,base,provenance)
    cap,_=checked_json(CAP_OUT/"METRICS.json")
    front,_=checked_json(FRONT_OUT/"METRICS.json")
    reviews=primary_reviews(cap["costs"][COST]["long"],front["costs"][COST]["long"])
    schedule=annual_schedule(dates,panel,context,reviews)
    monthly=fixed_calendar(tuple(context),"month")
    annual={d.isoformat():r for d,r in schedule.items()}
    sizes={d.year:r["stock_budget"]["CAP"] for d,r in schedule.items()}
    raw_cap={d.isoformat():{s:D(w) for s,w in tape["CAP_ORIG"][d]["targets"].items()} for d in monthly}
    matched_cap={d:normalize_weights(w,sizes[date.fromisoformat(d).year]) for d,w in raw_cap.items()}
    matched_tape={"CAP_MATCH":{date.fromisoformat(d):{"targets":w} for d,w in matched_cap.items()}}
    plans={"CAP_ORIG":raw_cap,"CAP_MATCH":matched_cap}
    for b in BENCHMARKS:
        plans[f"{b}_ORIG"]={min(context).isoformat():{b:ONE}}
        plans[f"{b}_MATCH"]={d:{b:r["stock_budget"][b]} for d,r in annual.items()}
    candidates={}
    for branch in ("quarterly","satellite"):
        w,events=build_review(branch,tape["CAP_ORIG"],context,panel)
        new,forecast,risk=budget_plans(w,matched_tape,annual,context,panel)
        ids={n:f"{branch.upper()}_{n}" for n in new}
        plans.update({ids[n]:r for n,r in new.items()})
        candidates[branch]={"accounts":ids,"risk":risk,"forecasts":forecast,"events":events}
    cash_rate,curve_sha=early_curve()
    if curve_sha!=old["interest_sha256"] or any(digest(BROKER/n)!=h for n,h in old["bank_dates_sha256"].items()):
        raise ValueError("accounting inputs changed")
    day_groups,checks={},{}
    values={}
    ledger=LOCAL/"SOURCE_SENSITIVITY_LEDGER.jsonl.gz"
    nav_file=LOCAL/"SOURCE_SENSITIVITY_NAV.csv.gz"
    bank=bank_calendar(BROKER)
    with ledger.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as saved:
        for name,book in plans.items():
            values[name],day_groups[name],checks[name]=new_case(
                name,book,(dates,panel,context),bank,cash_rate,SCENARIOS[COST],saved)
    with nav_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as saved, \
         TextIOWrapper(saved,encoding="utf-8",newline="\n") as stream:
        table=writer(stream,lineterminator="\n")
        table.writerow(("account","date","zero_usd","net_usd"))
        for n,v in values.items():
            table.writerows((n,d,v["zero"][d],v["net"][d]) for d in context)
    ref={n:n for n in ("CAP_ORIG","CAP_MATCH",*[f"{b}_{m}" for b in BENCHMARKS for m in ("ORIG","MATCH")])}
    for branch,item in candidates.items():
        ids={**ref,**item["accounts"]}
        item["evaluation"]=compare({n:values[key] for n,key in ids.items()},
                                   {n:day_groups[key] for n,key in ids.items()},item["risk"])
    report = {
        "role": "EVALUATION_ONLY_NON_ADMITTED",
        "historical_through": END,
        "holdout_2026_opened": False,
        "source_evaluation_sha256": proof_sha,
        "normalizations": scales,
        "branches": candidates,
        "positions_and_cash": checks,
        "periods": day_groups,
        "ledger": {
            "file": ledger.name, "rows": len(context) * len(plans), "sha256": digest(ledger),
            "fills": sum(check["fills"] for check in checks.values()),
        },
        "nav": {"file": nav_file.name, "rows": len(context) * len(plans), "sha256": digest(nav_file)},
    }
    (LOCAL/"SOURCE_SENSITIVITY.json").write_bytes(serialize(report))
    print("Independent source",len(plans),"accounts",
          {b:{n:v["pass"] for n,v in q["evaluation"]["v34"]["full"].items()} for b,q in candidates.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--turn-id")
    mode.add_argument("--reproduce-closed",action="store_true")
    args=parser.parse_args()
    if args.turn_id:
        verify_dispatch(OUT/"STATE.md",args.turn_id)
    elif not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed work order required")
    run()
