"""Replay the preregistered I-only semiconductor policy event comparison."""
import argparse
from bisect import bisect_right
from datetime import date, datetime
from decimal import Decimal as D
import json
from pathlib import Path
from statistics import correlation

from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT, build_panel, load_prices
from tools.replay_fubon_buying_power import BrokerExecution, bank_calendar, plain
from tools.replay_g_etf_priority import RESULT as PRIOR_RESULT, WORK as PRIOR_WORK
from tools.replay_g_etf_priority import pair_attribution, settlement_audit, target_weights, verified_json
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, quarter_inputs, replay
from tools.replay_gim_timing import ARCHIVE, BROKER
from tools.replay_v3_batch import encode, summary, validate_sessions

TASK = "us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109"
RESULT = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
CASES = ("A", "B", "C", "U", "P", "QQQ", "SPY")
SYMBOLS = ("QQQ", "SPY", "XLK", "XLI", "XLU")
LIGHT = D(".05")
STRONG = D(".10")


def event_windows(sessions, events, *, delay=0):
    """Return start-inclusive, end-exclusive windows keyed by event identity."""
    if sessions[-1].year > 2025 or any(day.year > 2025 for _, _, day in events):
        raise ValueError("2026 is sealed")
    result = {}
    for event, action, day in sorted(events, key=lambda row: row[2]):
        start = bisect_right(sessions, day) + delay
        if action == "TRIGGER" and event not in result:
            end = start + 20
            if end >= len(sessions):
                raise ValueError("Event needs a complete study window and restoration session")
            result[event] = (start, end)
        elif action == "CLOSE" and event in result:
            opened, expiry = result[event]
            result[event] = (opened, min(expiry, start))
    return result


def placebo_windows(actual):
    result, skipped = {}, []
    for event, (start, _) in actual.items():
        first = start - 63
        end = first + 20
        if first < 0:
            raise ValueError("No 63-session pre-event placebo history")
        if any(first < stop and begin < end for begin, stop in actual.values()):
            skipped.append(event)
        else:
            result[event] = (first, end)
    return result, skipped


def sleeve_weights(target, cut):
    half = cut / 2
    return {**target, "XLK": target["XLK"] - cut,
            "XLI": target["XLI"] + half, "XLU": target["XLU"] + half}


def active_sessions(sessions, windows):
    return {sessions[i] for start, end in windows.values() for i in range(start, end)}


def events_and_clocks(sessions, sources):
    rows = sources["events"]
    events = [(r["id"], r["action"], date.fromisoformat(r["published_et"])) for r in rows]
    for row, (_, _, day) in zip(rows, events, strict=True):
        if str(sessions[bisect_right(sessions, day)]) != row["expected_session"]:
            raise ValueError(f"Clock differs from event evidence for {row['id']}")
    actual = event_windows(sessions, events)
    placebo, skipped = placebo_windows(actual)
    delayed = event_windows(sessions, events, delay=1)
    return actual, placebo, skipped, delayed


def prepare(sources):
    prior = verified_json(PRIOR_RESULT / "SOURCES.json", sources["archived_sources_sha256"])
    if digest(ARCHIVE) != sources["archive_sha256"] or prior["signal"]["archive_sha256"] != sources["archive_sha256"]:
        raise ValueError("Frozen ETF price archive changed")
    for name, expected in sources["bank_calendar_sha256"].items():
        if digest(BROKER / name) != expected:
            raise ValueError(f"Frozen bank calendar changed: {name}")
    starts = dict.fromkeys(SYMBOLS, "20160104")
    days, panel = build_panel(load_prices(ARCHIVE, starts), starts)
    sessions = tuple(datetime.strptime(day, "%Y%m%d").date() for day in days)
    validate_sessions(sessions)
    return sessions, panel, bank_calendar(BROKER)


def window_receipts(sessions, windows):
    return {event: dict(entry=sessions[start], previous_session=sessions[start-1], last_active=sessions[end-1],
                        restoration=sessions[end], active_sessions=end-start)
            for event, (start, end) in windows.items()}


