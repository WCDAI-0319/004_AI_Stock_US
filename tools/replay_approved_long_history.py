"""Replay the fixed US universe through its actually available 2017–2025 history."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date, timedelta
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from hashlib import sha256
import json
from math import log, sqrt
from statistics import covariance, stdev
from io import TextIOWrapper

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_reduce_reentry import audit_daily, drawdown_events
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, END, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day, load_prices,
)
from tools.replay_idle_cash_carry import expected_cash_rows, load_curve, overlay
from tools.replay_portfolio_discovery import window
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json, path_statistics
from tools.replay_weight_risk_frontier import MonthlyBand, minimum_variance

TASK = "us-approved-long-history-core-comparison-20261120"
PREVIOUS_TASK = "us-approved-universe-weight-risk-frontier-20261119"
OUT = ROOT / "RESULTS" / TASK
LOCAL = ROOT / "DATA" / "local" / TASK
PREVIOUS = ROOT / "RESULTS" / PREVIOUS_TASK / "METRICS.json"
PREVIOUS_LOCAL = ROOT / "DATA" / "local" / PREVIOUS_TASK
REDUCTION = ROOT / "RESULTS" / "us-approved-universe-reduce-reentry-20261119" / "METRICS.json"
START, COMMON = date(2017, 1, 1), date(2022, 1, 1)
LATE = {"BNTX": date(2019, 10, 10), "VRT": date(2020, 2, 10)}
ARMS = ("INV_MONTHLY", "INV_BAND", "COV_BAND")
ETF_WEIGHTS = {"QQQ": D(".5"), "SMH": D(".5")}
ZERO, ONE = D(0), D(1)


def admit_symbols(raw, legal_starts):
    return {name: {day: bar for day, bar in bars.items() if legal_starts.get(name, date.min) <= day <= END}
            for name, bars in raw.items()}


def eligibility_index(start):
    return start + 127


def prepare_market():
    raw = load_prices(ARCHIVE, dict.fromkeys(sorted(set(HISTORICAL) | set(BENCHMARKS)), "20160101"))
    bars = admit_symbols({s: {date.fromisoformat(d): x for d, x in b.items()} for s, b in raw.items()}, LATE)
    days = tuple(sorted(bars["SPY"]))
    centered = {s: [b.get(d) for d in days] for s, b in bars.items()}
    first = {s: days.index(min(b)) for s, b in bars.items()}
    for name, i in first.items():
        if any(b is None for b in centered[name][i:]):
            raise ValueError(f"gap after lawful history began: {name}")
    context = {}
    for i, day in enumerate(days):
        if day < START:
            continue
        allowed = tuple(s for s in HISTORICAL if i >= eligibility_index(first[s]))
        marks, adv, vol = {}, {}, {}
        for name, panel in centered.items():
            if i - first[name] < 20:
                continue
            marks[name] = panel[i - 1].close
            adv[name] = sum((b.volume for b in panel[i - 20:i]), ZERO) / 20
            if name in allowed:
                past = panel[i - 64:i]
                sig = stdev(log(float(b.close / a.close)) for a, b in zip(past, past[1:]))
                vol[name] = ONE / D(str(sig))
        context[day] = dict(i=i, marks=marks, adv=adv, inverse_vol=vol, eligible=allowed, cap=ONE,
                            rank={}, drawdowns={}, rejected={}, filings={})
    assert days[-1] == END
    return days, centered, context, bars, {name: min(raw[name]) for name in raw}


def month_inputs(days, panel, context, monthly):
    snapshots = {}
    for day in monthly:
        i = context[day]["i"]
        names = context[day]["eligible"]
        samples = []
        for s in names:
            past = panel[s][i - 127:i]
            if len(past) != 127 or any(b is None for b in past):
                raise ValueError(f"insufficient past observations: {day} {s}")
            samples.append([log(float(b.close / a.close)) for a, b in zip(past, past[1:])])
        matrix = [[covariance(a, b) * (1 if j == k else .5) for k, b in enumerate(samples)]
                  for j, a in enumerate(samples)]
        snapshots[day] = {"asof": days[i - 1], "symbols": names, "covariance": matrix}
    return snapshots


def estimated_risk(weights, matrix, names):
    w = [float(weights.get(s, ZERO)) for s in names]
    variance = sum(w[i] * w[j] * matrix[i][j] for i in range(len(w)) for j in range(len(w)))
    if variance < 0:
        raise ValueError("invalid estimated variance")
    return sqrt(variance)


def ex_ante_scale(weights, matrix, names):
    target = estimated_risk(weights, matrix, names)
    benchmark = estimated_risk(ETF_WEIGHTS, matrix, names)
    ratio = D(str(target / benchmark))
    return min(ONE, ratio), ratio > ONE


def strategy(name, monthly, *, excluded=None, caps=None):
    weights = {}

    def policy(day, info, previous, positions, review):
        nonlocal weights
        if review:
            if name == "ETF_HALF" or caps is not None:
                level = caps[day] if caps is not None else ONE
                weights = {s: w * level for s, w in ETF_WEIGHTS.items()}
            else:
                eligible = tuple(s for s in info["eligible"] if s != excluded)
                if name == "COV_BAND":
                    source = monthly[day]
                    idx = [source["symbols"].index(s) for s in eligible]
                    matrix = source["covariance"]
                    weights = minimum_variance([[matrix[i][j] for j in idx] for i in idx], symbols=eligible)
                else:
                    initial = {s: info["inverse_vol"][s] if name != "EQUAL_MONTHLY" else ONE for s in eligible}
                    total = sum(initial.values(), ZERO)
                    weights = {s: v / total for s, v in initial.items()}
        return tuple(weights), {}, weights, {}

    return policy


def early_curve():
    path = OUT / "EARLY_TREASURY_13W.csv"
    meta = json.loads((OUT / "EARLY_TREASURY_SOURCE.json").read_bytes())
    actual = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if actual != meta["normalized_csv_sha256_lf"]:
        raise ValueError("earlier Treasury release digest changed")
    historical = {}
    with path.open(encoding="utf-8", newline="") as file:
        for row in DictReader(file):
            d = date.fromisoformat(row["auction_date"])
            usable = date.fromisoformat(row["usable_from_et"])
            if usable != d + timedelta(days=1) or not d.isoformat() == row["archival_time_et"][:10]:
                raise ValueError("Treasury release clock mismatch")
            if usable in historical or not D(0) <= D(row["investment_rate_pct"]) < 20:
                raise ValueError("invalid or duplicate historical Treasury release")
            historical[usable] = D(row["investment_rate_pct"]) / 100
    late = load_curve()
    assert len(historical) == meta["releases"] and not historical.keys() & late.keys()
    return historical | late, actual


def risk_schedule(rows, monthly, context):
    decisions = {}
    for r in rows:
        day = r["day"]
        if day not in monthly:
            continue
        item = monthly[day]
        skip = r.get("allocation", {}).get("skipped_month", False)
        if skip:
            # A skipped review emits no orders; closing share count equals the opening count.
            weights = {s: q * context[day]["marks"][s] / r["prior_nav"]
                       for s, q in r["positions"].items()}
        else:
            weights = r["targets"]
        scale, clipped = ex_ante_scale(weights, item["covariance"], item["symbols"])
        decisions[day] = {"asof": item["asof"], "scale": scale, "clipped": clipped,
                          "candidate_annual_vol": estimated_risk(weights, item["covariance"], item["symbols"]) * sqrt(252),
                          "etf_unscaled_annual_vol": estimated_risk(ETF_WEIGHTS, item["covariance"], item["symbols"]) * sqrt(252),
                          "candidate_hold_due_to_band": skip}
    return decisions


def add_recovery(result, days):
    low, recovered = result["trough"], result["recovery"]
    if low is not None:
        end = recovered if recovered else days[-1]
        result["trough_to_recovery_or_end_sessions"] = days.index(end) - days.index(low)
    return result


def year_span(first_day, last_year):
    if first_day.month == 1:
        return D(last_year - first_day.year + 1)
    return D((date(last_year + 1, 1, 1) - first_day).days) / D("365.2425")


def summarize_windows(navs):
    days = list(navs)
    slices = {"full": (days[0].year, END.year), "2017-2021": (2017, 2021), "2022-2023": (2022, 2023),
              "2024-2025": (2024, 2025), "2022-2025": (2022, 2025)}
    slices.update({str(y): (y, y) for y in range(days[0].year, END.year + 1)})
    output = {}
    for label, (first, last) in slices.items():
        selected = [d for d in days if first <= d.year <= last]
        if not selected:
            continue
        prior = days.index(selected[0]) - 1
        opening = navs[days[prior]] if prior >= 0 else CAPITAL
        valued = [{"day": d, "nav": navs[d]} for d in selected]
        full = window(valued, opening, year_span(selected[0], last))
        output[label] = {**add_recovery(full, selected), "pnl": navs[selected[-1]] - opening,
                         "opening_nav": opening, "end_multiple": navs[selected[-1]] / opening}
    return output


def contribution(rows, nav, spy, market_events):
    previous_net = CAPITAL
    cumulative, grouped = defaultdict(lambda: ZERO), defaultdict(lambda: defaultdict(lambda: ZERO))
    earnings = {}
    for r in rows:
        d = r["day"]
        stock = r["pnl"].copy()
        cash = (nav[d] - previous_net) - (r["nav"] - r["prior_nav"])
        stock["CASH_INTEREST"] = cash
        previous_net = nav[d]
        earnings[d] = stock
        for s, amount in stock.items():
            cumulative[s] += amount
            grouped[str(d.year)][s] += amount
            grouped["SPY_UP_OR_FLAT_DAY" if spy[d] else "SPY_DOWN_DAY"][s] += amount
    if abs(sum(cumulative.values(), ZERO) - (nav[rows[-1]["day"]] - CAPITAL)) > D("1e-16"):
        raise ValueError("after-fee contribution does not tie to final NAV")
    events = []
    positions = {d: i for i, d in enumerate(nav)}
    days = list(nav)
    for info in market_events:
        if info.get("status") == "UNKNOWN_INCOMPLETE_WINDOW":
            events.append(info.copy())
            continue
        trough, end, start = info["trough"], info["end"], info["start"]
        parts = {"selloff": defaultdict(lambda: ZERO), "rebound": defaultdict(lambda: ZERO)}
        for day, amounts in earnings.items():
            if start <= day <= end:
                segment = "selloff" if day <= trough else "rebound"
                for name, pnl in amounts.items():
                    parts[segment][name] += pnl
        i = positions[start]
        opening = nav[days[i - 1]] if i else CAPITAL
        events.append({"start": start, "trough": trough, "end": end, "opening_nav": opening,
                       "trough_nav": nav[trough], "end_nav": nav[end],
                       "selloff_return": nav[trough] / opening - ONE,
                       "rebound_return": nav[end] / nav[trough] - ONE, **parts})
    return {"total": cumulative, "by_year_and_market_day": grouped, "common_events": events}


def event_marks(panel, context):
    dates = list(context)
    results = []
    for start, low, end, prior_move in drawdown_events(panel, context):
        if end is None:
            results.append({"status": "UNKNOWN_INCOMPLETE_WINDOW", "start": dates[start]})
        else:
            results.append({"status": "COMPLETE", "start": dates[start], "trough": dates[low], "end": dates[end],
                            "pre_trigger_close": dates[start-1] if start else None, "spy_drawdown": prior_move})
    return results


def legacy_daily(cost, metadata):
    item = metadata["accounts"][cost]["ledger"]
    source = PREVIOUS_LOCAL / item["file"]
    if digest(source) != item["sha256"]:
        raise ValueError("reproduce and verify the predecessor ledgers before running this study")
    selected = set(ARMS) | set(BENCHMARKS) | {"EQUAL_MONTHLY"}
    data = defaultdict(dict)
    with gzip_open(source, "rb") as stream:
        for line in stream:
            r = json.loads(line)
            if r["account"] in selected:
                data[r["account"]][r["day"]] = (D(r["nav"]), D(r["net_nav"]), r["positions"], r["executions"])
    return data, item["sha256"]


def run_block(cost, label, sessions, panel, context, bank, curve, month_info, legacy, stress_names):
    monthly = fixed_calendar(tuple(context), "month")
    month_info = {d: month_info[d] for d in monthly}
    args = (sessions, panel, bank, {}, {min(context): {}}, HISTORICAL, context, {}, last_execution_day(sessions, bank))
    events = event_marks(panel, context)
    spy_move = {d: panel["SPY"][info["i"]].close >= panel["SPY"][info["i"] - 1].close for d, info in context.items()}
    results, settlements, schedules = {}, {}, {}
    name = f"{label}_{cost}"
    ledger = LOCAL / f"LEDGER_{name}.jsonl.gz"
    export = LOCAL / f"NAV_USD_FX_KEYS_{name}.csv.gz"
    fills = 0
    with (ledger.open("wb") as raw, export.open("wb") as usd,
          GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=5, mtime=0) as orders,
          GzipFile(filename="", mode="wb", fileobj=usd, compresslevel=5, mtime=0) as packed,
          TextIOWrapper(packed, encoding="utf-8", newline="") as fx):
        csv = writer(fx, lineterminator="\n")
        csv.writerow(("account", "valuation_date_us", "nav_currency", "nav_zero_usd", "nav_net_usd",
                      "usd_net_total_index", "fx_pair", "fx_date_key", "fx_value", "fx_alignment_status"))

        def account(name, *, exclude=None, caps=None):
            nonlocal fills
            bench = name in BENCHMARKS
            model = name.split("__EXCLUDE__")[0]
            band = model in ("INV_BAND", "COV_BAND")
            policy = None if bench else strategy(model, month_info, excluded=exclude, caps=caps)
            rows = replay(name if bench else "prototype", SCENARIOS[cost], *args,
                          policy=policy, rebalance_calendar=monthly, allocation=MonthlyBand() if band else None)
            allowed = (name,) if bench else tuple(s for s in HISTORICAL if s != exclude)
            audit = audit_daily(rows, panel, context, allowed)
            stats0 = stats(rows, year_span(rows[0]["day"], rows[-1]["day"].year))
            stats0["filled_orders"] = sum(f["shares"] != 0 for r in rows for f in r["executions"])
            fills += stats0["filled_orders"]
            for row in rows:
                d = row["day"]
                if any(s not in context[d]["eligible"] for s in set(row["positions"]) | set(row["targets"])) and not bench:
                    raise ValueError(f"ineligible symbol in historical account: {name} {d}")
            raw_rows = [json.loads(serialize(r)) for r in rows]
            cash, proof = expected_cash_rows(raw_rows, stats0, start=min(context), market_days=len(context), symbols=allowed)
            valuations, interest = overlay(cash, curve, lambda _: None)
            nav = {k: {row["day"]: row["nav"] for row in valuations[k]} for k in ("zero","net")}
            measures = {k: {"slices": summarize_windows(path), "risk": path_statistics(path)} for k, path in nav.items()}
            if stats0["cagr"] != measures["zero"]["slices"]["full"]["cagr"]:
                raise ValueError("original zero-interest account does not match reconstructed value path")
            if name in legacy:
                expected = legacy[name]
                if len(rows) != len(expected):
                    raise ValueError("predecessor calendar did not match")
                for r, raw in zip(rows, raw_rows, strict=True):
                    old_day = r["day"].isoformat()
                    actual = (r["nav"], r["nav"] if bench else nav["net"][r["day"]], raw["positions"], raw["executions"])
                    if actual != expected[old_day]:
                        raise ValueError(f"exact restart parity failed: {name} {old_day}")
            for r in rows:
                d = r["day"]
                orders.write(serialize({"account": name, "nav_net": nav["net"][d], **r}))
                csv.writerow((name,d,"USD",r["nav"],nav["net"][d],nav["net"][d] / CAPITAL,"USD/TWD",d,"UNKNOWN",
                              "US_SESSION_KEY_ONLY; MATCH_COMMON_CLOSE_EXTERNALLY"))
            results[name] = {"performance": measures, "stock": stats0,
                             "net_interest_by_year": {year: item["net_interest"] for year,item in interest.items()},
                             "contribution": contribution(rows, nav["net"], spy_move, events),
                             "legacy_daily_parity": name in legacy,
                             "band_skipped_months": sum(r.get("allocation", {}).get("skipped_month", False)
                                                        for r in rows if r["day"] in monthly)}
            settlements[name] = {**audit, "cash_bridge": proof}
            end = measures["net"]["slices"]["full"]
            print(label,cost,name,f"{end['cagr']:.3%}",f"{end['mdd']:.3%}",flush=True)
            return rows

        for arm in ARMS:
            rows = account(arm)
            schedules[arm] = risk_schedule(rows, month_info, context)
            account("PIT_MATCH_" + arm, caps={d: r["scale"] for d,r in schedules[arm].items()})
        account("EQUAL_MONTHLY")
        account("ETF_HALF")
        for b in BENCHMARKS:
            account(b)
        if label == "LONG":
            if stress_names is None:
                stress_names = {}
                for arm in ARMS:
                    contribution_by_name = results[arm]["contribution"]["total"]
                    ranking = sorted(HISTORICAL, key=lambda s: (-contribution_by_name[s], s))
                    stress_names[arm] = tuple(ranking[:2])
            for arm in ARMS:
                for symbol in stress_names[arm]:
                    account(f"{arm}__EXCLUDE__{symbol}", exclude=symbol)
    return {"accounts": results, "cash_and_execution_audit": settlements,  "pit_risk_schedules": {name: {d.isoformat(): row for d, row in items.items()}
                                                  for name, items in schedules.items()},
            "common_event_calendar": events, "days_per_account": len(context), "number_of_fills": fills,
            "ledger": {"file": ledger.name, "sha256": digest(ledger), "rows": len(context)*len(results)},
            "fx_export": {"file": export.name, "sha256": digest(export), "rows": len(context)*len(results)}}, stress_names


def run():
    if digest(ARCHIVE) != ARCHIVE_SHA256:
        raise ValueError("verified adjusted archive changed")
    previous, previous_sha = checked_json(PREVIOUS)
    reduction, _ = checked_json(REDUCTION)
    if previous["holdout_2026_opened"] or reduction["holdout_2026_opened"]:
        raise ValueError("sealed predecessor data inadmissible")
    hashes = {name: digest(BROKER / name) for name in reduction["bank_calendar_sha256"]}
    if hashes != reduction["bank_calendar_sha256"]:
        raise ValueError("historical banking calendar changed")
    curve, early_sha = early_curve()
    sessions, panel, full, lawful, prefilter = prepare_market()
    monthly = fixed_calendar(tuple(full), "month")
    snapshots = month_inputs(sessions, panel, full, monthly)
    restarted = {d: info for d,info in full.items() if d >= COMMON}
    common_first = next(d for d in monthly if full[d]["eligible"] == HISTORICAL)
    all_seven = {d: info for d, info in full.items() if d >= common_first}
    bank = bank_calendar(BROKER)
    LOCAL.mkdir(parents=True, exist_ok=True)
    bounds = {s: {"archive_first": prefilter[s], "legal_first_bar": min(bars), "last_bar": max(bars),
                  "available_bars": len(bars),
                  "first_eligible_review": next((d for d in monthly if s in full[d]["eligible"]), None)}
              for s, bars in lawful.items()}
    bounds["SPCX"] = {"status":"EXCLUDED_NO_ELIGIBLE_ISSUER", "first_eligible_review":None}
    data = {"holdout_2026_opened":False,"archive_sha256":ARCHIVE_SHA256,"bank_calendar_sha256":hashes,
            "early_treasury_sha256":early_sha,"predecessor_metrics_sha256":previous_sha,
            "eligible_history":bounds,"first_session":min(full),"last_session":max(full),
            "last_execution_day":last_execution_day(sessions,bank),"all_seven_start":common_first,"costs":{}}
    selected = None
    for cost in COSTS:
        legacy, legacy_sha = legacy_daily(cost,previous)
        main, selected = run_block(cost,"LONG",sessions,panel,full,bank,curve,snapshots,{},selected)
        common, _ = run_block(cost,"RESTART_2022",sessions,panel,restarted,bank,curve,snapshots,legacy,None)
        maximal, _ = run_block(cost,"ALL_SEVEN",sessions,panel,all_seven,bank,curve,snapshots,{},None)
        old_static = {"RISK_MATCH_INV_BAND","RISK_MATCH_COV_BAND"}
        old_stats = {name: previous["accounts"][cost]["arms"][name]["net"] for name in sorted(old_static)}
        data["costs"][cost] = {"long":main,"restart":common,"all_seven":maximal,"prior_full_sample_vol_match":old_stats,
                               "prior_verified_ledger_sha256":legacy_sha}
    data["stress_top_positive_contributors"] = selected
    (LOCAL / "METRICS.json").write_bytes(serialize(data))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--turn-id")
    modes.add_argument("--reproduce-closed", action="store_true")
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
