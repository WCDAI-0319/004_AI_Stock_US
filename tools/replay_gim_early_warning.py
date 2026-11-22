"""Replay the frozen US credit, breadth, and staged reentry work order."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from io import TextIOWrapper
import json
from math import ceil

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_etf_frontier import (
    OUT as FRONTIER, SCOPES, daily_record, mechanics, verified,
)
from tools.replay_approved_lly_cap import OUT as CAP_OUT
from tools.replay_approved_long_history import early_curve, prepare_market, year_span
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import summarize
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, END, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_fixed_equity_budget import OUT as BUDGET_OUT
from tools.replay_gim_satellite import BREADTH
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_lly_cap_equity_exposure import (
    FAMILIES, LOCAL as PRIOR_LOCAL, OUT as PRIOR, base_reviews, daily_weights,
    layer_comparison, overlay_policy, static_factor, scaled_weights,
)
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import ARMS, checked_json, market_signals, risk_path
from tools.evaluate_watchlist_timing import load_prices

OUT = ROOT / "RESULTS/us-gim-early-warning-and-staged-reentry-20261122"
LOCAL = ROOT / "DATA/local" / OUT.name
VIX = ROOT / "DATA/local/us-gim-satellite-defense-matched-20261108/VIXCLS.csv"
VIX_SOURCE = ROOT / "RESULTS/us-gim-satellite-defense-matched-20261108/SOURCES.json"
ZERO, ONE, LOW, HALF, TOL = D(0), D(1), D(".75"), D(".875"), D(".01")
SYMBOLS = ("SPY", "HYG", "IEF", *BREADTH)
ARMS_NEW = ("EARLY", "STAGED", "BOTH")
PERIODS = ("full", "2022-2025", "2022-2023", "2024-2025", "2017-2021")


def nearest_rank(values, probability):
    ordered = sorted(values)
    if not ordered or not ZERO < probability <= ONE:
        raise ValueError("invalid quantile observations")
    return ordered[ceil(len(ordered) * probability) - 1]


def features(series, i, vix):
    def trend(symbol, width):
        recent = series[symbol][max(0, i - width):i]
        if len(recent) != width or None in recent:
            return None
        return recent[-1] < sum(recent, ZERO) / width

    credit = None
    if i >= 6:
        endpoints = [series[s][p] for s in ("HYG", "IEF") for p in (i - 6, i - 1)]
        if None not in endpoints:
            h0, h1, t0, t1 = endpoints
            credit = h1 * t0 / (h0 * t1) - ONE
    breadth = [trend(symbol, 100) for symbol in BREADTH]
    return {"credit": credit, "below": None if None in breadth else sum(breadth),
            "vix": vix, "weak": trend("SPY", 50)}


def warning(sample, credit, vix):
    if any(sample[k] is None for k in ("credit", "below", "vix", "weak")):
        return None
    return (sample["credit"] <= credit and sample["below"] >= 6
            and (sample["vix"] >= vix or sample["weak"]))


def policies(observed, original, alerts):
    result = {arm: {} for arm in ARMS_NEW}
    active, cleared = False, 0
    for day, sample in observed.items():
        alert, base = alerts[day], original[day]
        if alert is True:
            active = True
        cleared = cleared + 1 if alert is False else 0
        if cleared >= 2:
            active = False
        original_scale = base["scale"]
        if original_scale is None:
            for arm in ARMS_NEW:
                result[arm][day] = None
            continue
        early = min(HALF, original_scale) if active else original_scale
        recovering = sample["below"] is not None and sample["below"] <= 4 and base["streak"] >= 2
        staged = HALF if original_scale == LOW and recovering else original_scale
        result["EARLY"][day] = early
        result["STAGED"][day] = staged
        result["BOTH"][day] = staged if original_scale == LOW else early
    return result


def historical_signals(dates, context):
    source, _ = checked_json(VIX_SOURCE)
    expected = next(group["VIXCLS.csv"]["sha256"] for group in source.values()
                    if isinstance(group, dict) and "VIXCLS.csv" in group)
    if digest(VIX) != expected:
        raise ValueError("approved historical VIX identity changed")
    with VIX.open(newline="", encoding="utf-8") as stream:
        vix = {date.fromisoformat(r["observation_date"]): D(r["VIXCLS"])
               for r in DictReader(stream) if r["VIXCLS"] not in ("", ".")}
    if max(vix) > END:
        raise ValueError("VIX input breaches seal")
    bars = load_prices(ARCHIVE, dict.fromkeys(SYMBOLS, "20160101"))
    series = {s: [bars[s][d.strftime("%Y%m%d")].close if d.strftime("%Y%m%d") in bars[s] else None for d in dates]
              for s in SYMBOLS}
    signal, original_marks = market_signals()
    if set(signal) != set(context):
        raise ValueError("original policy has a different trading calendar")
    observed = {}
    for day, row in context.items():
        i = row["i"]
        asof = dates[i - 1]
        if row["marks"]["SPY"] != original_marks[day]["spy_close"] or asof >= day:
            raise ValueError("market features and execution use differing clocks")
        observed[day] = {**features(series, i, vix.get(asof)), "asof": asof}
    return observed, risk_path(signal, *ARMS["75_CONFIRM"]), expected


def calibrate(observed):
    training = {d: obs for d, obs in observed.items() if d.year <= 2021}
    return {"first": min(training), "last": max(training), "sessions": len(training),
            "credit": nearest_rank([r["credit"] for r in training.values() if r["credit"] is not None], D(".1")),
            "vix": nearest_rank([r["vix"] for r in training.values() if r["vix"] is not None], D(".8")),
            "missing": {key: sum(r[key] is None for r in training.values())
                        for key in ("credit", "below", "vix", "weak")}}


def fit_controls(books, context, plans):
    training = [day for day in context if day.year <= 2021]
    return {scope: {family: {arm: static_factor(
        (sum(weights.values()), factors[day]) for day, weights in daily_weights(books[scope][family], training))
        for arm, factors in plans.items()} for family in FAMILIES} for scope in SCOPES}


def previous_accounts(cost, old, context):
    nav = defaultdict(lambda: {"zero": {}, "net": {}})
    wanted = {*BENCHMARKS, *FAMILIES.values(), "CAP_75", "ETF_75"}
    with gzip_open(verified(PRIOR_LOCAL, old["nav"]), "rt", encoding="utf-8", newline="") as stream:
        for row in DictReader(stream):
            scope, name = row["scope"], row["account"]
            if name not in wanted:
                continue
            day = date.fromisoformat(row["date"])
            account = nav[scope, name]
            if day in account["net"]:
                raise ValueError("duplicate prior NAV day")
            for mode in account:
                account[mode][day] = D(row[f"nav_{mode}_usd"])
    accounts = {(s, n): old["accounts"][s][n] for s in SCOPES for n in wanted}
    for key, account in accounts.items():
        for mode, values in nav[key].items():
            expected = account["modes"][mode]["periods"]["full"]["end_nav"]
            if tuple(values) != tuple(context) or values[max(context)] != D(expected):
                raise ValueError("prior NAV differs from the account")
    events = defaultdict(dict)
    with gzip_open(verified(PRIOR_LOCAL, old["ledger"]), "rt", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            identity = (row["scope"], row["account"])
            if identity[1] not in ("CAP_75", "ETF_75"):
                continue
            day = date.fromisoformat(row["day"])
            if day in events[identity] or D(row["nav_net"]) != nav[identity]["net"][day]:
                raise ValueError("prior original overlay ledger differs from NAV")
            events[identity][day] = fill_summary(row)
    if any(tuple(events[key]) != tuple(context) for key in accounts if key[1].endswith("_75")):
        raise ValueError("missing prior overlay ledger day")
    operating = {(s, n): old["daily_mechanics"][s][n] for s, n in accounts}
    return dict(nav), accounts, operating, events


def fill_summary(row):
    orders = row["executions"]
    return {"buy": any(f["shares"] > 0 for f in orders), "sell": any(f["shares"] < 0 for f in orders),
            "cost": daily_record(row)[2]}


def event_audit(factors, observed, alerts, trades, nav, reference, original):
    days = list(factors)
    i, output = 0, []
    while i < len(days):
        start = i
        if factors[days[i]] == ONE:
            i += 1
            continue
        while i < len(days) and factors[days[i]] < ONE:
            i += 1
        recovered = i < len(days)
        end = min(i, len(days) - 1)
        begin_day, end_day = days[start], days[end]
        before = days[start - 1] if start else None
        holding = days[start:i]
        inclusive = days[start:end + 1]
        trough = min(holding, key=reference.__getitem__)
        first_cut = next((d for d in holding if trades[d]["sell"]), None)
        cut_changes = [d for j, d in enumerate(holding) if not j or factors[d] != factors[holding[j - 1]]]
        halfway_starts = [d for j, d in enumerate(holding) if j
                          and factors[holding[j - 1]] == LOW and factors[d] == HALF]
        first_half = next(iter(halfway_starts), None)
        half_fill = None
        if first_half is not None:
            for d in holding[holding.index(first_half):]:
                if factors[d] != HALF:
                    break
                if trades[d]["buy"]:
                    half_fill = d
                    break
        full_fill = None
        if recovered:
            for d in days[end:]:
                if factors[d] != ONE:
                    break
                if trades[d]["buy"]:
                    full_fill = d
                    break
        initial_nav = nav[before] if before is not None else CAPITAL
        initial_ref = reference[before] if before is not None else CAPITAL
        initial_old = original[before] if before is not None else CAPITAL
        dollar_effect = nav[end_day] - reference[end_day] / initial_ref * initial_nav
        reference_drop = reference[trough] / initial_ref - ONE
        alert_dates = [observed[d]["asof"] for d in holding if alerts[d] is True]
        output.append({
            "first_visible_close": observed[begin_day]["asof"], "earliest_open": begin_day,
            "prior_close": before, "first_order_sell_fill": first_cut, "first_cut_fraction": ONE - factors[begin_day],
            "largest_cut_fraction": ONE - min(factors[d] for d in holding),
            "first_credit_breadth_alert_close": next(iter(alert_dates), None),
            "halfway_open": first_half, "halfway_buy_fill": half_fill, "full_open": end_day if recovered else None,
            "full_buy_fill": full_fill, "end_mark": end_day, "status": "COMPLETE" if recovered else "OPEN",
            "state_changes": [{"open": d, "scale": factors[d], **trades[d]} for d in cut_changes],
            "reference_trough": trough, "reference_drop": reference_drop,
            "drawdown_avoided_to_reference_trough": nav[trough] / initial_nav - reference[trough] / initial_ref,
            "reference_rebound": reference[end_day] / reference[trough] - ONE,
            "missed_rebound": reference[end_day] / reference[trough] - nav[end_day] / nav[trough],
            "account_cost_usd": sum(trades[d]["cost"] for d in inclusive),
            "net_effect_usd": dollar_effect,
            "net_vs_original_usd": nav[end_day] - original[end_day] / initial_old * initial_nav,
            "false_alarm": reference_drop >= ZERO and dollar_effect < ZERO,
        })
    return output


def acceptance(original, comparable, branch):
    mdd = "complex_minus_simple_mdd"
    cagr = "complex_minus_simple_cagr"
    for period in ("full", "2022-2025"):
        for pair in (original[period], comparable[period]):
            if branch == "return":
                if pair[cagr] < D(".01") or pair[mdd] < D("-.02"):
                    return False
            elif pair[mdd] < D(".02") or pair[cagr] < D("-.005"):
                return False
        if not comparable[period]["timing_comparable"]:
            return False
    return all(original[p][cagr] >= (ZERO if branch == "return" else D("-.005"))
               for p in ("2022-2023", "2024-2025"))


def play(cost, old, books, market, bank, curve, observed, original, alerts, plans, calibration):
    dates, panel, context = market
    nav, accounts, daily, old_trades = previous_accounts(cost, old, context)
    cal = fixed_calendar(tuple(context), "month")
    args = (dates, panel, bank, {}, {min(context): {}}, HISTORICAL, context, {},
            last_execution_day(dates, bank))
    ledger = LOCAL / f"LEDGER_{cost}.jsonl.gz"
    nav_file = LOCAL / f"NAV_{cost}.csv.gz"
    audits, episodes, fitted, effects = {}, {}, {}, {}
    totals = {"rows": 0, "fills": 0}
    with ledger.open("wb") as disk, GzipFile(filename="", mode="wb", fileobj=disk, compresslevel=5, mtime=0) as saved:
        def evaluate(name, scope, family, factors, book):
            rows = replay("prototype", SCENARIOS[cost], *args,
                          policy=overlay_policy(book, factors), rebalance_calendar=cal)
            allowed = HISTORICAL if family == "CAP" else ("QQQ", "SMH")
            position_proof = audit_daily(rows, panel, context, allowed)
            stock = stats(rows, year_span(min(context), max(context).year))
            stock["filled_orders"] = sum(e["shares"] != 0 for r in rows for e in r["executions"])
            raw = [json.loads(serialize(r)) for r in rows]
            balances, cash_proof = expected_cash_rows(
                raw, stock, start=min(context), market_days=len(context), symbols=allowed)
            values, net_interest = overlay(balances, curve, lambda _: None)
            times = {mode: {r["day"]: r["nav"] for r in seq} for mode, seq in values.items()}
            summary = summarize(times, stock)
            key = (scope, name)
            if key in nav:
                raise ValueError("two replays share an account identity")
            for mode in summary["modes"].values():
                for row in mode["rolling"].values():
                    del row["returns"]
            accounts[key], nav[key] = summary, times
            audits[f"{scope}/{name}"] = {"position": position_proof, "cash": cash_proof,
                "net_interest_usd": sum(v["net_interest"] for v in net_interest.values())}
            valuation = {row["day"]: daily_record(row) for row in rows}
            daily[key] = {label: mechanics(valuation, None if label == "full" else tuple(map(int, label.split("-"))))
                          for label in summary["modes"]["net"]["periods"]}
            for row, (d, basis) in zip(rows, daily_weights(book, context), strict=True):
                if (row["day"] != d or row["targets"] != scaled_weights(basis, factors[d])
                        or row["targets"].get("LLY", ZERO) > D(".10") or row["asof"] >= d):
                    raise ValueError("target, cap, or market clock mismatch")
                saved.write(serialize({"scope": scope, "account": name, "nav_net": times["net"][d],
                                       "base_weights": basis, "factor": factors[d], **row}))
            totals["rows"] += len(rows)
            totals["fills"] += stock["filled_orders"]
            return {row["day"]: fill_summary(row) for row in rows}

        def pair(scope, left, right, period):
            lkey, rkey = (scope, left), (scope, right)
            return layer_comparison(accounts[lkey]["modes"]["net"]["periods"][period],
                                    accounts[rkey]["modes"]["net"]["periods"][period],
                                    daily[lkey][period]["mean_equity_exposure"],
                                    daily[rkey][period]["mean_equity_exposure"])

        for scope in SCOPES:
            for family, base in FAMILIES.items():
                book, old_name = books[scope][family], f"{family}_75"
                old_key = (scope, old_name)
                original_nav = nav[old_key]["net"]
                ref = nav[scope, base]["net"]
                old_factors = {d: original[d]["scale"] for d in context}
                episodes[f"{scope}/{old_name}"] = event_audit(
                    old_factors, observed, alerts, old_trades[old_key], original_nav, ref, original_nav)
                for arm, factors in plans.items():
                    name, static = f"{family}_{arm}", f"{family}_{arm}_STATIC"
                    trades = evaluate(name, scope, family, factors, book)
                    episodes[f"{scope}/{name}"] = event_audit(
                        factors, observed, alerts, trades, nav[scope, name]["net"], ref, original_nav)
                    evaluate(static, scope, family, dict.fromkeys(context, calibration[scope][family][arm]), book)
                    comparators = dict.fromkeys(PERIODS, static)
                    for period in ("full", "2022-2025"):
                        actual = daily[scope, name][period]["mean_equity_exposure"]
                        static_actual = daily[scope, static][period]["mean_equity_exposure"]
                        if abs(actual - static_actual) <= TOL:
                            continue
                        fit = min(ONE, actual / D(daily[scope, base][period]["mean_equity_exposure"]))
                        fit_name = f"{name}_DIAG_{period}"
                        evaluate(fit_name, scope, family, dict.fromkeys(context, fit), book)
                        fitted[f"{scope}/{fit_name}"] = {"scale": fit, "period": period,
                                                        "target_actual_exposure": actual}
                        comparators[period] = fit_name
                    by_old = {p: pair(scope, name, old_name, p) for p in PERIODS}
                    by_fit = {p: pair(scope, name, comparators[p], p) for p in PERIODS}
                    effects[f"{scope}/{name}"] = {"vs_original": by_old,
                        "vs_baseline": {p: pair(scope, name, base, p) for p in PERIODS},
                        "vs_frozen_static": {p: pair(scope, name, static, p) for p in PERIODS},
                        "vs_exposure_control": by_fit, "control_by_period": comparators,
                        "passes": {b: acceptance(by_old, by_fit, b) for b in ("return", "risk")}}
    with nav_file.open("wb") as disk, GzipFile(filename="", mode="wb", fileobj=disk, mtime=0) as saved, \
         TextIOWrapper(saved, encoding="utf-8", newline="\n") as stream:
        csv = writer(stream, lineterminator="\n")
        csv.writerow(("scope", "account", "date", "nav_zero_usd", "nav_net_usd"))
        for (scope, name), values in nav.items():
            csv.writerows((scope, name, d, values["zero"][d], values["net"][d]) for d in context)
    print(cost, len(accounts), "accounts", totals, flush=True)
    return {"accounts": {s: {n: a for (ss, n), a in accounts.items() if s == ss} for s in SCOPES},
            "daily": {s: {n: a for (ss, n), a in daily.items() if s == ss} for s in SCOPES},
            "audits": audits, "episodes": episodes, "effects": effects, "diagnostic_factors": fitted,
            "reused_nav": old["nav"], "reused_original_ledger": old["ledger"],
            "nav": {"file": nav_file.name, "sha256": digest(nav_file), "rows": len(accounts) * len(context)},
            "ledger": {"file": ledger.name, "sha256": digest(ledger), **totals}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--calibrate-only", action="store_true")
    options.add_argument("--turn-id")
    options.add_argument("--reproduce-closed", action="store_true")
    opt = parser.parse_args()
    if opt.turn_id:
        verify_dispatch(OUT / "STATE.md", opt.turn_id)
    elif opt.reproduce_closed and not str(fields(OUT / "STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed research required for reproduction")

    old, old_sha = checked_json(PRIOR / "METRICS.json")
    cap, cap_sha = checked_json(CAP_OUT / "METRICS.json")
    front, front_sha = checked_json(FRONTIER / "METRICS.json")
    fixed, fixed_sha = checked_json(BUDGET_OUT / "METRICS.json")
    if any(a["holdout_2026_opened"] for a in (old, cap, front, fixed)) or digest(ARCHIVE) != ARCHIVE_SHA256:
        raise ValueError("input archive identity or historical seal changed")
    dates, panel, context, _, _ = prepare_market()
    obs, original, vix_sha = historical_signals(dates, context)
    fit = calibrate(obs)
    alerts = {d: warning(x, fit["credit"], fit["vix"]) for d, x in obs.items()}
    plans = policies(obs, original, alerts)
    books = {s: {f: base_reviews(cap["costs"][COSTS[0]]["long"], front["costs"][COSTS[0]]["long"], s, f)
                 for f in FAMILIES} for s in SCOPES}
    frozen = {"signals": fit, "static": fit_controls(books, context, plans),
              "price_archive_sha256": ARCHIVE_SHA256, "vix_csv_sha256": vix_sha}
    if opt.calibrate_only:
        print(serialize(frozen).decode().strip())
        return
    if json.loads((OUT / "CALIBRATION.json").read_bytes()) != json.loads(serialize(frozen)):
        raise ValueError("current rules and pre-evaluation calibration differ")
    curve, curve_sha = early_curve()
    bank_shas = {n: digest(BROKER / n) for n in cap["bank_calendar_sha256"]}
    if curve_sha != cap["interest_sha256"] or bank_shas != cap["bank_calendar_sha256"]:
        raise ValueError("cash settlement or interest mechanics changed")
    bank = bank_calendar(BROKER)
    LOCAL.mkdir(parents=True, exist_ok=True)
    trace = LOCAL / "HISTORICAL_SIGNALS.jsonl"
    trace.write_bytes(b"".join(serialize({"open": d, **row, "alert": alerts[d], "original": original[d],
        "target_factors": {arm: policy[d] for arm, policy in plans.items()}}) for d, row in obs.items()))
    costs = {}
    for cost in COSTS:
        cap_cost, front_cost = cap["costs"][cost]["long"], front["costs"][cost]["long"]
        for scope in SCOPES:
            for family in FAMILIES:
                if books[scope][family] != base_reviews(cap_cost, front_cost, scope, family):
                    raise ValueError("cost changes base portfolio weights unexpectedly")
        costs[cost] = play(cost, old["costs"][cost]["long"], books, (dates, panel, context), bank, curve,
                           obs, original, alerts, plans, frozen["static"])
    selected_fixed = ("CAP_SAME", "ETF_ORIG", "CAP_RISK", "ETF_RISK")
    fixed_accounts = {c: {n: fixed["costs"][c]["long"]["accounts"][n]["modes"]["net"]["periods"]
                          for n in selected_fixed} for c in COSTS}
    result = {"holdout_2026_opened": False, "first": min(context), "last": max(context), "days": len(context),
              "history_signal_sha256": digest(trace), "signal_unknown_days": sum(v is None for v in alerts.values()),
              "alert_days": sum(v is True for v in alerts.values()), "calibration": frozen,
              "sources": {"old_overlay_metrics_sha256": old_sha, "cap_metrics_sha256": cap_sha,
                          "frontier_metrics_sha256": front_sha, "fixed_budget_metrics_sha256": fixed_sha,
                          "interest_sha256": curve_sha, "bank_calendar_sha256": bank_shas},
              "fixed_budget_controls": fixed_accounts, "costs": costs}
    (LOCAL / "METRICS.json").write_bytes(serialize(result))
    if opt.turn_id:
        (OUT / "NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT / "STATE.md", opt.turn_id)))


if __name__ == "__main__":
    main()
