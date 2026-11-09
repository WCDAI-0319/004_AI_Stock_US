"""Run the registered 004 G volatility confirmation comparison on frozen inputs."""

import argparse
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path

from CODE.cash_ledger import public_fee, section31_rate, settlement_date
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, ROOT
from tools.replay_fubon_buying_power import BrokerExecution, plain
from tools.replay_frontier_robustness import (
    BASE, PRESSURE, C2_RESULT, C2_WORK, RESULT as C3_RESULT, WORK as C3_WORK,
)
from tools.replay_g_etf_priority import log_components, prepare, settlement_audit, target_weights, verified_json
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import ONE, ZERO, quarter_inputs, replay
from tools.replay_i_policy_overlap import longest_underwater
from tools.replay_joint_extrema import drawdown
from tools.replay_quality_chip_budget import common_drawdowns
from tools.replay_v3_batch import encode, summary

TASK = "us-c1-g-downside-volatility-gate-20261109"
RESULT = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
ARMS = ("A0", "A1", "V", "D", "QQQ", "SPY")
ASSETS = ("QQQ", "XLK", "XLI", "XLU", "SPY")
COSTS = {BASE: (25, 10), "25c_0s": (25, 0), "25c_25s": (25, 25), PRESSURE: (50, 10)}
PANEL_SHA = "cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8"


def rms_signals(sessions, closes):
    """Compare squared RMS values, which preserve the exact rank and strict inequality."""
    returns = [None] + [b / a - ONE if a and b and a > ZERO and b > ZERO else None
                        for a, b in zip(closes, closes[1:])]
    values = {"V": [], "D": []}
    for i in range(len(returns)):
        window = returns[max(0, i - 19):i + 1]
        if len(window) != 20 or None in window:
            for series in values.values():
                series.append(None)
            continue
        values["V"].append(sum(r * r for r in window) / 20)
        values["D"].append(sum(min(r, ZERO) ** 2 for r in window) / 20)
    signals = {}
    for i, day in enumerate(sessions):
        entries = {}
        for arm, series in values.items():
            history = series[max(0, i - 120):i]
            threshold = sorted(history)[71] if len(history) == 120 and None not in history else None
            entries[arm] = {"value_squared": series[i], "threshold_squared": threshold}
        signals[day] = entries
    return signals


def gate_path(original, signals, arm):
    cap = ONE
    path, evidence = {}, {}
    for day, (base, original_unknown) in original.items():
        observation = signals[day][arm]
        value, threshold = observation["value_squared"], observation["threshold_squared"]
        confirmed = None if value is None or threshold is None else value > threshold
        before = cap
        if base >= cap:
            cap = base
            action = "RESTORE" if cap > before else "NO_REDUCTION_REQUEST"
        elif confirmed is None or original_unknown:
            action = "SUPPRESSED_UNKNOWN"
        elif confirmed:
            cap = base
            action = "CONFIRMED_REDUCTION"
        else:
            action = "SUPPRESSED_AT_OR_BELOW"
        # Missing confirmation defers reductions only. Preserve the archived G execution block independently.
        path[day] = cap, original_unknown
        evidence[day] = {"old_cap": before, "base_cap": base, "cap": cap, "action": action,
                         "confirmation_above_threshold": confirmed, "signal_unknown": confirmed is None}
    return path, evidence


def restore(case):
    daily_keys = ("nav", "cap", "cash", "unsettled", "available", "exposure", "largest_direct", "largest_stock")
    daily = [{**r, "day": date.fromisoformat(r["day"]), **{k: D(r[k]) for k in daily_keys}} for r in case["daily"]]
    orders = [{**r, "day": date.fromisoformat(r["day"]), "fills": [
        {**f, "fee": D(f["fee"]), "price": D(f["price"]), "settlement": date.fromisoformat(f["settlement"])}
        for f in r["fills"]]} for r in case["orders"]]
    return {**case, "daily": daily, "orders": orders,
            **{k: D(case[k]) for k in ("fees", "commission", "section31", "slippage")}}


