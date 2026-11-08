"""Replay the preregistered ETF sleeve priorities under a frozen G path."""
import argparse
from bisect import bisect_left
from collections import Counter
from datetime import date, datetime
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
from statistics import correlation

from CODE.cash_ledger import settlement_date
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT, build_panel, load_prices
from tools.replay_fubon_buying_power import BrokerExecution, bank_calendar, plain
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import BREADTH, ONE, ZERO, quarter_inputs, replay, risk_inputs
from tools.replay_gim_timing import ARCHIVE, BROKER
from tools.replay_v3_batch import encode, shallow_path, summary, validate_sessions

RESULT = ROOT / "RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109"
WORK = LOCAL / RESULT.name
PREVIOUS = "us-v3-goal-driven-batch-research-20261109"
SATELLITES = ("XLK", "XLI", "XLU")
MODES = ("A", "B", "C", "D")
CORE = D(".70")


def target_weights(core, mode, cap):
    if core not in {"SPY", "QQQ"} or mode not in MODES or cap not in {ONE, D(".875"), D(".75")}:
        raise ValueError("Allocation outside frozen design")
    if mode == "A" and cap != ONE:
        raise ValueError("No-G control always has a 100% cap")
    if mode in {"A", "B"}:
        core_weight = CORE
    elif mode == "C":
        core_weight = CORE * cap
    else:
        core_weight = cap - D(".30")
    sat_total = cap - core_weight
    each = sat_total / 3
    weights = {core: core_weight, SATELLITES[0]: each, SATELLITES[1]: each}
    weights[SATELLITES[2]] = cap - sum(weights.values())
    return weights


def difference_by_leg(left, right, returns, benchmark):
    difference = {t: left.get(t, ZERO) - right.get(t, ZERO) for t in returns}
    total = sum(difference.values()) * benchmark
    composition = sum(weight * (returns[t] - benchmark) for t, weight in difference.items())
    return total, composition


def log_components(net_a, net_b, components):
    if net_a == net_b:
        scale = ONE / (ONE + net_a)
    else:
        scale = (((ONE + net_a)/(ONE + net_b)).ln()) / (net_a - net_b)
    return tuple(value * scale for value in components)


def verified_json(path, sha):
    if digest(path) != sha:
        raise ValueError(f"Frozen input changed: {path.name}")
    return json.loads(path.read_bytes())


def prepare():
    parent = ROOT / "RESULTS" / PREVIOUS
    prior = json.loads((parent / "SOURCES.json").read_bytes())
    if digest(ARCHIVE) != prior["archive_input_sha256"][ARCHIVE.name]:
        raise ValueError("ETF price archive hash mismatch")
    original = verified_json(parent / "METRICS.json", prior["metrics_sha256"])
    old = verified_json(LOCAL / PREVIOUS / "seed17/LEDGERS.json", prior["local_ledgers_sha256"])
    starts = dict.fromkeys(sorted({"QQQ", "SPY", *BREADTH}), "20160104")
    days, panel = build_panel(load_prices(ARCHIVE, starts), starts)
    sessions = tuple(datetime.strptime(x, "%Y%m%d").date() for x in days)
    validate_sessions(sessions)
    # The frozen shallow path consumes only the breadth legs of risk_inputs.
    risks = risk_inputs(sessions, panel, {}, {}, {})
    signal = shallow_path(sessions, panel["SPY"], risks)
    study_days = tuple(day for day in sessions if day.year >= 2017)
    prior_g = old["nine/10/quality/shallow"]["daily"]
    if [(str(day), str(signal[day][0]), signal[day][1]) for day in study_days] != [
        (row["day"], row["cap"], row["unknown"]) for row in prior_g
    ]:
        raise ValueError("Frozen shallow G path does not match archived daily cap and state")
    clock = {day: signal[day] for day in study_days}
    changes = []
    last = None
    for day, (cap, _) in clock.items():
        if cap != last:
            i = bisect_left(sessions, day)
            changes.append({"execution_session": day, "previous_completed_session": sessions[i-1], "cap": cap})
            last = cap
    bank_receipt = json.loads((ROOT / "RESULTS" / BROKER.name / "SOURCES.json").read_bytes())["broker_inputs"]
    calendar_sha = {}
    for year in range(2017, 2026):
        name = f"tw-{year}.csv"
        actual = digest(BROKER / name)
        if actual != bank_receipt[name]["sha256"]:
            raise ValueError(f"Bank calendar changed: {year}")
        calendar_sha[name] = actual
    frozen = {
        "path_sha256": hashlib.sha256(encode({str(day): value for day, value in clock.items()})).hexdigest(),
        "sessions": len(clock), "cap_days": dict(Counter(str(cap.normalize()) for cap, _ in clock.values())),
        "changes": changes, "unknown_days": sum(unknown for _, unknown in clock.values()),
        "archive_sha256": prior["archive_input_sha256"][ARCHIVE.name],
        "prior_v3_metrics_sha256": prior["metrics_sha256"],
        "prior_v3_ledgers_sha256": prior["local_ledgers_sha256"],
        "bank_calendar_sha256": calendar_sha,
    }
    return sessions, panel, clock, bank_calendar(BROKER), frozen, old, original


