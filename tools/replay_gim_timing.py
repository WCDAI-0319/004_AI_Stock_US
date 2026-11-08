"""Attribute the original G timing and replay predeclared alternatives."""
import argparse
from collections import Counter
from datetime import date, datetime
from decimal import Decimal as D
import json
from pathlib import Path

from CODE.gim_satellite_inputs import HISTORY, cohort, financial_records
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, build_panel, load_prices
from tools.replay_fubon_buying_power import PREVIOUS_SHA, BrokerExecution, bank_calendar, plain, summarize
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import (
    BREADTH, ONE, ZERO, exposure_path, identity_gate, load_series, quarter_inputs,
    replay, risk_inputs,
)

TASK = "us-gim-exit-reentry-timing-20261108"
PRIOR = LOCAL / "us-gim-satellite-defense-matched-20261108"
BROKER = LOCAL / "us-fubon-buyingpower-gim-replay-20261108"
ARCHIVE = LOCAL / "us-stooq-browser-acquisition-20261107/d_us_txt.zip"
ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "RESULTS" / TASK
MAIN = "quality/exit5/10"
HOLD = "quality/hold/10"


def inputs():
    path = PRIOR / "replay.json"
    if digest(path) != PREVIOUS_SHA:
        raise ValueError("prior replay hash mismatch")
    original = json.loads(path.read_text(encoding="utf-8"))
    broker_file = BROKER / "replay.json"
    manifest = json.loads((RESULTS.parent / BROKER.name / "SOURCES.json").read_text(encoding="utf-8"))
    if digest(broker_file) != manifest["local_output_sha256"]["replay.json"]:
        raise ValueError("broker replay hash mismatch")
    broker = json.loads(broker_file.read_text(encoding="utf-8"))
    audit = Path(HISTORY) / "q1-2017/PROXY_2017Q1_CANDIDATE_AUDIT.csv"
    sic = Path(HISTORY) / "SEC_SIC_OBSERVATIONS.csv"
    macro = tuple(PRIOR / f"{s}.csv" for s in ("VIXCLS", "DCPF3M", "DTB3"))
    source_files = (ARCHIVE, audit, sic, *PRIOR.glob("CIK*.json"), *PRIOR.glob("identity-*.csv"), *macro)
    if {p.name: digest(p) for p in source_files} != original["input_sha256"]:
        raise ValueError("prior source hash mismatch")
    for year in range(2017, 2026):
        filename = f"tw-{year}.csv"
        if digest(BROKER / filename) != manifest["broker_inputs"][filename]["sha256"]:
            raise ValueError("bank calendar hash mismatch")
    sample = cohort(audit, sic)
    admitted = {r["symbol"]: r for rows in sample.values() for r in rows
                if identity_gate(PRIOR / f"identity-{r['symbol']}.csv")}
    pool = {k: [r["symbol"] for r in rows if r["symbol"] in admitted] for k, rows in sample.items()}
    records = {s: financial_records(PRIOR / f"CIK{r['issuer_cik']}.json") for s, r in admitted.items()}
    starts = dict.fromkeys(sorted(set((*BREADTH, "SPY", "QQQ", *records))), "20160104")
    dates, panel = build_panel(load_prices(ARCHIVE, starts), starts)
    sessions = tuple(datetime.strptime(x, "%Y%m%d").date() for x in dates)
    macro_series = tuple(load_series(p) for p in macro)
    risks = risk_inputs(sessions, panel, *macro_series)
    quarters = quarter_inputs(sessions, records)
    if pool != original["pool"] or plain({str(k): v for k, v in quarters.items()}) != original["asof"]:
        raise ValueError("PIT targets changed")
    return sessions, panel, quarters, pool, risks, macro_series, original, broker


def restore(daily):
    return [{**r, "day": date.fromisoformat(r["day"]), **{k: D(r[k]) for k in ("nav", "cap", "exposure")}}
            for r in daily]


def phases(daily):
    start = None
    for i, row in enumerate(daily):
        if row["cap"] < ONE and start is None:
            start = i
        if row["cap"] == ONE and start is not None:
            yield start, i
            start = None
    if start is not None:
        yield start, None