def preflight():
    sessions, full_panel, original, bank, frozen, _, _ = prepare()
    panel = {asset: full_panel[asset] for asset in ASSETS}
    c2 = json.loads((C2_RESULT / "SOURCES.json").read_bytes())
    c3 = json.loads((C3_RESULT / "SOURCES.json").read_bytes())
    if (frozen["archive_sha256"] != PANEL_SHA
            or frozen["path_sha256"] != c2["preflight"]["cap_path_sha256"]
            or frozen["path_sha256"] != c3["preflight"]["g_cap_path_sha256"]):
        raise ValueError("Archive or original G identity differs")
    c2_books = verified_json(C2_WORK / "seed17/LEDGERS.json", c2["local_ledgers_sha256"])
    c3_books = verified_json(C3_WORK / "seed17/LEDGERS.json", c3["local_ledgers_sha256"])
    c2_metrics = verified_json(C2_RESULT / "METRICS.json", c2["metrics_sha256"])["accounts"]
    c3_metrics = verified_json(C3_RESULT / "METRICS.json", c3["metrics_sha256"])["accounts"]
    books, stats = {}, {}
    for setting, (commission, slip) in COSTS.items():
        for arm in ("A0", "A1", "QQQ", "SPY"):
            c2_key, key = f"{slip}/{arm}", f"{setting}/{arm}"
            if commission == 50:
                if arm != "SPY":
                    books[key], stats[key] = restore(c3_books[key]), c3_metrics[key]
            else:
                books[key], stats[key] = restore(c2_books[c2_key]), c2_metrics[c2_key]
                if setting == BASE and arm != "SPY" and c2_books[c2_key] != c3_books[key]:
                    raise ValueError(f"Archived matched-cost book differs: {arm}")
    study = tuple(original)
    if (len(study) != 2262 or study[0] != date(2017, 1, 3) or study[-1] != date(2025, 12, 31)
            or not all(len(series) == len(sessions) and all(series) for series in panel.values())):
        raise ValueError("Frozen panel is not the expected complete research calendar")
    for key, book in books.items():
        if tuple(r["day"] for r in book["daily"]) != study:
            raise ValueError(f"Frozen ledger calendar differs: {key}")
        expected = original if key.endswith("/A1") else dict.fromkeys(study, (ONE, False))
        if any((r["cap"], r["unknown"]) != expected[r["day"]] for r in book["daily"]):
            raise ValueError(f"Frozen ledger cap differs: {key}")
    receipt = {"archive_sha256": PANEL_SHA, "original_g_sha256": frozen["path_sha256"],
               "bank_calendar_sha256": frozen["bank_calendar_sha256"], "known_original_g_unknown": frozen["unknown_days"],
               "c2_ledgers_sha256": c2["local_ledgers_sha256"], "c2_metrics_sha256": c2["metrics_sha256"],
               "c3_ledgers_sha256": c3["local_ledgers_sha256"], "c3_metrics_sha256": c3["metrics_sha256"],
               "matched_archived_controls": sorted(books), "warmup_first": sessions[0], "last_study_day": study[-1],
               "full_panel_sessions": len(sessions), "study_sessions": len(study), "assets": ASSETS,
               "signal_source": "Frozen SPY adjusted proxy; 20 sessions, 120 earlier observations, nearest rank 72, strict >.",
               "missing_rule": "No skipping missing prices or incomplete windows. Keep the prior cap for unconfirmed reductions.",
               "costs": COSTS, "extra_benchmark": "Same static SPY benchmark rerun only at 50 bps for a matched comparator."}
    return (sessions, panel, original, bank, books, stats), receipt


