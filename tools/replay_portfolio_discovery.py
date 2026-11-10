"""Reproduce the C1 ETF discovery accounts from frozen 004 proxy inputs."""
import argparse
from datetime import date
from collections import defaultdict
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
from statistics import mean

from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, load_prices
from tools.replay_forward_pool import audit_settlement, last_execution_day
from tools.replay_fubon_buying_power import BrokerExecution, plain
from tools.replay_g_downside_gate import COSTS, annual_detail, compare, daily_economics
from tools.replay_g_etf_priority import prepare
from tools.replay_gim_satellite import BREADTH, ONE, ZERO, replay
from tools.replay_gim_timing import ARCHIVE, inputs
from tools.replay_joint_extrema import drawdown

TASK = "us-c1-autonomous-portfolio-discovery-20261110"
UNLEVERED = ("SPY", "QQQ", "SMH", "SOXX", "IWM", "EFA", "TLT", "GLD", *BREADTH)
LEVERAGED = ("TQQQ", "UPRO", "SOXL")
CANDIDATE_ETFS = UNLEVERED + LEVERAGED


def fingerprint(data):
    return hashlib.sha256(json.dumps(plain(data), sort_keys=True).encode()).hexdigest()


def load_data():
    sessions, _, _, bank, frozen, _, _ = prepare()
    _, original_panel, quarters, pool, _, _, _, broker = inputs()
    # Verify each symbol individually so a failed exploratory product is visible.
    panel, coverage = {}, {}
    expected = [day.strftime("%Y%m%d") for day in sessions]
    for symbol in CANDIDATE_ETFS:
        try:
            prices = load_prices(ARCHIVE, {symbol: "20160104"})[symbol]
            if sorted(prices) != expected:
                raise ValueError("Daily sessions differ from reference calendar")
        except ValueError as error:
            coverage[symbol] = {"admitted": False, "reason": str(error)}
            continue
        panel[symbol] = [prices[d] for d in expected]
        coverage[symbol] = {"admitted": True, "sessions": len(expected),
                            "first": sessions[0], "last": sessions[-1]}
    if not set(UNLEVERED) <= panel.keys():
        raise ValueError(f"Missing fixed pool: {set(UNLEVERED) - panel.keys()}")
    return sessions, panel, bank, frozen, coverage, (original_panel, quarters, pool, broker)


def window(rows, opening, years):
    navs = [r["nav"] for r in rows]
    result = drawdown([r["day"] for r in rows], navs, opening)
    result.update(start_nav=opening, end_nav=navs[-1], net_return=navs[-1]/opening-ONE,
                  cagr=(navs[-1]/opening)**(ONE/years)-ONE)
    trough, recovery = result["trough"], result["recovery"]
    result["trough_to_recovery_calendar_days"] = (recovery-trough).days if recovery else None
    result["trough_to_end_if_unrecovered_days"] = (rows[-1]["day"]-trough).days if trough and not recovery else None
    return result


