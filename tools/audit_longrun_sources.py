"""Check bounded historical source evidence and register unopened 2026 identities."""
from csv import reader
from datetime import date, datetime, timezone
from decimal import Decimal as D
import json
from statistics import median
from zipfile import ZipFile

from tools.replay_approved_long_history import LATE, prepare_market
from tools.replay_fixed_approved import ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, END, HISTORICAL, ROOT, digest
from tools.replay_portfolio_prototype import serialize
from tools.replay_portfolio_risk_cycle import checked_json

OUT = ROOT/"RESULTS/us-roadmap-c2-longrun-spec-20261123"
LOCAL = ROOT/"DATA/local"/OUT.name
SOURCE = LOCAL/"kibot_evaluation"
FIRST = date(2016, 1, 1)
NAMES = tuple(sorted(set(HISTORICAL)|set(BENCHMARKS)))
EVENTS = {"QQQ": (date(2020,9,21),), "SPY": (date(2021,12,17),),
          "SMH": (date(2023,5,5),), "BNTX": (date(2022,6,2),)}


def get_bars(path):
    bars = {}
    with path.open(newline="",encoding="ascii") as handle:
        for stamp, *raw in reader(handle):
            d=datetime.strptime(stamp,"%m/%d/%Y").date()
            op,hi,lo,cl,vol=map(D,raw)
            if (not FIRST<=d<=END or d in bars or not D(0)<lo<=min(op,cl)<=max(op,cl)<=hi or vol<=0):
                raise ValueError(f"invalid, unordered or out-of-scope evaluation bar {path.name} {d}")
            bars[d]=(op,cl)
    if tuple(bars)!=tuple(sorted(bars)):
        raise ValueError("vendor source order changed")
    return bars


def opening_check(vendor, dates, original):
    differences, mark_errors, pairs=[],[],[]
    for d,p in zip(dates[1:],dates):
        if d not in vendor or p not in vendor or p not in original or d not in original:
            continue
        v=vendor[d][0]/vendor[p][1]-1
        o=original[d].opening/original[p].close-1
        diff=abs(v-o)*10000
        close_diff=abs(vendor[d][1]/vendor[p][1]-original[d].close/original[p].close)*10000
        differences.append(diff)
        mark_errors.append(close_diff)
        if diff>20 or close_diff>20:
            pairs.append(d)
    return {"paired_opening_days":len(differences),"median_open_gap_bps":median(differences),
            "max_open_gap_bps":max(differences),"opens_above_20bp":sum(x>20 for x in differences),
            "median_close_return_gap_bps":median(mark_errors),"max_close_return_gap_bps":max(mark_errors),
            "days_any_over_20bp":len(pairs),"first_5_material_days":pairs[:5]}