def daily_economics(case, panel, sessions, index, commission):
    orders = {r["day"]: r for r in case["orders"]}
    previous = {"nav": CAPITAL, "positions": {}}
    economics = {}
    for row in case["daily"]:
        day = row["day"]
        i = index[day]
        held = sum(q * (panel[s][i].close - panel[s][i-1].close) for s, q in previous["positions"].items())
        trade, fees, sec, slip, notional = ZERO, ZERO, ZERO, ZERO, ZERO
        fills = orders.get(day, {}).get("fills", [])
        for fill in fills:
            bar = panel[fill["ticker"]][i]
            qty = fill["units"]
            gross = abs(qty) * fill["price"]
            rate = section31_rate(settlement_date(day, sessions)) if qty < 0 else ZERO
            c, x = public_fee(gross, qty < 0, rate, commission_bps=commission)
            if c + x != fill["fee"]:
                raise ValueError("Fill fee does not reconcile")
            trade += qty * (bar.close - bar.opening)
            fees += c
            sec += x
            slip += abs(qty) * abs(fill["price"] - bar.opening)
            notional += gross
        nav_delta = row["nav"] - previous["nav"]
        residual = nav_delta - held - trade + fees + sec + slip
        if abs(residual) > D("1e-18") or row["available"] < ZERO or min(row["positions"].values(), default=0) < 0:
            raise ValueError(f"NAV or cash reconciliation failed on {day}")
        economics[day] = {"opening_nav": previous["nav"], "ending_nav": row["nav"],
                          "held_mark": held, "fill_timing": trade, "commission": fees, "section31": sec,
                          "slippage": slip, "rounding": residual, "notional": notional, "tickets": len(fills)}
        previous = row
    for k in ("commission", "section31", "slippage", "tickets"):
        if abs(sum(row[k] for row in economics.values()) - case[k]) > D("1e-18"):
            raise ValueError(f"Full account {k} does not reconcile")
    return economics


def annual_detail(case, economics):
    annual = {}
    for year in range(2017, 2026):
        rows = [r for r in case["daily"] if r["day"].year == year]
        days = [r["day"] for r in rows]
        start = economics[days[0]]["opening_nav"]
        annual[year] = {
            **drawdown(days, [r["nav"] for r in rows], start),
            "avg_exposure": sum(r["exposure"] for r in rows) / len(rows),
            "avg_available": sum(r["available"] for r in rows) / len(rows),
            "avg_settled": sum(r["cash"] for r in rows) / len(rows),
            "avg_unsettled": sum(r["unsettled"] for r in rows) / len(rows),
            **{k: sum(economics[d][k] for d in days)
               for k in ("commission", "section31", "slippage", "tickets", "notional")},
        }
    return annual


def compare(left, right, e_left, e_right, start, end):
    """Close-to-close log wealth bridge for identical calendar windows."""
    days = [r["day"] for r in left["daily"] if start <= r["day"] <= end]
    positions = [{r["day"]: r["exposure"] for r in a["daily"]} for a in (left, right)]
    totals = defaultdict(lambda: ZERO)
    columns = ("held_mark", "fill_timing", "commission", "section31", "slippage", "rounding")
    for day in days:
        a, b = e_left[day], e_right[day]
        signed = [(a[k]/a["opening_nav"] - b[k]/b["opening_nav"]) *
                  (-ONE if k in ("commission", "section31", "slippage") else ONE) for k in columns]
        net = [v["ending_nav"]/v["opening_nav"] - ONE for v in (a, b)]
        for k, amount in zip(columns, log_components(*net, signed), strict=True):
            totals[k] += amount
    growth = [table[days[-1]]["ending_nav"] / table[days[0]]["opening_nav"] for table in (e_left, e_right)]
    observed = (growth[0]/growth[1]).ln()
    if abs(sum(totals.values()) - observed) > D("1e-21"):
        raise ValueError("Paired wealth attribution failed")
    return {"sessions": len(days), "first_included_close": days[0], "last_close": days[-1],
            "left_return": growth[0] - ONE, "right_return": growth[1] - ONE,
            "log_growth_difference": observed, "log_contribution": dict(totals),
            "average_exposure_difference": sum(positions[0][d]-positions[1][d] for d in days)/len(days),
            "fee_plus_slippage_usd_difference": sum(e_left[d][k]-e_right[d][k] for d in days
                                                       for k in ("commission", "section31", "slippage"))}