def account_summary(case, panel, sessions, index, commission, settlement):
    rows = case["daily"]
    economics = daily_economics(case, panel, sessions, index, commission)
    summary = window(rows, CAPITAL, 9)
    summary["subperiods"] = {
        f"{start}-{end}": window(
            [r for r in rows if start <= r["day"].year <= end],
            next(e["opening_nav"] for d, e in economics.items() if d.year == start), end-start+1)
        for start, end in ((2017, 2021), (2022, 2025))
    }
    summary["annual"] = annual_detail(case, economics)
    orders = {r["day"]: r for r in case["orders"]}
    notionals = defaultdict(lambda: ZERO)
    contribution = defaultdict(lambda: ZERO)
    turnover = defaultdict(lambda: ZERO)
    max_participation = defaultdict(lambda: ZERO)
    exposure = defaultdict(lambda: ZERO)
    previous = {}
    for row in rows:
        day = row["day"]
        i = index[day]
        for s, qty in previous.items():
            contribution[s] += qty * (panel[s][i].close - panel[s][i-1].close)
        for s, qty in row["positions"].items():
            exposure[s] += qty*panel[s][i].close / row["nav"]
        for fill in orders.get(day, {}).get("fills", ()):
            s, qty, price = fill["ticker"], fill["units"], fill["price"]
            bar = panel[s][i]
            contribution[s] += qty * (bar.close-price) - fill["fee"]
            gross = abs(qty)*price
            notionals[s] += gross
            turnover[day.year] += gross / orders[day]["open_nav"]
            recent = panel[s][i-20:i]
            dollar_volume_proxy = mean(b.close*b.volume for b in recent)
            max_participation[s] = max(max_participation[s], gross/dollar_volume_proxy)
        previous = row["positions"]
    if abs(sum(contribution.values()) - (summary["end_nav"]-CAPITAL)) > D("1e-18"):
        raise ValueError("Symbol contribution did not reconcile")
    for year, info in summary["annual"].items():
        annual_rows = [r for r in rows if r["day"].year == year]
        bounds = window(annual_rows, economics[annual_rows[0]["day"]]["opening_nav"], 1)
        info.update(bounds, two_way_turnover=turnover[year])
    annual_factors = {y: info["end_nav"]/info["start_nav"] for y, info in summary["annual"].items()}
    best_year = max(annual_factors, key=annual_factors.get)
    summary.update(
        sessions=len(rows), best_year=best_year, best_year_return=annual_factors[best_year]-ONE,
        best_year_removed_cagr=((summary["end_nav"]/CAPITAL)/annual_factors[best_year])**(ONE/8)-ONE,
        avg_exposure=mean(r["exposure"] for r in rows),
        avg_cash_weight=mean(ONE-r["exposure"] for r in rows),
        avg_available=mean(r["available"] for r in rows), avg_cash=mean(r["cash"] for r in rows),
        avg_unsettled=mean(r["unsettled"] for r in rows),
        avg_largest_position=mean(r["largest_direct"] for r in rows),
        max_largest_position=max(r["largest_direct"] for r in rows),
        avg_symbol_weights={s: v/len(rows) for s,v in sorted(exposure.items())},
        avg_annual_two_way_turnover=sum(turnover.values())/9,
        traded_notional=dict(notionals), max_trade_to_prior_adv20_proxy=dict(max_participation),
        symbol_net_pnl=dict(contribution), settlement_lags=dict(settlement),
        **{k: case[k] for k in ("tickets", "pending_buy", "commission", "section31", "slippage")})
    return summary, economics


