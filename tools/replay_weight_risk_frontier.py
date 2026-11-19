"""Compare approved-universe weight and trading-band rules on a paired cash ledger."""
import argparse
from collections import defaultdict
from decimal import Decimal as D
from gzip import GzipFile
import json
from math import log
from statistics import correlation, covariance, mean

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_reduce_reentry import BASE_FIELDS, account_metrics, audit_daily, check_baseline
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day, make_policy, prices_and_context,
)
from tools.replay_idle_cash_carry import RATE_SHA, expected_cash_rows, load_curve, overlay, performance
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS, replay, serialize
from tools.replay_portfolio_discovery import window
from tools.replay_portfolio_risk_cycle import (
    checked_json, common_events, market_signals, make_scaled_policy, path_statistics, risk_path,
)

TASK = "us-approved-universe-weight-risk-frontier-20261119"
OUT = ROOT / "RESULTS" / TASK
LOCAL = ROOT / "DATA" / "local" / TASK
PREDECESSOR = ROOT / "RESULTS" / "us-approved-universe-portfolio-risk-cycle-20261119" / "METRICS.json"
PRIOR = ROOT / "RESULTS" / "us-approved-universe-reduce-reentry-20261119" / "METRICS.json"
ZERO, ONE = D(0), D(1)
FLOOR, CEILING, BAND = D(".05"), D(".30"), D(".03")
COV_DAYS = 126
EXPERIMENTS = ("INV_MONTHLY", "INV_BAND", "COV_MONTHLY", "COV_BAND")


def bounded_projection(values):
    floor, ceiling = float(FLOOR), float(CEILING)
    lo, hi = min(values) - ceiling, max(values) - floor
    for _ in range(48):
        shift = (lo + hi) / 2
        weights = [min(ceiling, max(floor, value - shift)) for value in values]
        if sum(weights) > 1:
            lo = shift
        else:
            hi = shift
    return weights


def minimum_variance(matrix, *, symbols=HISTORICAL):
    n = len(symbols)
    curvature = max(sum(abs(x) for x in row) for row in matrix)
    if curvature <= 0:
        raise ValueError("covariance needs positive sample variation")
    weights = [1.0 / n] * n
    for _ in range(2400):
        projected = bounded_projection(
            [weight - sum(x * y for x, y in zip(row, weights, strict=True)) / curvature
             for weight, row in zip(weights, matrix, strict=True)]
        )
        if max(abs(a - b) for a, b in zip(weights, projected)) < 1e-11:
            break
        weights = projected
    else:
        raise ValueError("bounded minimum-variance projection did not converge")
    result = [min(CEILING, max(FLOOR, D(str(w)).quantize(D(".000000000001")))) for w in projected]
    residual = ONE - sum(result, ZERO)
    for index, weight in enumerate(result):
        if FLOOR <= weight + residual <= CEILING:
            result[index] += residual
            break
    if sum(result, ZERO) != ONE:
        raise ValueError("rounded long-only weights did not sum to one")
    return dict(zip(symbols, result, strict=True))


def forecast_weights(panel, context, monthly, sessions):
    forecasts = {}
    for day in monthly:
        i = context[day]["i"]
        returns = []
        for name in HISTORICAL:
            past = panel[name][i - COV_DAYS - 1:i]
            if len(past) != COV_DAYS + 1:
                raise ValueError(f"only completed 126 returns may inform {day}")
            returns.append([log(float(b.close / a.close)) for a, b in zip(past, past[1:])])
        matrix = [[covariance(a, b) * (1 if j == k else .5) for k, b in enumerate(returns)]
                  for j, a in enumerate(returns)]
        diagonal = [[value if j == k else 0.0 for k, value in enumerate(row)]
                    for j, row in enumerate(matrix)]
        chosen = minimum_variance(matrix)
        diag = minimum_variance(diagonal)
        qqq, smh = (HISTORICAL.index(name) for name in ("QQQ", "SMH"))
        forecasts[day] = {
            "asof": sessions[i - 1], "window_first_close": sessions[i - COV_DAYS - 1],
            "weights": chosen, "diagonal_only_weights": diag,
            "diagonal_weight_distance": sum(abs(chosen[s] - diag[s]) for s in HISTORICAL) / 2,
            "qqq_smh_return_correlation": correlation(returns[qqq], returns[smh]),
        }
    return forecasts


class MonthlyBand:
    def __init__(self):
        self.skipped = False
        self.drift = None

    def plan(self, day, info, positions, desired, weights, nav, buying_power, refresh):
        if refresh:
            self.drift = max(abs(positions.get(s, 0) * info["marks"][s] / nav - weight)
                             for s, weight in weights.items())
            self.skipped = self.drift <= BAND
        return positions.copy() if self.skipped else desired

    def observe(self, day, tickets, fills, remaining):
        if self.skipped and (tickets or fills):
            raise ValueError("a skipped rebalance emitted an equity order")
        return {"skipped_month": self.skipped, "review_drift": self.drift}