def gate_counts(events):
    return {"actions": Counter(e["action"] for e in events.values()),
            "caps": Counter(str(e["cap"]) for e in events.values()),
            "signal_above_threshold_days": sum(e["confirmation_above_threshold"] is True for e in events.values()),
            "signal_unknown_days": sum(e["signal_unknown"] for e in events.values())}


def decisions(accounts):
    def evaluate(arm, control):
        ranges = ("2017_2021", "2022_2025")
        full = {setting: {stat: accounts[f"{setting}/{arm}"]["full"][stat] -
                                accounts[f"{setting}/{control}"]["full"][stat] for stat in ("cagr", "mdd")}
                for setting in COSTS}
        splits = {setting: {r: accounts[f"{setting}/{arm}"][r]["cagr"] -
                               accounts[f"{setting}/{control}"][r]["cagr"] for r in ranges}
                  for setting in COSTS}
        passed = (all(v["cagr"] > ZERO and v["mdd"] >= ZERO for v in full.values())
                  and all(v >= ZERO for v in splits[BASE].values()))
        return {"decision": "RETAIN_FOR_RESEARCH" if passed else "REJECT",
                "full_deltas": full, "split_cagr_deltas": splits}
    return {"V_vs_A1": evaluate("V", "A1"), "D_vs_A1": evaluate("D", "A1"), "D_vs_V": evaluate("D", "V")}