def fixed_calendar(sessions, frequency):
    keys = {"month": lambda d: (d.year, d.month), "quarter": lambda d: (d.year, (d.month-1)//3),
            "initial": lambda d: 0}
    previous, calendar = None, {}
    for day in sessions:
        if day.year < 2017:
            continue
        current = keys[frequency](day)
        if previous != current:
            calendar[day] = None
        previous = current
    return calendar


def benchmark_specs(panel):
    specs = {s: ({s: ONE}, "initial") for s in CANDIDATE_ETFS if s in panel}
    specs["equal_pool"] = ({s: ONE/len(UNLEVERED) for s in UNLEVERED}, "quarter")
    specs["original_etf_70_30"] = ({"QQQ": D(".70"), **dict.fromkeys(("XLK","XLI","XLU"), D(".10"))}, "quarter")
    specs["soxx_70_30"] = ({"QQQ": D(".70"), "SOXX": D(".30")}, "quarter")
    specs["smh_70_30"] = ({"QQQ": D(".70"), "SMH": D(".30")}, "quarter")
    return specs


ROTATION_ETFS = ("SPY", "QQQ", "SMH", "SOXX", "IWM", "EFA", "TLT", "GLD")
TECH_GROUP = {"QQQ", "SMH", "SOXX"}


def prior_trend(panel, symbol, i):
    completed = panel[symbol][i-200:i]
    if i < 200 or len(completed) != 200:
        raise ValueError("Trend signal requires 200 completed sessions")
    return completed[-1].close > mean(bar.close for bar in completed)


def rotation_weights(panel, symbols, i):
    eligible = []
    for s in symbols:
        if prior_trend(panel, s, i):
            change = panel[s][i-1].close / panel[s][i-127].close - ONE
            if change > ZERO:
                eligible.append((change, s))
    weights = dict.fromkeys(symbols, ZERO)
    used_tech = False
    selected = 0
    for _, symbol in sorted(eligible, key=lambda pair: (-pair[0], pair[1])):
        if used_tech and symbol in TECH_GROUP:
            continue
        weights[symbol] = D(".5")
        used_tech = used_tech or symbol in TECH_GROUP
        selected += 1
        if selected == 2:
            break
    return weights


def trend_weights(panel, sleeves, i):
    return {s: weight if signal is None or prior_trend(panel, signal, i) else ZERO
            for s, (weight, signal) in sleeves.items()}


def strategy_specs(sessions, panel):
    month = fixed_calendar(sessions, "month")
    quarter = fixed_calendar(sessions, "quarter")
    index = {d: i for i, d in enumerate(sessions)}
    specs = {}
    for key, symbols in (("rotation", ROTATION_ETFS),
                         ("rotation_without_semis", tuple(s for s in ROTATION_ETFS if s not in {"SMH", "SOXX"}))):
        schedule, target = {}, None
        for d, i in index.items():
            if d in month:
                target = rotation_weights(panel, symbols, i)
            if target is not None:
                schedule[d] = target
        specs[key] = (month, schedule)
    specs["rotation_equal_control"] = (month, dict.fromkeys(
        (d for d in index if d.year >= 2017), dict.fromkeys(ROTATION_ETFS, ONE/len(ROTATION_ETFS))))
    sleeves = {
        "trend_70_30": {"QQQ": (D(".7"), "QQQ"), "SMH": (D(".3"), "SMH")},
        "trend_core_only": {"QQQ": (D(".7"), "QQQ"), "SMH": (D(".3"), None)},
        "trend_satellite_only": {"QQQ": (D(".7"), None), "SMH": (D(".3"), "SMH")},
        "trend_qqq": {"QQQ": (ONE, "QQQ")},
        "trend_tqqq": {"TQQQ": (ONE, "QQQ")},
        "fixed_qqq_tqqq": {"QQQ": (D(".7"), None), "TQQQ": (D(".3"), None)},
        "trend_qqq_tqqq": {"QQQ": (D(".7"), None), "TQQQ": (D(".3"), "QQQ")},
        "trend_smh": {"SMH": (ONE, "SMH")},
        "trend_soxl": {"SOXL": (ONE, "SMH")},
    }
    for key, weights in sleeves.items():
        if weights.keys() <= panel.keys():
            specs[key] = (quarter, {d: trend_weights(panel, weights, i) for d, i in index.items() if d.year >= 2017})
    return specs


def paired_attribution(ledgers, economics):
    pairs = (
        ("rotation", "rotation_equal_control"), ("rotation_without_semis", "rotation"),
        ("trend_70_30", "smh_70_30"), ("trend_core_only", "smh_70_30"),
        ("trend_satellite_only", "smh_70_30"), ("trend_qqq", "QQQ"), ("trend_smh", "SMH"),
        ("trend_tqqq", "TQQQ"), ("trend_tqqq", "trend_qqq"),
        ("trend_qqq_tqqq", "fixed_qqq_tqqq"), ("trend_qqq_tqqq", "QQQ"),
        ("trend_soxl", "SOXL"), ("trend_soxl", "trend_smh"),
    )
    windows = ((2017, 2025), (2017, 2021), (2022, 2025))
    return {
        f"{left}_vs_{right}": {
            f"{first}-{last}": compare(ledgers[left], ledgers[right], economics[left], economics[right],
                                     date(first, 1, 1), date(last, 12, 31))
            for first, last in windows
        }
        for left, right in pairs if left in ledgers and right in ledgers
    }


def run(output, benchmark_only):
    sessions, panel, bank, frozen, coverage, original = load_data()
    index = {d: i for i,d in enumerate(sessions)}
    clock = {d: (ONE, False) for d in sessions if d.year >= 2017}
    execution_end = last_execution_day(sessions, bank)
    metrics, ledgers, attribution = {}, {}, {}
    specs = benchmark_specs(panel)

    def run_case(key, price_panel, calendar, commission, slip, builder, schedule=None, pool=None):
        execution = BrokerExecution(sessions, bank, "B_PHASE", commission_bps=commission)
        case = replay(sessions, price_panel, calendar, pool, clock, key, slip, False, execution=execution,
                      weight_builder=builder, weight_schedule=schedule, execution_end=execution_end)
        settlement = audit_settlement(case, execution.book, index)
        stats, economics = account_summary(case, price_panel, sessions, index, commission, settlement)
        if stats["sessions"] != 2262:
            raise ValueError("Research calendar changed")
        return case, stats, economics

    strategies = {} if benchmark_only else strategy_specs(sessions, panel)
    for cost, (commission, slip) in COSTS.items():
        metrics[cost], ledgers[cost], economics = {}, {}, {}
        for key, (weights, frequency) in specs.items():
            case, stats, economics[key] = run_case(key, panel, fixed_calendar(sessions, frequency), commission, slip,
                                   lambda _variant, _pool, _rows: weights)
            metrics[cost][key], ledgers[cost][key] = stats, case
        original_panel, quarters, pool, broker = original
        case, stats, economics["original_quality_70_30"] = run_case("quality", original_panel, quarters, commission, slip, None, pool=pool)
        if (commission, slip) == (25, 10):
            archived = broker["modes"]["B_PHASE"]["quality/hold/10"]
            if plain(case) != {field: archived[field] for field in case}:
                raise ValueError("Archived original quality account changed")
        metrics[cost]["original_quality_70_30"], ledgers[cost]["original_quality_70_30"] = stats, case
        for key, (calendar, schedule) in strategies.items():
            case, stats, economics[key] = run_case(key, panel, calendar, commission, slip,
                                   lambda _v, _p, _r: {}, lambda d, _scaled: schedule[d])
            metrics[cost][key], ledgers[cost][key] = stats, case
        if strategies:
            attribution[cost] = paired_attribution(ledgers[cost], economics)
    output.mkdir(parents=True, exist_ok=True)
    metrics_file = output / ("BENCHMARK.json" if benchmark_only else "METRICS.json")
    encoded = json.dumps(plain(metrics), sort_keys=True, separators=(",", ":")).encode()
    metrics_file.write_bytes(encoded + b"\n")
    ledger_file = output / ("BENCHMARK_LEDGERS.json" if benchmark_only else "LEDGERS.json")
    ledger_file.write_bytes(json.dumps(plain(ledgers), separators=(",", ":"), sort_keys=True).encode()+b"\n")
    if attribution:
        bridge = output / "ATTRIBUTION.json"
        bridge.write_bytes((json.dumps(plain(attribution), indent=2, sort_keys=True)+"\n").encode())
    receipt = {"price_archive_sha256": frozen["archive_sha256"], "coverage": coverage,
               "bank_calendar_sha256": frozen["bank_calendar_sha256"], "first_order": next(iter(clock)),
               "last_order": execution_end, "last_mark": sessions[-1],
               "metrics_sha256": hashlib.sha256(metrics_file.read_bytes()).hexdigest(),
               "local_ledgers_sha256": hashlib.sha256(ledger_file.read_bytes()).hexdigest(),
               "account_fingerprints": {cost: {k: fingerprint(case) for k,case in cases.items()}
                                        for cost,cases in ledgers.items()}}
    if attribution:
        receipt["attribution_sha256"] = hashlib.sha256(bridge.read_bytes()).hexdigest()
    receipt_file = output / ("BENCHMARK_RECEIPT.json" if benchmark_only else "RECEIPT.json")
    receipt_file.write_bytes((json.dumps(plain(receipt), indent=2, sort_keys=True)+"\n").encode())
    for name, stats in metrics[next(k for k,c in COSTS.items() if c == (25,10))].items():
        print(f'{name:26} {stats["cagr"]:8.2%} {stats["mdd"]:8.2%} {stats["end_nav"]:>12,.2f}')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=LOCAL / TASK)
    parser.add_argument("--benchmark-only", action="store_true")
    args = parser.parse_args()
    run(args.output, args.benchmark_only)