def historical():
    if digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("historical archive changed")
    receipt, receipt_sha=checked_json(SOURCE/"RECEIPT.json")
    dates,panel,context,original,_=prepare_market()
    cases={}
    for s in NAMES:
        evidence=receipt["files"][s]
        prices={}
        expected=set(d for d in dates if d>=LATE.get(s,FIRST))
        for mode,entry in evidence.items():
            path=SOURCE/f"{s}_{mode}.csv"
            if entry["status"]!="EVALUATION_ONLY" or digest(path)!=entry["sha256"]:
                raise ValueError("source evaluation identity changed")
            prices[mode]=get_bars(path)
            if len(prices[mode])!=entry["rows"]:
                raise ValueError("source row count changed")
        raw,split,adjusted=(prices[m] for m in ("raw","split","adjusted"))
        split_steps=[]
        distribution_changes=[]
        for d,p in zip(dates[1:],dates):
            if p not in expected:
                continue
            if all({d,p}<=b.keys() for b in (raw,split)):
                factor=(split[d][1]/raw[d][1])/(split[p][1]/raw[p][1])
                if abs(factor-1)>D(".05"):
                    split_steps.append({"date":d,"ratio_step":factor})
            if all({d,p}<=b.keys() for b in (split,adjusted)):
                factor=(adjusted[d][1]/split[d][1])/(adjusted[p][1]/split[p][1])
                if abs(factor-1)>D(".001"):
                    distribution_changes.append(d)
        cases[s]={"legal_first_in_analysis":min(original[s]),"first_review_eligible":next(
            (d for d,v in context.items() if s in v["eligible"]),min(context) if s in BENCHMARKS else None),
            "regular_price_source":evidence,"pre_issuer_rows_raw":sum(d<min(expected) for d in raw),
            "missing_eligible":{mode:sorted(expected-set(v)) for mode,v in prices.items()},
            "opening_check":opening_check(adjusted,tuple(d for d in dates if d in expected),original[s]),
            "split_factor_step_gt_5pct":split_steps,"distribution_factor_step_gt_10bp_count":len(distribution_changes),
            "named_event_checks":{d.isoformat():{"split_step":any(row["date"]==d for row in split_steps),
                                                 "distribution_step_over_10bp":d in distribution_changes}
                                  for d in EVENTS.get(s,())}}
    meta={"regular_open_definition":"first qualified trade of regular session, not broker auction receipt",
          "vendor_use":"FREE_INTERNAL_EVALUATION_ONLY","holds_are_proxies":True,"provider_receipt_sha256":receipt_sha,
          "verified_price_archive_sha256":ARCHIVE_SHA256,"scope_first":FIRST,"scope_last":END,
          "official_cash_actions_manifest_sha256_lf":checked_json(ROOT/"DATA/SOURCE_MANIFEST.json")[1],
          "symbols":cases,"SPCX":"UNKNOWN_NO_ELIGIBLE_SAME_ISSUER_HISTORY","formal_data_attestation":"NOT_ESTABLISHED"}
    (OUT/"SOURCE_EVALUATION.json").write_bytes(serialize(meta))


def seal_inventory():
    if digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("archive changed")
    target=tuple(sorted(set(NAMES)|{"SPCX"}))
    scan={}
    with ZipFile(ARCHIVE) as source:
        indexed={s:[n for n in source.namelist() if n.rsplit("/",1)[-1]==f"{s.lower()}.us.txt"] for s in target}
        for s,items in indexed.items():
            sessions=[]
            if len(items)==1:
                with source.open(items[0]) as stream:
                    for line in stream:
                        fields=line.split(b",",3)
                        if len(fields)==4 and fields[2].startswith(b"2026"):
                            sessions.append(date.fromisoformat(fields[2].decode()))
            scan[s]={"matching_members":len(items),"date_rows":len(sessions),
                     "first":min(sessions,default=None),"last":max(sessions,default=None)}
    prior=ROOT/"DATA/local/us-gim-november-event-completion-20261122/kibot/receipt.json"
    event, prior_sha=checked_json(prior)
    event_sample={s:event["symbols"][s]["raw"] for s in NAMES}
    record={"registration_type":"SCOPE_AND_FINGERPRINT_ONLY","registered_at_utc":datetime.now(timezone.utc).isoformat(),
            "accessed_by":"C_AIStock_11","formal_status":"NOT_SEALED","historical_research_used_2026_returns":False,
            "archive":{"provider":"Stooq","kind":"daily OHLCV adjusted price proxy",
                       "identity_sha256":ARCHIVE_SHA256,"parsed_fields":["date"],"symbol_scope":scan},
            "previous_event_snapshot":{"provider":"Kibot guest internal evaluation","scope":"existing receipt, no price files opened",
                "receipt_sha256_lf":prior_sha,"first":event["requested_window"][0],"last":event["requested_window"][-1],
                "fields":["date","open","high","low","close","volume"],"files":event_sample},
            "known_exposures":["user's earlier portfolio image","public market information","previously exposed 2026-11-02..2026-11-20 event"],
            "bar_date_from_only_verified_snapshot":True,"new_returns_valued":False}
    (OUT/"SEAL_INVENTORY.json").write_bytes(serialize(record))


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    choose=parser.add_mutually_exclusive_group(required=True)
    choose.add_argument("--historical",action="store_true")
    choose.add_argument("--register-2026",action="store_true")
    args=parser.parse_args()
    historical() if args.historical else seal_inventory()