def run(data):
    sessions, panel, original, bank, books, archived = data
    index = {day: i for i, day in enumerate(sessions)}
    observations = rms_signals(sessions, [bar.close for bar in panel["SPY"]])
    by_open = {d: observations[sessions[index[d]-1]] for d in original}
    gated, events = {}, {}
    for arm in ("V", "D"):
        gated[arm], events[arm] = gate_path(original, by_open, arm)
    quarter = quarter_inputs(sessions, {})
    accounts, pairs, windows, order_evidence = {}, {}, {}, {}
    for setting, (commission, slip) in COSTS.items():
        for arm in ("V", "D", "SPY"):
            key = f"{setting}/{arm}"
            if key in books:
                continue
            path = gated[arm] if arm != "SPY" else dict.fromkeys(original, (ONE, False))
            books[key] = replay(sessions, panel, quarter, {}, path, arm, slip, False,
                                execution=BrokerExecution(sessions, bank, "B_PHASE", commission_bps=commission),
                                weight_builder=None if arm == "SPY" else lambda *_: target_weights("QQQ", "A", ONE),
                                cap_allocator=None if arm == "SPY" else lambda _, cap: target_weights("QQQ", "C", cap))
        batch = {arm: books[f"{setting}/{arm}"] for arm in ARMS}
        baseline = batch["A0"]["daily"]
        economics = {arm: daily_economics(case, panel, sessions, index, commission) for arm, case in batch.items()}
        for arm, case in batch.items():
            key = f"{setting}/{arm}"
            stats = summary(case, batch["SPY"]["daily"], baseline, panel, index)
            if key in archived:
                control = archived[key]
                if any(str(stats["full"][m]) != str(control["full"][m]) for m in ("cagr", "mdd")):
                    raise ValueError(f"Archived reported metrics differ: {key}")
            accounts[key] = {**stats, "annual_detail": annual_detail(case, economics[arm]),
                             "max_recovery_sessions": longest_underwater(case["daily"]),
                             "settlement_lag_fills": settlement_audit(case, sessions, index)}
        drawdowns = common_drawdowns({"10/A": batch["A0"], **{f"10/{k}": v for k,v in batch.items()}}, ARMS)
        windows[setting] = drawdowns
        windows_to_audit = {"full": (baseline[0]["day"], baseline[-1]["day"]),
                            "2017_2021": (baseline[0]["day"], date(2021, 12, 31)),
                            "2022_2025": (date(2022, 1, 1), baseline[-1]["day"])}
        for year in ("2020", "2022"):
            crisis = drawdowns[year]
            windows_to_audit[year+"_loss"] = (sessions[index[crisis["a_peak"]]+1], crisis["a_trough"])
            windows_to_audit[year+"_rebound"] = (sessions[index[crisis["a_trough"]]+1], crisis["year_end"])
        for a,b in (("A1","A0"),("V","A1"),("D","A1"),("D","V")):
            pairs[f"{setting}/{a}_vs_{b}"] = {name: compare(batch[a], batch[b], economics[a], economics[b], *bounds)
                                             for name,bounds in windows_to_audit.items()}
        if setting == BASE:
            days = [r["day"] for r in baseline]
            selections = [d for d in days if gated["V"][d] != gated["D"][d]]
            for year in (2020, 2022):
                first = next((d for d in selections if d.year == year), None)
                last = next((d for d in reversed(selections) if d.year == year), None)
                first_vs_original = next((d for d in days if d.year == year and gated["D"][d] != original[d]), None)
                for day in dict.fromkeys(d for d in (first, last, first_vs_original) if d is not None):
                    i = days.index(day)
                    detail = {"signal_close": sessions[index[day]-1],
                              "signal_status": {a: events[a][day] for a in ("V", "D")}}
                    detail["accounts"] = {a: {"cap": batch[a]["daily"][i]["cap"],
                                               "exposure": batch[a]["daily"][i]["exposure"],
                                               "available_cash": batch[a]["daily"][i]["available"],
                                               "net_return": economics[a][day]["ending_nav"]/economics[a][day]["opening_nav"]-ONE,
                                               "tickets": economics[a][day]["tickets"],
                                               "fill_shares": {f["ticker"]: f["units"] for order in batch[a]["orders"]
                                                               if order["day"] == day for f in order["fills"]}}
                                          for a in ("A0", "A1", "V", "D")}
                    order_evidence[str(day)] = detail
    records = {"accounts": accounts, "attribution": pairs, "crisis": windows, "decisions": decisions(accounts),
               "gates": {a: {"full": gate_counts(v), "annual": {y: gate_counts({d:e for d,e in v.items() if d.year==y})
                                                               for y in range(2017, 2026)}} for a,v in events.items()},
               "original_g_cap_days": Counter(str(cap) for cap,_ in original.values()),
               "v_d_cap_disagreements": sum(gated["V"][d] != gated["D"][d] for d in original),
               "date_examples": order_evidence, "holdout": "2026_SEALED"}
    daily_signals = {str(d): {"last_completed_close": sessions[index[d]-1], "values": by_open[d],
                              **{a: events[a][d] for a in ("V", "D")}} for d in original}
    return records, daily_signals, {k: v for k,v in books.items() if k not in archived}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--preflight", action="store_true")
    action.add_argument("--output", type=Path)
    args = parser.parse_args()
    data, receipt = preflight()
    if args.preflight:
        print(encode(receipt).decode(), end="")
        return
    recorded = json.loads((RESULT / "SOURCES.json").read_bytes())
    if plain(receipt) != recorded["preflight"]:
        raise ValueError("Inputs differ from the pre-outcome receipt")
    output = args.output.resolve()
    if output == WORK.resolve() or not output.is_relative_to(WORK.resolve()):
        parser.error("Use a child directory of this task's ignored local directory")
    output.mkdir(parents=True, exist_ok=True)
    metrics, signals, books = run(data)
    for name, content in (("SIGNALS", signals), ("LEDGERS", books)):
        file = output / f"{name}.json"
        file.write_bytes(encode(content))
        metrics[f"local_{name.lower()}_sha256"] = digest(file)
    (output / "METRICS.json").write_bytes(encode(metrics))
    print("8 candidate replays, 1 matched SPY cost comparator and 15 frozen controls")


if __name__ == "__main__":
    main()