def covariance_policy(forecasts):
    weights = {}

    def policy(day, info, previous, positions, review):
        nonlocal weights
        if review:
            weights = forecasts[day]["weights"]
        return tuple(weights), {}, weights, {}

    return policy


def half_windows(navs):
    opening = CAPITAL
    result = {}
    for start in (2022, 2024):
        rows = [{"day": day, "nav": value} for day, value in navs.items() if start <= day.year <= start + 1]
        result[f"{start}-{start+1}"] = window(rows, opening, 2)
        opening = rows[-1]["nav"]
    return result


def concentration_and_capacity(rows, panel, context):
    etf, participation = [], []
    for row in rows:
        i = context[row["day"]]["i"]
        etf.append(sum(row["positions"].get(s, 0) * panel[s][i].close for s in ("QQQ", "SMH")) / row["nav"])
        for fill in row["executions"]:
            if fill["shares"]:
                participation.append(abs(fill["shares"]) / context[row["day"]]["adv"][fill["symbol"]])
    return {
        "etf_share_of_nav_avg": mean(etf), "etf_share_of_nav_max": max(etf),
        "max_order_fill_div_prior_20d_adv": max(participation, default=ZERO),
        "mean_fill_div_prior_20d_adv": mean(participation) if participation else ZERO,
        "capacity_miss": sum(f["status"] == "CAPACITY_MISS" for row in rows for f in row["executions"]),
        "partial_fills": sum(f["status"] == "PARTIAL" for row in rows for f in row["executions"]),
        "limit_miss": sum(f["status"] == "LIMIT_MISS" for row in rows for f in row["executions"]),
        "etf_underlying_holdings_overlap": "UNKNOWN",
    }


def pair_effects(accounts):
    comparisons = {
        "CORRELATION_AT_MONTHLY": ("COV_MONTHLY", "INV_MONTHLY"),
        "CORRELATION_WITH_BAND": ("COV_BAND", "INV_BAND"),
        "BAND_AT_INVERSE": ("INV_BAND", "INV_MONTHLY"),
        "BAND_AT_COVARIANCE": ("COV_BAND", "COV_MONTHLY"),
    }
    comparisons.update({f"{arm}_VS_RISK_MATCH": (arm, f"RISK_MATCH_{arm}") for arm in EXPERIMENTS[1:]})
    result = {}
    for label in ("zero", "net"):
        def difference(left, right):
            a, b = accounts[left], accounts[right]
            return {"cagr": a[label]["cagr"] - b[label]["cagr"], "mdd": a[label]["mdd"] - b[label]["mdd"],
                    "volatility": a["risk"][label]["volatility"] - b["risk"][label]["volatility"],
                    "turnover": a["stock"]["yearly_two_way_turnover"] - b["stock"]["yearly_two_way_turnover"],
                    "exposure": a["stock"]["avg_exposure"] - b["stock"]["avg_exposure"]}

        values = {name: difference(*pair) for name, pair in comparisons.items()}
        values["INTERACTION"] = {k: v - values["BAND_AT_INVERSE"][k]
                                 for k, v in values["BAND_AT_COVARIANCE"].items()}
        result[label] = values
    return result