def settlement_audit(case, sessions, index):
    buckets = Counter()
    for order in case["orders"]:
        day = order["day"]
        for fill in order["fills"]:
            due = settlement_date(day, sessions)
            if fill["settlement"] != due:
                raise ValueError("Settlement clock changed")
            lag = index[due] - index[day]
            buckets[f"T+{lag}"] += 1
    return dict(buckets)


def daily_risk(case, core, panel, index, clock, mode):
    daily = case["daily"]
    symbols = sorted({core, *SATELLITES})
    daily_weights = []
    for row in daily:
        if row["available"] < ZERO or any(q < 0 for q in row["positions"].values()):
            raise ValueError("Negative available cash or short position")
        i = index[row["day"]]
        w = {s: row["positions"].get(s, 0) * panel[s][i].close / row["nav"] for s in symbols}
        if abs(sum(w.values()) - row["exposure"]) > D("1e-24"):
            raise ValueError("Daily exposure does not reconcile")
        daily_weights.append(w)
    result = {
        "mean_realized_weight_by_ticker": {s: sum(w[s] for w in daily_weights) / len(daily) for s in symbols},
        "peak_realized_weight_by_ticker": {s: max(w[s] for w in daily_weights) for s in symbols},
        "average_available_cash": sum(row["available"] for row in daily) / len(daily),
    }
    if mode in MODES:
        expected = [(ONE, False) if mode == "A" else clock[row["day"]] for row in daily]
        if [(row["cap"], row["unknown"]) for row in daily] != expected:
            raise ValueError("Paired account lost its common G dates or caps")
        errors = [row["exposure"]-cap for row, (cap, _) in zip(daily, expected, strict=True)]
        result["exposure_vs_daily_cap"] = {
            "mean_signed": sum(errors)/len(errors),
            "mean_absolute": sum(map(abs, errors))/len(errors),
            "max_absolute": max(map(abs, errors)),
            "above_cap_days": sum(e > ZERO for e in errors),
            "absolute_gap_over_one_pp_days": sum(abs(e) > D(".01") for e in errors),
        }
    return result


def pair_attribution(a, b, core, panel, index, transitions):
    left, right = a["daily"], b["daily"]
    totals = [ZERO, ZERO, ZERO]
    days = Counter()
    gaps = []
    for i, (ar, br) in enumerate(zip(left, right, strict=True)):
        day = ar["day"]
        if day != br["day"] or ar["cap"] != br["cap"]:
            raise ValueError("Paired cap path mismatch")
        gaps.append(abs(ar["exposure"] - br["exposure"]))
        days["over_1pp"] += gaps[-1] > D(".01")
        days["over_1pp_on_signal_change"] += gaps[-1] > D(".01") and day in transitions
        at = index[day]
        ap, bp = (left[i-1], right[i-1]) if i else ({"nav": CAPITAL, "positions": {}},) * 2
        symbols = sorted({core, *SATELLITES})
        close_before = {s: panel[s][at-1].close for s in symbols}
        opens = {s: panel[s][at].opening for s in symbols}
        closes = {s: panel[s][at].close for s in symbols}
        exposure = composition = ZERO
        for x, y, start, end in ((ap, bp, close_before, opens), (ar, br, opens, closes)):
            wa = {s: x["positions"].get(s, 0) * start[s] / ap["nav"] for s in symbols}
            wb = {s: y["positions"].get(s, 0) * start[s] / bp["nav"] for s in symbols}
            returns = {s: end[s]/start[s]-ONE for s in symbols}
            e, c = difference_by_leg(wa, wb, returns, returns[core])
            exposure += e
            composition += c
        ra, rb = ar["nav"]/ap["nav"]-ONE, br["nav"]/bp["nav"]-ONE
        residual = ra-rb-exposure-composition
        for k, value in enumerate(log_components(ra, rb, (exposure, composition, residual))):
            totals[k] += value
    actual = (left[-1]["nav"]/right[-1]["nav"]).ln()
    if abs(actual - sum(totals)) > D("1e-23"):
        raise ValueError("Paired log attribution does not close")
    return {"terminal_nav_difference_usd": left[-1]["nav"]-right[-1]["nav"],
            "log_wealth_delta": actual, "log_exposure_difference_at_core_return": totals[0],
            "log_sleeve_composition_difference": totals[1], "log_execution_cost_residual": totals[2],
            "mean_absolute_close_exposure_gap": sum(gaps)/len(gaps), "max_absolute_close_exposure_gap": max(gaps),
            "gap_over_one_pp_days": days["over_1pp"], "gap_over_one_pp_on_signal_change_days": days["over_1pp_on_signal_change"]}


