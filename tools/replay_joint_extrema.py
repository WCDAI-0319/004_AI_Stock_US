"""Replay the registered shared ETF extrema shocks using frozen G and broker rules."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal as D
from itertools import product
import json
from pathlib import Path

from CODE.cash_ledger import public_fee, section31_rate, settlement_date
from tools.replay_frontier_robustness import (
    ARMS, BASE, CAPITAL, ETFS, LOCAL, ONE, PRESSURE, RESULT as PRIOR_RESULT,
    ROOT, WORK as PRIOR_WORK, ZERO, BrokerExecution, digest, encode, plain,
    prepare_inputs, quarter_inputs, replay, target_weights, verified_json,
)

TASK = "us-c3-shared-price-extrema-joint-materiality-20261109"
RESULT = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
LIMIT = D(".005")
AMPLITUDES = tuple(map(D, (".0005", ".0010", ".0017", ".0025", ".0050")))
DIRECTIONS = {"up_up": (1, 1), "down_down": (-1, -1),
              "up_down": (1, -1), "down_up": (-1, 1)}
ANCHORS = set(map(date.fromisoformat, ("2021-11-19", "2021-12-27", "2022-10-14", "2022-11-03")))
KIBOT = LOCAL / "us-free-universe-research-20261106/kibot-evaluation/QQQ_2016-01-01_2025-12-31.csv"
DIVIDENDS = LOCAL / "us-market-data-acquisition-20261107/QQQ-issuer-distributions-2020-2025.csv"
KIBOT_SHA = "e3b10954aa9d4dbf6dfb0637d6b4db8d993c9c519ee27859a2c9d6883381a4ca"
DIVIDENDS_SHA = "656b5b14e980817505ca5197d111d067904acfb38bf9016d22563db0982adde6"


def candidate_dates(days, navs, peak, trough, recovery):
    marks = dict(zip(days, navs, strict=True))
    peaks = {day for day in days if day < trough and abs(marks[day] / marks[peak] - ONE) <= LIMIT}
    troughs = {day for day in days if peak < day and (recovery is None or day < recovery)
               and abs(marks[day] / marks[trough] - ONE) <= LIMIT}
    return peaks, troughs


def drawdown(days, navs, opening_nav):
    peak_nav, peak_day = opening_nav, None
    deep_peak, deep_peak_nav, trough, recovery, loss = None, opening_nav, None, None, ZERO
    for day, nav in zip(days, navs, strict=True):
        if nav > peak_nav:
            peak_nav, peak_day = nav, day
        relative = nav / peak_nav - ONE
        if relative < loss:
            loss, deep_peak, deep_peak_nav, trough, recovery = relative, peak_day, peak_nav, day, None
        elif trough is not None and recovery is None and nav >= deep_peak_nav:
            recovery = day
    return {"mdd": loss, "peak": deep_peak, "trough": trough, "recovery": recovery}


def factor_grid():
    groups = ("all", "qqq_vs_sectors", *ETFS)
    return product(groups, AMPLITUDES, DIRECTIONS)


def shock_map(peaks, troughs, group, amplitude, direction):
    if peaks & troughs:
        raise ValueError("A session cannot have contradictory peak/trough shocks")
    factors = {s: ONE for s in ETFS}
    if group == "qqq_vs_sectors":
        factors = {s: ONE if s == "QQQ" else -ONE for s in ETFS}
    elif group != "all":
        factors = {group: ONE}
    return {day: {s: amplitude * direction[side] * weight for s, weight in factors.items()}
            for side, days in enumerate((peaks, troughs)) for day in sorted(days)}


def first_positive_tie(left, right):
    """Solve two fixed-extrema mark ratios, without trade or extrema switching."""
    r1, p1, t1 = left
    r0, p0, t0 = right
    a = r1 * t1 * p0 - r0 * t0 * p1
    b = r1 * (t1 + p0) - r0 * (t0 + p1)
    c = r1 - r0
    discriminant = b * b - 4 * a * c
    if not a:
        roots = (-c / b,) if b else ()
    elif discriminant >= ZERO:
        roots = tuple((-b + sign * discriminant.sqrt()) / (2 * a) for sign in (-1, 1))
    else:
        roots = ()
    return min((x for x in roots if ZERO < x < ONE and min(ONE + x * f for f in (p1, p0, t1, t0)) > ZERO),
               default=None)


class TracedExecution(BrokerExecution):
    def __init__(self, sessions, bank, commission):
        super().__init__(sessions, bank, "B_PHASE", commission_bps=commission)
        self.plans = set()

    def rebalance(self, *args, **kwargs):
        self.plans.add(self.book.day)
        return super().rebalance(*args, **kwargs)


def wallet(sessions, panel, path, arm, execution):
    if arm == "C0":
        weights = {"QQQ": D(".70"), "SOXX": D(".30")}
    else:
        weights = target_weights("QQQ", "A", ONE)
    neutral = dict.fromkeys(path, (ONE, False))
    return replay(sessions, panel, quarter_inputs(sessions, {}), {}, path if arm == "A1" else neutral,
                  arm, 10, False, execution=execution,
                  weight_builder=None if arm == "QQQ" else lambda *_: weights,
                  cap_allocator=(lambda _, cap: target_weights("QQQ", "C", cap)) if arm == "A1" else None)


def exposure(row, panel, i):
    return {asset: row["positions"].get(asset, 0) * panel[asset][i].close / row["nav"] for asset in ETFS}


def preflight():
    (sessions, panel, path, bank, _, _), frozen = prepare_inputs()
    prior = json.loads((PRIOR_RESULT / "SOURCES.json").read_bytes())
    original = verified_json(PRIOR_WORK / "seed17/LEDGERS.json", prior["local_ledgers_sha256"])
    prior_metrics = verified_json(PRIOR_RESULT / "METRICS.json", prior["metrics_sha256"])
    for path_to_file, expected in ((KIBOT, KIBOT_SHA), (DIVIDENDS, DIVIDENDS_SHA)):
        if digest(path_to_file) != expected:
            raise ValueError(f"Frozen source changed: {path_to_file.name}")
    if frozen["archive_sha256"] != "cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8":
        raise ValueError("Unexpected Stooq archive identity")
    index = {day: i for i, day in enumerate(sessions)}
    cases, plans, dates, account_evidence = {}, {}, {}, {}
    for setting, commission in ((BASE, 25), (PRESSURE, 50)):
        for arm in ARMS:
            key = f"{setting}/{arm}"
            execution = TracedExecution(sessions, bank, commission)
            case = wallet(sessions, panel, path, arm, execution)
            if plain(case) != original[key]:
                raise ValueError(f"Frozen account replay differs: {key}")
            cases[key], plans[key] = case, execution.plans
            days = [r["day"] for r in case["daily"]]
            navs = [r["nav"] for r in case["daily"]]
            stats = drawdown(days, navs, CAPITAL)
            if str(stats["mdd"]) != prior_metrics["accounts"][key]["full"]["mdd"]:
                raise ValueError(f"Drawdown parity failed: {key}")
            peaks, troughs = candidate_dates(days, navs, stats["peak"], stats["trough"], stats["recovery"])
            dates[key] = {"peaks": sorted(peaks), "troughs": sorted(troughs)}
            account_evidence[key] = {**stats, **dates[key]}
    peaks = {day for entry in dates.values() for day in entry["peaks"]}
    troughs = {day for entry in dates.values() for day in entry["troughs"]}
    if not ANCHORS <= peaks | troughs or peaks & troughs:
        raise ValueError("Invalid union of registered extrema")
    touched = peaks | troughs
    for key, case in cases.items():
        record = account_evidence[key]
        record["open_plan_days"] = sorted(touched & plans[key])
        record["original_ticket_count_by_day"] = {
            str(row["day"]): len(row["fills"]) for row in case["orders"] if row["day"] in touched
        }
        record["position_weights"] = {
            str(row["day"]): exposure(row, panel, index[row["day"]])
            for row in case["daily"] if row["day"] in touched
        }
    receipt = {"peaks": sorted(peaks), "troughs": sorted(troughs), "accounts": account_evidence,
               "archive_sha256": frozen["archive_sha256"], "g_cap_path_sha256": frozen["g_cap_path_sha256"],
               "bank_calendar_sha256": frozen["bank_calendar_sha256"],
               "prior_ledger_sha256": prior["local_ledgers_sha256"], "prior_metrics_sha256": prior["metrics_sha256"],
               "prior_rolling_sha256": prior["local_rolling_sha256"],
               "kibot_sha256": KIBOT_SHA, "issuer_distributions_sha256": DIVIDENDS_SHA,
               "scope": "Candidate union across both costs and all arms. Peak candidates precede the actual trough; trough candidates follow the actual peak and precede recovery. Both use absolute relative NAV distance at most 0.50%.",
               "freeze": {"amplitudes": AMPLITUDES, "directions": DIRECTIONS, "symbols": ETFS,
                          "mark_only_on_no_plan": True, "cost_settings": (BASE, PRESSURE),
                          "g_path_frozen": True, "shock_date_count": len(touched)}}
    return (sessions, panel, path, bank, index, cases, plans, peaks, troughs), receipt


def shifted_panel(panel, index, shocks, trade_days):
    result = {**panel, **{asset: list(panel[asset]) for asset in ETFS}}
    for day, factors in shocks.items():
        i = index[day]
        for asset, delta in factors.items():
            bar = panel[asset][i]
            factor = ONE + delta
            result[asset][i] = replace(bar, opening=bar.opening * factor if day in trade_days else bar.opening,
                                       close=bar.close * factor)
    return result


def mark_only(case, index, panel, changes):
    daily = []
    for row in case["daily"]:
        if row["day"] not in changes:
            daily.append(row)
            continue
        i = index[row["day"]]
        values = [q * panel[s][i].close for s, q in row["positions"].items() if q]
        nav = row["cash"] + row["unsettled"]
        for value in values:
            nav += value
        daily.append({**row, "nav": nav, "exposure": sum(values, ZERO) / nav})
    return {**case, "daily": daily}


def holdings(arm):
    return {"QQQ"} if arm == "QQQ" else {"QQQ", "SOXX"} if arm == "C0" else {"QQQ", "XLK", "XLI", "XLU"}


def annual_and_full(case, sessions, panel, index, commission):
    daily = case["daily"]
    days = [r["day"] for r in daily]
    navs = [r["nav"] for r in daily]
    start_nav = CAPITAL
    yearly = {}
    orders = defaultdict(list)
    for order in case["orders"]:
        orders[order["day"].year].append(order)
    for year in range(2017, 2026):
        rows = [row for row in daily if row["day"].year == year]
        end = rows[-1]["nav"]
        n = len(rows)
        fees, sec, slips, notional = ZERO, ZERO, ZERO, ZERO
        tickets = 0
        for order in orders[year]:
            day = order["day"]
            rate = section31_rate(settlement_date(day, sessions))
            for fill in order["fills"]:
                units = abs(fill["units"])
                mid = panel[fill["ticker"]][index[day]].opening
                gross = units * fill["price"]
                c, x = public_fee(gross, fill["units"] < 0, rate, commission_bps=commission)
                if c + x != fill["fee"]:
                    raise ValueError("Scenario annual fee does not match ledger")
                fees += c
                sec += x
                slips += mid * D(".001") * units
                notional += gross
                tickets += 1
        yearly[year] = {"nav": end, "net_return": end / start_nav - ONE,
                        **drawdown([r["day"] for r in rows], [r["nav"] for r in rows], start_nav),
                        "average_exposure": sum(r["exposure"] for r in rows) / n,
                        "mean_available_cash": sum(r["available"] for r in rows) / n,
                        "mean_settled_cash": sum(r["cash"] for r in rows) / n,
                        "mean_unsettled_cash": sum(r["unsettled"] for r in rows) / n,
                        "minimum_available_cash": min(r["available"] for r in rows),
                        "commission": fees, "section31": sec, "slippage": slips, "gross_filled_notional": notional,
                        "tickets": tickets, "buying_power_shortage_days": sum(
                            "INSUFFICIENT_SETTLED_CASH" in r["skipped"].values() for r in orders[year])}
        start_nav = end
    for k in ("commission", "section31", "slippage", "tickets"):
        if abs(sum(row[k] for row in yearly.values()) - case[k]) > D("1e-18"):
            raise ValueError(f"Annual {k} does not reconcile to ledger")
    risk = drawdown(days, navs, CAPITAL)
    t = days.index(risk["trough"])
    rebound = {str(n): navs[min(t + n, len(days) - 1)] / navs[t] - ONE for n in (5, 20, 60, 252)}
    risk.update({"cagr": (navs[-1] / CAPITAL) ** (ONE / 9) - ONE, "nav": navs[-1],
                 "rebound_from_full_sample_trough_sessions": rebound,
                 "rebound_to_recovery": None if risk["recovery"] is None
                 else navs[days.index(risk["recovery"])] / navs[t] - ONE,
                 "total_fees": case["fees"], "total_commission": case["commission"],
                 "total_section31": case["section31"], "total_slippage": case["slippage"],
                 "mean_exposure": sum(r["exposure"] for r in daily) / len(daily),
                 "mean_available_cash": sum(r["available"] for r in daily) / len(daily),
                 "mean_settled_cash": sum(r["cash"] for r in daily) / len(daily),
                 "tickets": case["tickets"], "shortage_days": case["pending_buy"]})
    return {"full": risk, "annual": yearly}


def account_comparison(new, old, shocks, index, raw_panel, new_panel):
    last_shock = max(shocks)
    first_shock = min(shocks)
    old_orders = {r["day"]: r for r in old["orders"]}
    new_orders = {r["day"]: r for r in new["orders"]}
    changed = sorted(d for d in old_orders.keys() | new_orders.keys() if old_orders.get(d) != new_orders.get(d))
    effected_marks = 0
    state_changed = 0
    for a, b in zip(old["daily"], new["daily"], strict=True):
        day = a["day"]
        if (a["available"], a["cash"], a["unsettled"], a["positions"]) != (
                b["available"], b["cash"], b["unsettled"], b["positions"]):
            state_changed += 1
        if day in shocks and any(q and raw_panel[s][index[day]].close != new_panel[s][index[day]].close
                                 for s, q in b["positions"].items()):
            effected_marks += 1
        if day < first_shock and a != b:
            raise ValueError("Perturbation changed pre-shock history")
    audited_days = sorted((set(changed) & shocks.keys()) | set(changed[:1]))
    daily_index = {row["day"]: i for i, row in enumerate(old["daily"])}
    linkage = {}
    for day in audited_days:
        before = old["daily"][daily_index[day]]
        after = new["daily"][daily_index[day]]
        linkage[str(day)] = {
            "before_fills": {f["ticker"]: f["units"] for f in old_orders.get(day, {}).get("fills", [])},
            "after_fills": {f["ticker"]: f["units"] for f in new_orders.get(day, {}).get("fills", [])},
            "before_fill_settlement": {f["ticker"]: f["settlement"] for f in old_orders.get(day, {}).get("fills", [])},
            "after_fill_settlement": {f["ticker"]: f["settlement"] for f in new_orders.get(day, {}).get("fills", [])},
            "before_fees": sum(f["fee"] for f in old_orders.get(day, {}).get("fills", [])),
            "after_fees": sum(f["fee"] for f in new_orders.get(day, {}).get("fills", [])),
            "settled_cash_delta": after["cash"] - before["cash"],
            "unsettled_cash_delta": after["unsettled"] - before["unsettled"],
            "available_cash_delta": after["available"] - before["available"],
        }
    return {"effective_close_mark_days": effected_marks, "execution_order_record_days_changed": len(changed),
            "execution_order_record_days_changed_after_shock_window": sum(day > last_shock for day in changed),
            "first_order_record_change": changed[0] if changed else None,
            "last_order_record_change": changed[-1] if changed else None,
            "cash_or_position_state_days_changed": state_changed, "execution_linkage": linkage}


def rankings(scenarios):
    points = {arm: (v["full"]["cagr"], v["full"]["mdd"]) for arm, v in scenarios.items()}
    dominance = {arm: [other for other, (a, b) in points.items()
                       if a >= ret and b >= mdd and (a > ret or b > mdd)] for arm, (ret, mdd) in points.items()}
    return {"dominators": dominance,
            "drawdown_margin": {f"{a}_over_{b}": points[a][1] - points[b][1]
                                for a, b in (("A1", "A0"), ("A0", "QQQ"), ("QQQ", "C0"))}}


def main_matrix(data):
    sessions, panel, path, bank, index, originals, plans, peaks, troughs = data
    days = peaks | troughs
    trade_days = days & set.union(*plans.values())
    study = {}
    for setting, commission in ((BASE, 25), (PRESSURE, 50)):
        base = {arm: annual_and_full(originals[f"{setting}/{arm}"], sessions, panel, index, commission)
                for arm in ARMS}
        grid = []
        for group, amplitude, direction in factor_grid():
            shocks = shock_map(peaks, troughs, group, amplitude, DIRECTIONS[direction])
            shifted = shifted_panel(panel, index, shocks, trade_days)
            results = {}
            for arm in ARMS:
                key = f"{setting}/{arm}"
                original = originals[key]
                used = holdings(arm) & set(next(iter(shocks.values())))
                if not used:
                    results[arm] = {**base[arm], "impact": {"effective_close_mark_days": 0,
                        "execution_order_record_days_changed": 0, "cash_or_position_state_days_changed": 0},
                        "execution_replay": False}
                    continue
                redo = bool(days & plans[key])
                if redo:
                    execution = TracedExecution(sessions, bank, commission)
                    new = wallet(sessions, shifted, path, arm, execution)
                    if (execution.plans & days) - trade_days:
                        # A changed retry can create a new plan on a perturbed day.
                        complete = shifted_panel(panel, index, shocks, days)
                        execution = TracedExecution(sessions, bank, commission)
                        new = wallet(sessions, complete, path, arm, execution)
                        result_panel = complete
                    else:
                        result_panel = shifted
                else:
                    new = mark_only(original, index, shifted, days)
                    result_panel = shifted
                results[arm] = {**annual_and_full(new, sessions, result_panel, index, commission),
                                "impact": account_comparison(new, original, shocks, index, panel, result_panel),
                                "execution_replay": redo}
            grid.append({"group": group, "amplitude": amplitude, "direction": direction,
                         "accounts": results, **rankings(results)})
        study[setting] = {"baseline": base, "baseline_rankings": rankings(base), "scenarios": grid,
                          "trade_days_with_open_shock": sorted(trade_days)}
        print(f"{setting}: {len(grid)} simultaneous scenarios", flush=True)
    return study


def source_comparison(data):
    sessions, panel, _, _, index, _, _, peaks, troughs = data
    probe = {sessions[i] for day in peaks | troughs
             for i in range(index[day] - 5, index[day] + 6)}
    event_days = set()
    with DIVIDENDS.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            event_days.add(date.fromisoformat(row["ex_date"]))
    raw = {}
    with KIBOT.open(newline="", encoding="utf-8") as stream:
        for row in csv.reader(stream):
            day = datetime.strptime(row[0], "%m/%d/%Y").date()
            if day in raw or day.year > 2025:
                raise ValueError("Unexpected duplicate or out-of-window Kibot session")
            raw[day] = D(row[1]), D(row[4])
    evidence = {}
    for day in sorted(probe):
        i = index[day]
        prev = sessions[i - 1]
        if day not in raw or prev not in raw:
            evidence[str(day)] = {"classification": "MISSING_ALIGNED_SESSION"}
            continue
        if day in event_days:
            evidence[str(day)] = {"classification": "INCOMPARABLE_EX_DISTRIBUTION"}
            continue
        if abs(raw[day][1] / raw[prev][1] - ONE) > D(".35"):
            evidence[str(day)] = {"classification": "INCOMPARABLE_PRICE_SCALE_JUMP"}
            continue
        proxy = panel["QQQ"]
        # Ratios use the same preceding close within each feed. Matching the session
        # is necessary but does not establish matching last-trade/auction semantics.
        evidence[str(day)] = {
            "classification": "ALIGNED_RETURN_DIAGNOSTIC_NOT_MATCHED_CLOSE_RULE",
            "previous_session": prev,
            "kibot_minus_stooq_close_return": raw[day][1] / raw[prev][1] - proxy[i].close / proxy[i - 1].close,
            "kibot_minus_stooq_open_gap": raw[day][0] / raw[prev][1] - proxy[i].opening / proxy[i - 1].close,
        }
    return {"scope": "Local internal evaluation. No source values or derived price-difference series are redistributed.",
            "qqq_event_days": sorted(event_days & probe), "rows": evidence}


def anchored_thresholds(evidence, setting):
    by_arm = {arm: evidence["accounts"][f"{setting}/{arm}"] for arm in ("A1", "A0")}
    peak, trough = (by_arm["A0"][k] for k in ("peak", "trough"))
    if (peak, trough) != tuple(by_arm["A1"][k] for k in ("peak", "trough")):
        raise ValueError("This fixed-anchor comparison requires common extrema")
    roots = {}
    for group in ("all", "qqq_vs_sectors", *ETFS):
        roots[group] = {}
        for direction, signs in DIRECTIONS.items():
            shocks = shock_map({peak}, {trough}, group, ONE, signs)
            coefficients = []
            for arm in ("A1", "A0"):
                row = by_arm[arm]
                p, t = (sum(row["position_weights"][str(day)][s] * factor
                            for s, factor in shocks[day].items()) for day in (peak, trough))
                coefficients.append((ONE + row["mdd"], p, t))
            roots[group][direction] = first_positive_tie(*coefficients)
    return roots


def public_summary(study, diagnostics, evidence, output):
    result = {"holdout": "2026_SEALED", "decision": "C3_JOINT_SOURCE_LIMITED_STOP",
              "executed_sessions_per_arm": 2262, "synthetic_scenarios": 280,
              "source_diagnostic": {"counts": Counter(row["classification"] for row in diagnostics["rows"].values()),
                                    "issuer_ex_dates_excluded": diagnostics["qqq_event_days"],
                                    "same_basis_observed_corrections_admitted": 0,
                                    "exact_return_comparisons": "Local internal evidence only"},
              "local_full_scenarios_sha256": digest(output / "SCENARIOS.json"),
              "local_source_diagnostic_sha256": digest(output / "SOURCE_DIAGNOSTIC.json"),
              "by_cost": {}}
    for setting, record in study.items():
        grid = record["scenarios"]
        base = record["baseline"]
        worst = min(grid, key=lambda r: r["drawdown_margin"]["A1_over_A0"])
        break_even = {}
        for group in ("all", "qqq_vs_sectors", *ETFS):
            rows = [row for row in grid if row["group"] == group]
            hit = min((r["amplitude"] for r in rows if r["drawdown_margin"]["A1_over_A0"] <= ZERO), default=None)
            break_even[group] = {"first_tested_tie_or_flip": hit, "tested_through": LIMIT,
                                 "worst_observed_margin": min(r["drawdown_margin"]["A1_over_A0"] for r in rows)}
        summaries = []
        for row in grid:
            summaries.append({**{k: v for k, v in row.items() if k != "accounts"},
                              "accounts": {arm: item["full"] for arm, item in row["accounts"].items()}})
        result["by_cost"][setting] = {
            "baseline": base, "baseline_rankings": record["baseline_rankings"],
            "trade_days_with_open_shock": record["trade_days_with_open_shock"],
            "grid_flip_bounds": break_even,
            "original_peak_trough_analytic_tie_holdings_fixed": anchored_thresholds(evidence, setting),
            "worst_a1_vs_a0": worst, "scenario_summaries": summaries,
            "any_dominance_count": sum(any(r["dominators"].values()) for r in grid),
            "extrema_switch_count": {arm: sum(any(r["accounts"][arm]["full"][k] != base[arm]["full"][k]
                                                   for k in ("peak", "trough")) for r in grid) for arm in ARMS},
            "terminal_nav_delta_range": {arm: [f(r["accounts"][arm]["full"]["nav"] - base[arm]["full"]["nav"]
                                                 for r in grid) for f in (min, max)] for arm in ARMS},
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--preflight", action="store_true")
    args.add_argument("--output", type=Path)
    opts = parser.parse_args()
    data, receipt = preflight()
    if opts.preflight:
        print(encode(receipt).decode(), end="")
        return
    source = json.loads((RESULT / "SOURCES.json").read_bytes())
    if plain(receipt) != source["preflight"]:
        raise ValueError("Inputs differ from the pre-outcomes receipt")
    output = opts.output.resolve()
    if output == WORK.resolve() or not output.is_relative_to(WORK.resolve()):
        parser.error("Use a child directory of this task's ignored DATA/local directory")
    output.mkdir(parents=True, exist_ok=True)
    diagnostics = source_comparison(data)
    (output / "SOURCE_DIAGNOSTIC.json").write_bytes(encode(diagnostics))
    scenarios = main_matrix(data)
    (output / "SCENARIOS.json").write_bytes(encode(scenarios))
    (output / "METRICS.json").write_bytes(encode(public_summary(scenarios, diagnostics, receipt, output)))


if __name__ == "__main__":
    main()
