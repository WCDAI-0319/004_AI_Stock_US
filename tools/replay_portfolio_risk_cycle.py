"""Replay the 004 portfolio-wide risk cycle with a frozen approved universe."""
import argparse
from collections import defaultdict
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile
from hashlib import sha256
import json
from statistics import mean, stdev

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_reduce_reentry import BASE_FIELDS, account_metrics, audit_daily, check_baseline
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, END, HISTORICAL, ROOT, START,
    bank_calendar, digest, fixed_calendar, last_execution_day, load_prices, make_policy, prices_and_context,
)
from tools.replay_idle_cash_carry import (
    expected_cash_rows, load_curve, overlay, performance as carry_performance,
)
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, replay, serialize

TASK = "us-approved-universe-portfolio-risk-cycle-20261119"
OUT = ROOT / "RESULTS" / TASK
LOCAL = ROOT / "DATA" / "local" / TASK
PREVIOUS = ROOT / "RESULTS" / "us-approved-universe-reduce-reentry-20261119" / "METRICS.json"
CARRY_PREVIOUS = ROOT / "RESULTS" / "us-approved-universe-idle-cash-carry-20261119" / "METRICS.json"
ARMS = {"75_IMMEDIATE": (D(".75"), 1), "50_IMMEDIATE": (D(".50"), 1),
        "75_CONFIRM": (D(".75"), 5), "50_CONFIRM": (D(".50"), 5)}
ZERO, ONE = D(0), D(1)
FIRST_TRAIN = date(2017, 1, 1)


def risk_path(signals, reduced, confirming_closes):
    stressed, streak = False, 0
    result = {}
    for day, good in signals.items():
        if not good:
            stressed, streak = True, 0
        else:
            streak += 1
            if streak >= confirming_closes:
                stressed = False
        result[day] = {"scale": reduced if stressed else ONE, "above": good, "streak": streak}
    return result


def market_signals():
    prices = load_prices(ARCHIVE, {"SPY": "20160101"})["SPY"]
    items = sorted(prices.items())
    closes = [bar.close for _, bar in items]
    signals, inputs = {}, {}
    for i, (raw_day, _) in enumerate(items):
        day = date.fromisoformat(raw_day)
        if day < FIRST_TRAIN:
            continue
        elapsed = closes[i - 200:i]
        if len(elapsed) != 200 or day > END:
            raise ValueError(f"incomplete or sealed SPY trend history: {day}")
        avg, previous = sum(elapsed, ZERO) / 200, elapsed[-1]
        signals[day] = previous >= avg
        inputs[day] = {"asof": items[i - 1][0], "spy_close": previous, "spy_ma200": avg}
    return signals, inputs


def make_scaled_policy(scale_on_day):
    budgets = {}

    def policy(day, info, previous, positions, review):
        nonlocal budgets
        if review:
            vol = info["inverse_vol"]
            total = sum(vol.values(), ZERO)
            budgets = {name: vol[name] / total for name in HISTORICAL}
        scale = scale_on_day(day)
        weights = {name: weight * scale for name, weight in budgets.items()}
        return tuple(weights), {}, weights, {"target_scale": scale}

    return policy


def worst_window(navs, horizon):
    days = list(navs)
    left, right = min(zip(days, days[horizon:]), key=lambda pair: navs[pair[1]] / navs[pair[0]])
    return {"start": left, "end": right, "return": navs[right] / navs[left] - ONE}


def reentry_audit(rows, states):
    index = {row["day"]: i for i, row in enumerate(rows)}
    episodes = []
    open_episode = None
    for i, row in enumerate(rows):
        day = row["day"]
        state = states[day]
        if state["scale"] != ONE:
            if open_episode is None:
                open_episode = {"reduction_day": day, "first_good_decision_day": None,
                                "restoration_decision_day": None, "first_buy_fill": None,
                                "good_days_aborted": 0}
                episodes.append(open_episode)
            if state["above"] and open_episode["first_good_decision_day"] is None:
                open_episode["first_good_decision_day"] = day
            if not state["above"] and i and states[rows[i - 1]["day"]]["streak"]:
                if open_episode["first_good_decision_day"] is not None:
                    open_episode["good_days_aborted"] += 1
            continue
        if open_episode is None:
            continue
        open_episode["restoration_decision_day"] = day
        first = open_episode["first_good_decision_day"] or day
        open_episode["first_good_decision_day"] = first
        open_episode["sessions_first_good_to_decision"] = i - index[first]
        open_episode["consecutive_confirmation_delay"] = min(state["streak"] - 1, i - index[first])
        for following in rows[i:]:
            if states[following["day"]]["scale"] != ONE:
                break
            if any(f["shares"] > 0 for f in following["executions"]):
                open_episode["first_buy_fill"] = following["day"]
                open_episode["sessions_decision_to_first_buy"] = index[following["day"]] - i
                break
        open_episode = None
    return episodes