def run(data):
    sessions, panel, path, bank, frozen, old, original = data
    index = {day: i for i, day in enumerate(sessions)}
    quarters = quarter_inputs(sessions, {})
    no_g = dict.fromkeys(path, (ONE, False))
    transitions = {row["execution_session"] for row in frozen["changes"]}
    wallets, results = {}, {}

    def run_case(core, mode, bps):
        variant = core if mode == "benchmark" else "sector"
        signal = no_g if mode in ("benchmark", "A") else path
        exec_model = BrokerExecution(sessions, bank, "B_PHASE")
        book = replay(
            sessions, panel, quarters, {}, signal, variant, bps, False, execution=exec_model,
            weight_builder=None if mode == "benchmark" else lambda *_: target_weights(core, "A", ONE),
            cap_allocator=None if mode == "benchmark" else lambda _, cap: target_weights(core, mode, cap),
        )
        wallets[f"{core}/{bps}/{mode}"] = book
        return book

    ref = run_case("SPY", "benchmark", 10)["daily"]
    run_case("QQQ", "benchmark", 10)
    for symbol in ("SPY", "QQQ"):
        key = f"{symbol}/10/benchmark"
        archive_key = f"benchmark/10/{symbol}"
        expected = old[archive_key]
        if plain(wallets[key]) != expected:
            raise ValueError(f"Archived {symbol} benchmark ledger did not reproduce")
        if str(original["matched_cases"][archive_key]["final_nav"]) != str(wallets[key]["daily"][-1]["nav"]):
            raise ValueError(f"Archived {symbol} benchmark NAV did not reproduce")
    for core in ("QQQ", "SPY"):
        for bps in (0, 10, 25):
            for mode in MODES:
                run_case(core, mode, bps)
    pairs = {}
    for key, book in wallets.items():
        core, bps, mode = key.split("/")
        control = book if mode == "benchmark" else wallets[f"{core}/{bps}/A"]
        stats = summary(book, ref, control["daily"], panel, index)
        stats["settlement_lag_fill_counts"] = settlement_audit(book, sessions, index)
        stats.update(daily_risk(book, core, panel, index, path, mode))
        results[key] = stats
        if mode in {"C", "D"}:
            pairs[f"{core}/{bps}/B_vs_{mode}"] = pair_attribution(wallets[f"{core}/{bps}/B"], book, core, panel, index, transitions)
    closes = {s: [bar.close for bar in panel[s]] for s in ("QQQ", "SPY", *SATELLITES)}
    returns = {s: [float(values[index[day]]/values[index[day]-1]-ONE) for day in path]
               for s, values in closes.items()}
    risk = {f"{core}/{s}": correlation(returns[core], returns[s])
            for core in ("QQQ", "SPY") for s in SATELLITES}
    return {"classification": "EXPLORATORY_PROXY", "formal_sip_gate": "NOT_PASSED", "holdout": "2026_SEALED",
            "start": date(2017, 1, 3), "end": date(2025, 12, 31), "accounts": results, "pair_attribution": pairs,
            "signal": frozen, "correlation_daily_close_returns": risk}, wallets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--freeze-path", action="store_true")
    mode.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = prepare()
    if args.freeze_path:
        print(encode(data[4]).decode(), end="")
        return
    output = args.output.resolve()
    if output == WORK.resolve() or not output.is_relative_to(WORK.resolve()):
        parser.error("output must be a subdirectory of this task's ignored DATA/local directory")
    frozen = json.loads((RESULT / "SOURCES.json").read_bytes())["signal"]
    if frozen != plain(data[4]):
        raise ValueError("Reconstructed signal differs from the pre-replay published fingerprint")
    result, ledgers = run(data)
    raw = encode(ledgers)
    result["local_ledger_sha256"] = hashlib.sha256(raw).hexdigest()
    output.mkdir(parents=True, exist_ok=True)
    (output / "LEDGERS.json").write_bytes(raw)
    (output / "METRICS.json").write_bytes(encode(result))
    print(f"{len(result['accounts'])} accounts, {result['signal']['sessions']} sessions")


if __name__ == "__main__":
    main()