def compare_windows(sessions, windows, wallets, offset):
    result = {}
    names = ("A", "B", "C", "U", "P")
    for event, (start, end) in windows.items():
        each = {}
        for name in names:
            case = wallets[f"10/{name}"]
            daily = case["daily"]
            nav = lambda i: daily[i-offset]["nav"]
            base = nav(start-1)
            at_expiry = nav(end-1)
            trough = min(nav(i) for i in range(start, end))
            end_20 = min(end+19, len(sessions)-1)
            orders = [row for row in case["orders"] if sessions[start] <= row["day"] <= sessions[end]]
            each[name] = dict(window_return=at_expiry/base-ONE, window_trough_return=trough/base-ONE,
                              restoration_20_session_return=nav(end_20)/at_expiry-ONE,
                              trough_through_restoration_20_return=nav(end_20)/trough-ONE,
                              fills=[dict(day=row["day"], units={f["ticker"]: f["units"] for f in row["fills"]},
                                          skipped=row["skipped"]) for row in orders])
        for name in names[1:]:
            each[name]["window_delta_vs_A"] = each[name]["window_return"] - each["A"]["window_return"]
            each[name]["restoration_20_delta_vs_A"] = (
                each[name]["restoration_20_session_return"] - each["A"]["restoration_20_session_return"])
        result[event] = dict(post_window_last=sessions[end_20], cases=each)
    return result


def longest_underwater(daily):
    peak = CAPITAL
    peak_i = -1
    best = {"sessions": 0}
    for i, row in enumerate(daily):
        recovered = row["nav"] >= peak
        if recovered or i == len(daily)-1:
            if i-peak_i > 1 and i-peak_i > best["sessions"]:
                best = dict(sessions=i-peak_i, from_day=daily[max(0, peak_i)]["day"],
                            through_day=row["day"], recovered=recovered)
            if recovered:
                peak, peak_i = row["nav"], i
    return best