def path_statistics(navs):
    marks = [CAPITAL, *navs.values()]
    changes = [float(b / a - ONE) for a, b in zip(marks, marks[1:])]
    return {"volatility": stdev(changes) * (252 ** .5),
            "worst_5": worst_window(navs, 5), "worst_20": worst_window(navs, 20)}


def compare(accounts):
    comparisons = {}
    for variant in ("zero", "net"):
        def delta(left, right):
            a, b = accounts[left], accounts[right]
            return {
                "cagr": a[variant]["cagr"] - b[variant]["cagr"], "mdd": a[variant]["mdd"] - b[variant]["mdd"],
                "average_exposure": a["stock"]["avg_exposure"] - b["stock"]["avg_exposure"],
                "turnover": a["stock"]["yearly_two_way_turnover"] - b["stock"]["yearly_two_way_turnover"],
            }

        effect = {f"{name}_VS_{ref}": delta(name, ref) for name in ARMS for ref in
                  ("VOL_SIZING", "EQUAL_MONTHLY", f"TRAIN_{name}", f"EXPOST_{name}")}
        effect["DEEPER_CUT_IMMEDIATE"] = delta("50_IMMEDIATE", "75_IMMEDIATE")
        effect["DEEPER_CUT_CONFIRM"] = delta("50_CONFIRM", "75_CONFIRM")
        effect["CONFIRM_75"] = delta("75_CONFIRM", "75_IMMEDIATE")
        effect["CONFIRM_50"] = delta("50_CONFIRM", "50_IMMEDIATE")
        effect["DEPTH_X_CONFIRMATION"] = {
            key: effect["CONFIRM_50"][key] - effect["CONFIRM_75"][key] for key in effect["CONFIRM_50"]
        }
        comparisons[variant] = effect
    return comparisons


def common_events(earlier, series):
    events = []
    days = list(series["zero"]["VOL_SIZING"])
    positions = {day: i for i, day in enumerate(days)}
    for event in earlier:
        if event["status"] != "COMPLETE":
            events.append({"start": event["start"], "status": event["status"]})
            continue
        start, low, end = map(date.fromisoformat, (event["start"], event["trough"], event["end"]))
        prior = days[positions[start] - 1]
        results = {
            variant: {name: {"selloff": nav[low] / nav[prior] - ONE,
                             "rebound": nav[end] / nav[low] - ONE,
                             "whole_event": nav[end] / nav[prior] - ONE}
                      for name, nav in items.items()} for variant, items in series.items()
        }
        events.append({"start": start, "pre_trigger_close": prior, "trough": low, "end": end, "results": results})
    return events