def run():
    if digest(ARCHIVE) != ARCHIVE_SHA256:
        raise ValueError("verified price archive changed")
    earlier, earlier_sha = checked_json(PREDECESSOR)
    prior, prior_sha = checked_json(PRIOR)
    if earlier["holdout_2026_opened"] or prior["holdout_2026_opened"]:
        raise ValueError("sealed predecessors cannot be used")
    bank_hashes = {name: digest(BROKER / name) for name in prior["bank_calendar_sha256"]}
    if bank_hashes != prior["bank_calendar_sha256"]:
        raise ValueError("historical bank calendar changed")
    sessions, panel, context = prices_and_context()
    monthly = fixed_calendar(tuple(context), "month")
    forecasts = forecast_weights(panel, context, monthly, sessions)
    signals, _ = market_signals()
    reference_state = risk_path(signals, D(".75"), 5)
    bank = bank_calendar(BROKER)
    args = (sessions, panel, bank, {}, {min(context): {}}, HISTORICAL, context, {}, last_execution_day(sessions, bank))
    curve = load_curve()
    LOCAL.mkdir(parents=True, exist_ok=True)
    out = {"holdout_2026_opened": False, "first_session": min(context), "last_session": max(context),
           "starting_usd": CAPITAL, "archive_sha256": ARCHIVE_SHA256, "bank_calendar_sha256": bank_hashes,
           "previous_metrics_sha256_lf": earlier_sha, "earlier_source_metrics_sha256_lf": prior_sha,
           "carry_rate_sha256": RATE_SHA, "covariance_months": {str(k): v for k, v in forecasts.items()},
           "accounts": {}}
    for cost in COSTS:
        accounts, audit, series = {}, {}, defaultdict(dict)
        file = LOCAL / f"DAILY_{cost}.jsonl.gz"
        with file.open("wb") as stream, GzipFile(filename="", mode="wb", fileobj=stream,
                                                mtime=0, compresslevel=5) as saved:
            def evaluate(name, policy, band=False):
                is_benchmark = name in BENCHMARKS
                rows = replay(name if is_benchmark else "prototype", SCENARIOS[cost], *args,
                              policy=policy, rebalance_calendar=monthly, allocation=MonthlyBand() if band else None)
                allowed = (name,) if is_benchmark else HISTORICAL
                stock = account_metrics(rows)
                audit[name] = audit_daily(rows, panel, context, allowed)
                reference = "VOL_SIZING" if name == "INV_MONTHLY" else name
                traces = {"zero": [{"day": r["day"], "nav": r["nav"]} for r in rows]}
                if reference in prior["accounts"][cost]:
                    expected = prior["accounts"][cost][reference]
                    check_baseline(name, stock, {k: expected[k] for k in (*BASE_FIELDS, "annual_returns")})
                if is_benchmark:
                    traces["net"] = traces["zero"]
                    simple = {k: stock[k] for k in ("cagr", "mdd", "end_nav")}
                    result = {"zero": simple, "net": simple}
                else:
                    carry, cash_audit = expected_cash_rows([json.loads(serialize(r)) for r in rows], stock)
                    traces, annual_cash = overlay(carry, curve, lambda _: None)
                    both = performance(traces, stock, annual_cash)
                    result = {k: both[k] for k in ("zero", "net")}
                    audit[name]["carry_cash_bridge"] = cash_audit

                if reference in earlier["accounts"][cost]["arms"]:
                    old = earlier["accounts"][cost]["arms"][reference]
                    if any(result[variant][k] != D(old[variant][k]) for variant in ("zero", "net")
                           for k in ("cagr", "mdd", "end_nav")):
                        raise ValueError(f"predecessor performance differs: {name}")
                if name in EXPERIMENTS:
                    for row in rows:
                        if abs(sum(row["targets"].values(), ZERO) - ONE) > D("1e-24"):
                            raise ValueError("experiment did not preserve 100% raw target exposure")

                result.update(stock=stock, risk={}, halves={}, annual_pnl={}, holdings=concentration_and_capacity(rows, panel, context),
                              skipped_rebalances=[r["day"] for r in rows if band and r["day"] in monthly
                                                   and r["allocation"]["skipped_month"]])
                for k in ("zero", "net"):
                    navs = {r["day"]: r["nav"] for r in traces[k]}
                    series[k][name] = navs
                    result["risk"][k] = path_statistics(navs)
                    result["halves"][k] = half_windows(navs)
                    year_end = {str(y): max(d for d in navs if d.year == y) for y in range(2022, 2026)}
                    levels = [CAPITAL, *[navs[d] for d in year_end.values()]]
                    result["annual_pnl"][k] = dict(zip(year_end, (b-a for a,b in zip(levels,levels[1:])), strict=True))
                for r in rows:
                    saved.write(serialize({"account": name, "net_nav": series["net"][name][r["day"]], **r}))
                accounts[name] = result
                print(cost, name, f"{result['net']['cagr']:.3%}", f"{result['net']['mdd']:.3%}",
                      f"{stock['avg_exposure']:.3%}", flush=True)

            evaluate("INV_MONTHLY", make_policy(True, False))
            evaluate("INV_BAND", make_policy(True, False), band=True)
            evaluate("COV_MONTHLY", covariance_policy(forecasts))
            evaluate("COV_BAND", covariance_policy(forecasts), band=True)
            evaluate("EQUAL_MONTHLY", make_policy(False, False))
            evaluate("75_CONFIRM", make_scaled_policy(lambda day: reference_state[day]["scale"]))
            for b in BENCHMARKS:
                evaluate(b, None)
            for arm in EXPERIMENTS[1:]:
                ratio = D(str(accounts[arm]["risk"]["zero"]["volatility"] /
                              accounts["INV_MONTHLY"]["risk"]["zero"]["volatility"]))
                cap = min(ONE, ratio)
                matched = f"RISK_MATCH_{arm}"
                evaluate(matched, make_scaled_policy(lambda day: cap))
                accounts[matched]["static_target"] = cap

        # The shared event function identifies its aligned timeline through VOL_SIZING.
        event_series = {variant: {**paths, "VOL_SIZING": paths["INV_MONTHLY"]} for variant, paths in series.items()}
        events = common_events(prior["selloff_events"][cost], event_series)
        out["accounts"][cost] = {"arms": accounts, "audit": audit, "effects": pair_effects(accounts),
                                 "common_market_events": events,
                                 "ledger": {"file": file.name, "sha256": digest(file), "rows": len(context)*len(accounts)}}
    (LOCAL / "METRICS.json").write_bytes(serialize(out))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--turn-id")
    mode.add_argument("--reproduce-closed", action="store_true")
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