def run(sessions, panel, bank, sources, clocks):
    actual, placebo, skipped, delayed = clocks
    normal_days = active_sessions(sessions, actual)
    placebo_days = active_sessions(sessions, placebo)
    delayed_days = active_sessions(sessions, delayed)
    index = {day: i for i, day in enumerate(sessions)}
    offset = bisect_right(sessions, date(2016, 12, 31))
    path = dict.fromkeys(sessions[offset:], (ONE, False))
    quarters = quarter_inputs(sessions, {})
    old = verified_json(PRIOR_WORK / "seed17/LEDGERS.json", sources["archived_ledger_sha256"])
    verified_json(PRIOR_RESULT / "METRICS.json", sources["archived_metrics_sha256"])
    wallets = {}

    def account(name, bps):
        benchmark = name in ("QQQ", "SPY")
        trade_days = placebo_days if name == "P" else delayed_days if name.endswith("_lag") else normal_days
        cut = STRONG if name.startswith("C") else LIGHT
        schedule = None
        if name in ("B", "C", "U", "P", "B_lag", "C_lag"):
            def schedule(day, weights):
                return sleeve_weights(weights, cut) if name == "U" or day in trade_days else weights
        case = replay(sessions, panel, quarters, {}, path, name if benchmark else "sector", bps, False,
                      execution=BrokerExecution(sessions, bank, "B_PHASE"),
                      weight_builder=None if benchmark else lambda *_: target_weights("QQQ", "A", ONE),
                      weight_schedule=schedule)
        if name in ("B", "C", "P", "B_lag", "C_lag"):
            deferred_core = False
            for order in case["orders"]:
                if "QQQ" in order["target"]:
                    if order["day"] not in quarters and not deferred_core:
                        raise ValueError(f"New off-quarter QQQ target in {name} on {order['day']}")
                    if order["target"]["QQQ"] != D(".70"):
                        raise ValueError("Event changed the 70% core target")
                    deferred_core = order["skipped"].get("QQQ") == "INSUFFICIENT_SETTLED_CASH"
        return case

    for bps in (0, 10, 25):
        for name in CASES:
            wallets[f"{bps}/{name}"] = account(name, bps)
        if plain(wallets[f"{bps}/A"]) != old[f"QQQ/{bps}/A"]:
            raise ValueError(f"Archived A ledger parity failed at {bps} bps")
    for name in ("QQQ", "SPY"):
        if plain(wallets[f"10/{name}"]) != old[f"{name}/10/benchmark"]:
            raise ValueError(f"Archived {name} ledger parity failed")
    for name in ("B_lag", "C_lag"):
        wallets[f"10/{name}"] = account(name, 10)

    metrics = {}
    for key, case in wallets.items():
        bps, _ = key.split("/")
        stats = summary(case, wallets[f"{bps}/SPY"]["daily"], wallets[f"{bps}/A"]["daily"], panel, index)
        stats["settlement_lag_fill_counts"] = settlement_audit(case, sessions, index)
        stats["longest_underwater"] = longest_underwater(case["daily"])
        metrics[key] = stats
    pairs = {}
    transitions = {sessions[i] for start, end in (*actual.values(), *placebo.values()) for i in (start, end)}
    for bps in (0, 10, 25):
        for left in ("B", "C"):
            for right in ("A", "U", "P"):
                a, b = wallets[f"{bps}/{left}"], wallets[f"{bps}/{right}"]
                key = f"{bps}/{left}_vs_{right}"
                pairs[key] = pair_attribution(a, b, "QQQ", panel, index, transitions)
                pairs[key]["annual_return_delta"] = {
                    y: metrics[f"{bps}/{left}"]["annual"][y]["return"] - stats["return"]
                    for y, stats in metrics[f"{bps}/{right}"]["annual"].items()}
    lag = {}
    for name in ("B", "C"):
        base, alternative = metrics[f"10/{name}"], metrics[f"10/{name}_lag"]
        lag[name] = dict(final_nav_delta=alternative["final_nav"]-base["final_nav"],
                         cagr_delta=alternative["full"]["cagr"]-base["full"]["cagr"])
    returns = {s: [float(panel[s][i].close/panel[s][i-1].close-ONE) for i in range(offset, len(sessions))]
               for s in SYMBOLS}
    result = dict(classification="EXPLORATORY_PROXY", holdout="2026_SEALED", study_sessions=len(path),
                  accounts=metrics, pair_attribution=pairs, event_windows=window_receipts(sessions, actual),
                  placebo_windows=window_receipts(sessions, placebo), placebo_overlap_unknown=skipped,
                  delayed_windows=window_receipts(sessions, delayed), delayed_by_one_session=lag,
                  event_window_performance=compare_windows(sessions, actual, wallets, offset),
                  matched_archive_ledgers=["A at 0/10/25 bps", "QQQ/SPY at 10 bps"],
                  calendar_years_without_active_i=[y for y in range(2017, 2026) if not any(d.year == y for d in normal_days)],
                  qqq_xlk_daily_close_return_correlation=correlation(returns["QQQ"], returns["XLK"]))
    return result, wallets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--freeze-clock", action="store_true")
    action.add_argument("--output", type=Path)
    args = parser.parse_args()
    sources = json.loads((RESULT / "SOURCES.json").read_bytes())
    sessions, panel, bank = prepare(sources)
    clocks = events_and_clocks(sessions, sources)
    actual, placebo, skipped, delayed = clocks
    receipt = plain(dict(actual=window_receipts(sessions, actual), placebo=window_receipts(sessions, placebo),
                         skipped=skipped, delayed=window_receipts(sessions, delayed)))
    if args.freeze_clock:
        print(encode(receipt).decode(), end="")
        return
    if receipt != sources["clock"]:
        raise ValueError("Clock differs from pre-replay fingerprint")
    output = args.output.resolve()
    if output == WORK.resolve() or not output.is_relative_to(WORK.resolve()):
        parser.error("output must be under this task's ignored DATA/local directory")
    results, wallets = run(sessions, panel, bank, sources, clocks)
    output.mkdir(parents=True, exist_ok=True)
    ledger_path = output / "LEDGERS.json"
    ledger_path.write_bytes(encode(wallets))
    results["local_ledger_sha256"] = digest(ledger_path)
    (output / "METRICS.json").write_bytes(encode(results))
    print(f"{len(wallets)} accounts x {results['study_sessions']} sessions")


if __name__ == "__main__":
    main()