def diagnostic(case, control, risks):
    """Peak/trough are hindsight attribution only. All signals come from the archived clock."""
    daily, hold = restore(case["daily"]), restore(control["daily"])
    orders = {date.fromisoformat(o["day"]): o for o in case["orders"]}
    report = []
    for start, recovery in phases(daily):
        end = len(daily)-1 if recovery is None else recovery-1
        scan = range(max(0, start-20), end+1)
        day = lambda i: None if i is None else daily[i]["day"]
        peak = max(range(max(0, start-20), start), key=lambda i: hold[i]["nav"])
        trough = min(range(start-1, end+1), key=lambda i: hold[i]["nav"])
        def first(indices, predicate):
            return next((i for i in indices if predicate(i)), None)
        def tickets(i, side):
            return [f for f in orders.get(day(i), {}).get("fills", []) if f["units"]*side > 0]
        def warning(i):
            trend, broad, _, vol, spread = risks[day(i)]
            return trend and broad >= 5 and ((vol is not None and vol >= 25)
                                           or (spread is not None and spread >= D(".35")))
        def repair(i):
            _, _, above, vol, spread = risks[day(i)]
            return above >= 5 and vol is not None and vol < 25 and spread is not None
        warn = first(scan, warning)
        repaired = first(range(start+1, min(len(daily), end+2)), repair)
        red = first(range(start, end+1), lambda i: daily[i]["cap"] == ZERO)
        reduction = first(range(start, end+1), lambda i: tickets(i, -1))
        buy = None if recovery is None else first(range(recovery, len(daily)),
                                                    lambda i: tickets(i, 1) or daily[i]["cap"] < ONE)
        if buy is not None and not tickets(buy, 1):
            buy = None
        def ret(rows, a, b):
            return rows[b]["nav"]/rows[a]["nav"]-ONE
        pre = (reduction if reduction is not None else start)-1
        stop = recovery if buy is None and recovery is not None else buy
        stop = end if stop is None else stop
        g_rebound = ret(daily, trough, stop)
        m_rebound = ret(hold, trough, stop)
        report.append(dict(start=day(start), end=day(end), first_warning=day(warn),
                           first_yellow=day(first(range(start, end+1), lambda i: daily[i]["cap"] == D(".5"))),
                           first_red=day(red), first_sell=day(reduction),
                           peak=day(peak), trough=day(trough), first_repair=day(repaired),
                           recovery=day(recovery), first_recovery_buy=day(buy),
                           recovery_buy_fee=sum((D(f["fee"]) for f in tickets(buy, 1)), ZERO) if buy else ZERO,
                           recovery_day_exposure=None if recovery is None else daily[recovery]["exposure"],
                           peak_to_sell_sessions=pre+1-peak, warning_to_g_sessions=None if warn is None else start-warn,
                           repair_to_recovery_sessions=None if repaired is None or recovery is None else recovery-repaired,
                           trough_to_buy_sessions=None if buy is None else buy-trough,
                           peak_to_pre_sell=ret(hold, peak, pre), trough_relative_to_peak=ret(hold, peak, trough),
                           loss_avoided=ret(daily, pre, trough)-ret(hold, pre, trough),
                           benchmark_rebound=m_rebound, g_rebound=g_rebound,
                           missed_rebound=m_rebound-g_rebound,
                           rebound_capture=None if m_rebound <= ZERO else g_rebound/m_rebound,
                           rebound_relative_log=((ONE+g_rebound)/(ONE+m_rebound)).ln(),
                           false_alarm=min(ret(hold, start-1, i) for i in range(start, end+1)) >= D("-.02")))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnostic", action="store_true")
    args = parser.parse_args()
    data = inputs()
    _, _, _, _, risks, _, _, broker = data
    cases = broker["modes"]["B_PHASE"]
    local = LOCAL / TASK
    local.mkdir(exist_ok=True)
    observations = {k: diagnostic(cases[k], cases[HOLD], risks)
                    for k in (MAIN, "quality/half2/10", "quality/exit2/10")}
    (local / "diagnosis.json").write_text(json.dumps(observations, indent=2, default=str), encoding="utf-8")
    print(f"Archived G episodes: {sum(map(len, observations.values()))}")


if __name__ == "__main__":
    main()