def checked_json(path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return json.loads(data), sha256(data).hexdigest()


def run():
    if digest(ARCHIVE) != ARCHIVE_SHA256:
        raise ValueError("approved price archive digest changed")
    prior, prior_sha = checked_json(PREVIOUS)
    carry_prior, carry_sha = checked_json(CARRY_PREVIOUS)
    if prior["holdout_2026_opened"] or carry_prior["holdout_2026_opened"]:
        raise ValueError("sealed input cannot be used")
    hashes = {name: digest(BROKER / name) for name in prior["bank_calendar_sha256"]}
    if hashes != prior["bank_calendar_sha256"]:
        raise ValueError("approved bank calendar digest changed")
    curve = load_curve()
    sessions, panel, context = prices_and_context()
    signals, source_marks = market_signals()
    if any(source_marks[day]["spy_close"] != info["marks"]["SPY"]
           or source_marks[day]["asof"] != sessions[info["i"] - 1].strftime("%Y%m%d")
           for day, info in context.items()):
        raise ValueError("trend and fill calendars use different prior market data")
    states = {name: risk_path(signals, depth, confirmation) for name, (depth, confirmation) in ARMS.items()}
    trained = {name: mean(item["scale"] for day, item in values.items() if day < START)
               for name, values in states.items()}
    bank = bank_calendar(BROKER)
    settlement_end = last_execution_day(sessions, bank)
    args = (sessions, panel, bank, {}, {min(context): {}}, HISTORICAL, context, {}, settlement_end)
    monthly = fixed_calendar(tuple(context), "month")
    LOCAL.mkdir(parents=True, exist_ok=True)
    output = {"prior_metrics_sha256": prior_sha, "carry_metrics_sha256": carry_sha, "archive_sha256": ARCHIVE_SHA256,
              "bank_calendar_hashes": hashes, "rate_source_sha256": carry_prior["rate_table_sha256_lf"],
              "first_session": min(context), "last_session": max(context), "last_execution_day": settlement_end,
              "training_days": sum(day < START for day in signals), "training_start": min(signals),
              "training_end": max(day for day in signals if day < START),
              "trained_target_scales": trained, "holdout_2026_opened": False, "accounts": {}}
    for cost in COSTS:
        accounts, audit, paths, episodes = {}, {}, defaultdict(dict), {}
        file = LOCAL / f"DAILY_{cost}.jsonl.gz"
        with file.open("wb") as handle, GzipFile(filename="", mode="wb", fileobj=handle,
                                                compresslevel=5, mtime=0) as saved:
            def save(name, kind, data):
                saved.write(serialize({"account": name, "record_type": kind, **data}))

            def evaluate(name, policy):
                benchmark = name in BENCHMARKS
                rows = replay(name if benchmark else "prototype", SCENARIOS[cost], *args,
                              policy=policy, rebalance_calendar=monthly)
                stock = account_metrics(rows)
                audit[name] = audit_daily(rows, panel, context, (name,) if benchmark else HISTORICAL)
                if name in prior["accounts"][cost]:
                    expected = prior["accounts"][cost][name]
                    check_baseline(name, stock, {k: expected[k] for k in (*BASE_FIELDS, "annual_returns")})
                traces = {"zero": [{"day": row["day"], "nav": row["nav"]} for row in rows]}
                result = {"stock": stock}
                if not benchmark:
                    carry_rows, proof = expected_cash_rows([json.loads(serialize(r)) for r in rows], stock)
                    traces, annual_cash = overlay(carry_rows, curve, lambda _: None)
                    values = carry_performance(traces, stock, annual_cash)
                    result.update({key: values[key] for key in ("zero", "net")})
                    audit[name]["carry_cash_bridge"] = proof
                    if name == "VOL_SIZING":
                        prev = carry_prior["costs"][cost]["accounts"][name]["net"]
                        if any(values["net"][k] != D(prev[k]) for k in ("cagr", "mdd", "end_nav", "interest")):
                            raise ValueError("carry baseline does not match predecessor")
                else:
                    for label in ("zero", "net"):
                        traces[label] = traces["zero"]
                        result[label] = {k: stock[k] for k in ("cagr", "mdd", "end_nav")}
                result["risk"] = {}
                for label in ("zero", "net"):
                    navs = {r["day"]: r["nav"] for r in traces[label]}
                    paths[label][name] = navs
                    result["risk"][label] = path_statistics(navs)
                    for y in range(START.year, END.year + 1):
                        closing = max(day for day in navs if day.year == y)
                        opening = max((day for day in navs if day.year < y), default=None)
                        result.setdefault("annual_pnl", {}).setdefault(label, {})[y] = (
                            navs[closing] - (navs[opening] if opening else CAPITAL)
                        )
                if name in ARMS:
                    episodes[name] = reentry_audit(rows, states[name])
                for row in rows:
                    day = row["day"]
                    save(name, "EQUITY", {"net_nav": paths["net"][name][day], "signal_inputs": source_marks[day],
                                          "trigger": states[name][day] if name in ARMS else None, **row})
                accounts[name] = result
                print(cost, name, f"{result['net']['cagr']:.3%}", f"{result['net']['mdd']:.3%}",
                      f"{stock['avg_exposure']:.3%}", flush=True)

            evaluate("VOL_SIZING", make_policy(True, False))
            evaluate("EQUAL_MONTHLY", make_policy(False, False))
            for b in BENCHMARKS:
                evaluate(b, None)
            for name, path in states.items():
                evaluate(name, make_scaled_policy(lambda day: path[day]["scale"]))
                evaluate(f"TRAIN_{name}", make_scaled_policy(lambda day: trained[name]))
                actual = accounts[name]["stock"]["avg_exposure"]
                evaluate(f"EXPOST_{name}", make_scaled_policy(lambda day: actual))
                accounts[f"TRAIN_{name}"]["static_scale"] = trained[name]
                accounts[f"EXPOST_{name}"]["static_scale"] = actual
        main_windows = {key: accounts["VOL_SIZING"]["risk"]["net"][key] for key in ("worst_5", "worst_20")}
        matched_worst = {key: {name: nav[w["end"]] / nav[w["start"]] - ONE
                               for name, nav in paths["net"].items()} for key, w in main_windows.items()}
        output["accounts"][cost] = {
            "comparisons": compare(accounts), "arms": accounts, "audit": audit, "reentry": episodes,
            "nonoverlap_selloffs": common_events(prior["selloff_events"][cost], paths),
            "same_date_worst_windows": {"windows": main_windows, "returns": matched_worst},
            "ledger": {"file": file.name, "sha256": digest(file), "market_rows": len(context) * len(accounts)},
        }
    (LOCAL / "METRICS.json").write_bytes(serialize(output))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--turn-id")
    group.add_argument("--reproduce-closed", action="store_true")
    args = parser.parse_args()
    if args.turn_id:
        (OUT / "NATIVE_START.json").write_bytes(serialize(verify_dispatch(OUT / "STATE.md", args.turn_id)))
    elif not str(fields(OUT / "STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed research required for reproduction")
    run()
    if args.turn_id:
        (OUT / "NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT / "STATE.md", args.turn_id)))


if __name__ == "__main__":
    main()
