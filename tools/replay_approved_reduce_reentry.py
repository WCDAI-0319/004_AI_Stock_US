"""Replay the frozen 004 timing comparison on the original approved universe."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal as D
from gzip import GzipFile
from hashlib import sha256
import json
from statistics import mean

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_fixed_approved import (
    APPROVED, ARCHIVE, ARCHIVE_SHA256, ARMS, BENCHMARKS, BROKER, COSTS, END,
    HISTORICAL, ROOT, START, bank_calendar, digest, fixed_calendar, last_execution_day,
    make_policy, prices_and_context,
)
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, replay, serialize, stats

TASK = "us-approved-universe-reduce-reentry-20261119"
OUT = ROOT / "RESULTS" / TASK
LOCAL = ROOT / "DATA" / "local" / TASK
PREVIOUS = ROOT / "RESULTS" / "us-fixed-approved-position-sizing-20261119" / "METRICS.json"
ZERO, HALF, ONE = D(0), D(".5"), D(1)
ARMS_2X2 = {
    "FULL_IMMEDIATE": (ZERO, False),
    "HALF_IMMEDIATE": (HALF, False),
    "FULL_STAGED": (ZERO, True),
    "HALF_STAGED": (HALF, True),
}
BASE_FIELDS = (
    "cagr", "mdd", "end_nav", "cash_ratio", "yearly_two_way_turnover", "orders",
    "commission", "section31", "slippage",
)


def make_timing_policy(retained, staged, *, matched=False):
    states = dict.fromkeys(HISTORICAL, "NEW")
    weights, trace = {}, {}

    def policy(day, info, previous, positions, review):
        nonlocal weights, trace
        if review:
            budgets = info["inverse_vol"]
            total = sum(budgets.values())
            fractions = {}
            for symbol in HISTORICAL:
                prior = states[symbol]
                if not info["trends"][symbol]:
                    if prior != "NEW":
                        states[symbol] = "WEAK"
                    fractions[symbol] = ZERO if prior == "NEW" else retained
                elif staged and prior == "WEAK":
                    states[symbol] = "CONFIRMING"
                    fractions[symbol] = HALF
                else:
                    states[symbol] = "ACTIVE"
                    fractions[symbol] = ONE
            weights = {s: budgets[s] / total * f for s, f in fractions.items() if f}
            exposure = sum(weights.values(), ZERO)
            if matched and exposure:
                weights = {s: budgets[s] / total * exposure for s in HISTORICAL}
            trace = {"signal_fraction": fractions, "state": states.copy(), "target_exposure": exposure}
        return tuple(weights), {}, weights, trace

    return policy


def make_fixed_policy():
    weights = {}

    def policy(day, info, previous, positions, review):
        nonlocal weights
        if review:
            budgets = info["inverse_vol"]
            total = sum(budgets.values())
            weights = {s: weight / total * D(".75") for s, weight in budgets.items()}
        return tuple(weights), {}, weights, {}

    return policy


def account_metrics(rows):
    result = stats(rows, 4)
    fills = [fill for row in rows for fill in row["executions"] if fill["shares"]]
    result["filled_orders"] = len(fills)
    result["buy_fills"] = sum(fill["shares"] > 0 for fill in fills)
    result["sell_fills"] = sum(fill["shares"] < 0 for fill in fills)
    result["avg_target_exposure"] = mean(sum(row["targets"].values(), ZERO) for row in rows)
    result["calmar"] = result["cagr"] / abs(result["mdd"]) if result["mdd"] else None
    index = {row["day"]: i for i, row in enumerate(rows)}
    trough = result["trough"]
    endpoint = result["recovery"] or rows[-1]["day"]
    result["trough_to_recovery_or_end_sessions"] = index[endpoint] - index[trough] if trough else None
    result["annual_returns"] = {
        str(year): stats([r for r in rows if r["day"].year == year], 1)["net_return"]
        for year in range(START.year, END.year + 1)
    }
    return result


def audit_daily(rows, panel, context, allowed):
    settled, nav = CAPITAL, CAPITAL
    shares, pending = {}, []
    fills = Counter()
    purchases_posting_before_market = 0
    lowest_buying_power = CAPITAL
    if len(rows) != len(context):
        raise ValueError("daily account is incomplete")
    for row, (day, info) in zip(rows, context.items(), strict=True):
        if not (row["day"] == day and row["asof"] < day <= END and row["prior_nav"] == nav):
            raise ValueError(f"invalid account time or opening NAV: {day}")
        if (set(row["positions"] | row["targets"] | row["target_shares"]) - set(allowed)
                or sum(row["targets"].values(), ZERO) > D("1.000000000000000001")):
            raise ValueError(f"out-of-scope or excess target: {day}")
        postings = defaultdict(lambda: ZERO)
        for due, amount in pending:
            if due <= day:
                postings[due] += amount
                settled += amount
        pending = [(due, amount) for due, amount in pending if due > day]
        opening_power = settled + sum((min(ZERO, a) for _, a in pending), ZERO)
        if (dict(row["postings"]) != postings or row["opening_buying_power"] != opening_power
                or opening_power < ZERO or sum(t["reserve"] for t in row["tickets"]) > opening_power):
            raise ValueError(f"opening cash, postings or reservations fail: {day}")
        for fill in row["executions"]:
            fills[fill["status"]] += 1
            q, s = fill["shares"], fill["symbol"]
            if q:
                if (s not in allowed or type(q) is not int
                        or day >= min(fill["market_due"], fill["bank_due"])
                        or (q < 0 and fill["bank_due"] < fill["market_due"])
                        or fill["bank_amount"] != -q * fill["price"] - fill["fee"] or fill["matched"]):
                    raise ValueError(f"invalid cash or shares for filled trade: {day} {s}")
                purchases_posting_before_market += q > 0 and fill["bank_due"] < fill["market_due"]
                shares[s] = shares.get(s, 0) + q
                pending.append((fill["bank_due"], fill["bank_amount"]))
        invested = sum((q * panel[s][info["i"]].close for s, q in shares.items()), ZERO)
        nav = settled + sum((a for _, a in pending), ZERO) + invested
        buying_power = settled + sum((min(ZERO, a) for _, a in pending), ZERO)
        if (shares != row["positions"] or min(shares.values(), default=0) < 0 or buying_power < ZERO
                or settled != row["cash"] or Counter(pending) != Counter(row["pending"]) or nav != row["nav"]
                or invested / nav != row["exposure"] or buying_power != row["buying_power"]):
            raise ValueError(f"independent closing bridge failed: {day}")
        lowest_buying_power = min(lowest_buying_power, buying_power)
    return {
        "daily_rows": len(rows), "fills_by_status": dict(fills),
        "purchases_posting_before_market": purchases_posting_before_market,
        "min_buying_power": lowest_buying_power, "final_settled_cash": settled,
        "final_pending_count": len(pending), "final_pending_amount": sum((a for _, a in pending), ZERO),
        "final_nav": nav, "final_positions": shares, "cash_and_share_bridge": "PASS",
    }


def drawdown_events(panel, context):
    dates = list(context)
    prices = [bar.close for bar in panel["SPY"]]
    previous_under, next_free = False, 0
    events = []
    for j, day in enumerate(dates):
        decision = context[day]["i"]
        mark, peak = prices[decision - 1], max(prices[decision - 63:decision])
        under = mark / peak - ONE <= D("-.10")
        if under and not previous_under and j >= next_free:
            end = j + 19 if j + 19 < len(dates) else None
            if end is None:
                trough = None
            else:
                trough = min(range(j, end + 1), key=lambda k: prices[context[dates[k]]["i"]])
            events.append((j, trough, end, mark / peak - ONE))
            next_free = j + 20
        previous_under = under
    return events


def event_comparison(snapshot, events, panel, context):
    dates = list(context)
    prices = [bar.close for bar in panel["SPY"]]
    result = []
    for start, trough, end, prior_drawdown in events:
        event = dict(start=dates[start], prior_drawdown=prior_drawdown,
                     trough=dates[trough] if trough is not None else None,
                     end=dates[end] if end is not None else None)
        if end is None:
            event.update(status="UNKNOWN_INCOMPLETE_WINDOW", accounts={})
        else:
            event["status"] = "COMPLETE"
            first = context[dates[start]]["i"] - 1
            last, low = (context[dates[k]]["i"] for k in (end, trough))
            event["spy_index_return"] = prices[last] / prices[first] - ONE
            event["spy_index_rebound"] = prices[last] / prices[low] - ONE
            event["accounts"] = {
                name: {
                    "event_return": values[end]["nav"] / values[start]["prior_nav"] - ONE,
                    "rebound_return": values[end]["nav"] / values[trough]["nav"] - ONE,
                    "rebound_exposure": mean(r["exposure"] for r in values[trough:end + 1]),
                }
                for name, values in snapshot.items()
            }
        result.append(event)
    return result


def paired_differences(metrics):
    fields = ("cagr", "mdd", "avg_exposure", "yearly_two_way_turnover",
              "commission", "section31", "slippage")
    pairs = {
        "HALF_VS_FULL_IMMEDIATE": ("HALF_IMMEDIATE", "FULL_IMMEDIATE"),
        "HALF_VS_FULL_STAGED": ("HALF_STAGED", "FULL_STAGED"),
        "STAGED_VS_IMMEDIATE_FULL": ("FULL_STAGED", "FULL_IMMEDIATE"),
        "STAGED_VS_IMMEDIATE_HALF": ("HALF_STAGED", "HALF_IMMEDIATE"),
    }
    pairs.update({f"{arm}_VS_{reference}": (arm, reference) for arm in ARMS_2X2
                  for reference in ("VOL_SIZING", "FIXED_75", f"CASH_MATCH_{arm}")})
    deltas = {name: {field: metrics[left][field] - metrics[right][field] for field in fields}
              for name, (left, right) in pairs.items()}
    deltas["HALF_AND_STAGED_INTERACTION"] = {
        field: deltas["STAGED_VS_IMMEDIATE_HALF"][field] - deltas["STAGED_VS_IMMEDIATE_FULL"][field]
        for field in fields
    }
    return deltas


def check_baseline(name, metrics, published):
    if json.loads(serialize({field: metrics[field] for field in (*BASE_FIELDS, "annual_returns")})) != published:
        raise ValueError(f"published baseline mismatch: {name}")


def run():
    if digest(ARCHIVE) != ARCHIVE_SHA256:
        raise ValueError("historical archive hash mismatch")
    bank_sources = json.loads((ROOT / "RESULTS" / BROKER.name / "SOURCES.json").read_bytes())["broker_inputs"]
    bank_hashes = {}
    for year in range(2017, END.year + 1):
        name = f"tw-{year}.csv"
        bank_hashes[name] = digest(BROKER / name)
        if bank_hashes[name] != bank_sources[name]["sha256"]:
            raise ValueError(f"bank calendar hash mismatch: {name}")
    published = json.loads(PREVIOUS.read_bytes())
    if published["price_archive_sha256"] != ARCHIVE_SHA256 or published["bank_calendar_sha256"] != bank_hashes:
        raise ValueError("baseline source identities differ")
    sessions, panel, context = prices_and_context()
    bank = bank_calendar(BROKER)
    execution_end = last_execution_day(sessions, bank)
    args = (sessions, panel, bank, {}, {min(context): {}}, HISTORICAL, context, {}, execution_end)
    calendar = fixed_calendar(tuple(context), "month")
    events = drawdown_events(panel, context)
    result = dict(approved_universe=APPROVED, active_symbols=HISTORICAL, first_session=min(context),
                  last_session=max(context), last_executable_day=execution_end, warmup_first=min(sessions),
                  trade_dates=len(context), monthly_review_dates=len(calendar), original_metrics_sha256=sha256(PREVIOUS.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                  price_archive_sha256=ARCHIVE_SHA256, bank_calendar_sha256=bank_hashes,
                  holdout_2026_opened=False, spcx_historical_status="NOT_ELIGIBLE",
                  universe_chosen_retrospectively=True, accounts={}, audits={}, selloff_events={}, contrasts={})
    LOCAL.mkdir(parents=True, exist_ok=True)
    for cost in COSTS:
        baseline = {name: make_policy(*arm) for name, arm in ARMS.items()}
        variants = {name: make_timing_policy(*arm) for name, arm in ARMS_2X2.items()}
        controls = {f"CASH_MATCH_{name}": make_timing_policy(*arm, matched=True)
                    for name, arm in ARMS_2X2.items()}
        policies = baseline | variants | controls | {"FIXED_75": make_fixed_policy()} | dict.fromkeys(BENCHMARKS)
        metrics, audits, snapshot = {}, {}, {}
        file = LOCAL / f"DAILY_{cost}.jsonl.gz"
        with file.open("wb") as raw, GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=5) as saved:
            for name, policy in policies.items():
                rows = replay(name if name in BENCHMARKS else "prototype", SCENARIOS[cost], *args,
                              policy=policy, rebalance_calendar=calendar)
                audits[name] = audit_daily(rows, panel, context, (name,) if name in BENCHMARKS else HISTORICAL)
                metrics[name] = account_metrics(rows)
                if name in published["accounts"][cost]:
                    check_baseline(name, metrics[name], published["accounts"][cost][name])
                snapshot[name] = [{key: row[key] for key in ("nav", "prior_nav", "exposure", "targets")}
                                  for row in rows]
                for row in rows:
                    saved.write(serialize({"account": name, **row}))
                print(f"{cost} {name}: {metrics[name]['cagr']:.4%} CAGR, {metrics[name]['mdd']:.4%} MDD", flush=True)
        if snapshot["VOL_AND_TREND"] != snapshot["FULL_IMMEDIATE"]:
            raise ValueError("original monthly full exit and identical arm diverged")
        for name in ARMS_2X2:
            for arm, control in zip(snapshot[name], snapshot[f"CASH_MATCH_{name}"], strict=True):
                if abs(sum(arm["targets"].values(), ZERO) - sum(control["targets"].values(), ZERO)) > D("1e-24"):
                    raise ValueError(f"matched control target exposure differs: {name}")
        result["accounts"][cost], result["audits"][cost] = metrics, audits
        result["contrasts"][cost] = paired_differences(metrics)
        result["selloff_events"][cost] = event_comparison(snapshot, events, panel, context)
        result.setdefault("daily_ledgers", {})[cost] = {
            "file": file.name, "sha256": digest(file), "rows": len(context) * len(policies),
        }
    result["baseline_parity"] = "14 exact; full immediate daily parity at both costs"
    (LOCAL / "METRICS.json").write_bytes(serialize(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_mutually_exclusive_group(required=True)
    commands.add_argument("--turn-id", help="Original C11 Desktop turn required during research")
    commands.add_argument("--reproduce-closed", action="store_true", help="Repeat the filed historical comparison")
    args = parser.parse_args()
    if args.turn_id:
        before = verify_dispatch(OUT / "STATE.md", args.turn_id)
        (OUT / "NATIVE_START.json").write_bytes(serialize(before))
    elif not str(fields(OUT / "STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed research required for this reproduction mode")
    run()
    if args.turn_id:
        after = verify_dispatch(OUT / "STATE.md", args.turn_id)
        (OUT / "NATIVE_READBACK.json").write_bytes(serialize(after))


if __name__ == "__main__":
    main()
