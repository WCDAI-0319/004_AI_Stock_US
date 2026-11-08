"""Replay the 004 C+B factorial using a dated, restricted ETF pool."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from statistics import correlation, covariance, fmean, variance

from CODE.cash_ledger import CENT, FIRST, ZERO, CashLedger, public_fee, section31_rate, settlement_date
from tools.evaluate_watchlist_timing import CAPITAL, FEE, LOCAL, UNIT_SCALE, build_panel, load_prices

SECTOR = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")
POOL = (*SECTOR, "QQQ")
SYMBOLS = ("SPY", *POOL)
ONE = Decimal(1)
MIN_TICKET = Decimal(100)
RISK_CAP = Decimal("0.95")
ADV_MIN = Decimal(10_000_000)
RATE = lru_cache(maxsize=None)(section31_rate)


@dataclass(frozen=True)
class Case:
    core_pct: int
    timing: bool
    b_method: str
    slippage_bps: int = 10
    window: int = 126
    core_asset: str = "QQQ"
    core_monthly: bool = False

    @property
    def name(self):
        timing = "timing_monthly" if self.timing and self.core_monthly else "timing" if self.timing else "passive"
        return f"{self.core_pct}_{timing}_{self.b_method}_{self.slippage_bps}_{self.window}_{self.core_asset}"


class SharedBook:
    """One physical cash book and two mutually reconciled attribution views."""

    def __init__(self, core_pct, sessions):
        c = CAPITAL * Decimal(core_pct) / 100
        self.book = CashLedger(CAPITAL, sessions)
        self.views = {"C": CashLedger(c, sessions), "B": CashLedger(CAPITAL - c, sessions)}
        self.tickets = []
        self.crosses = []
        self.cash_limits = 0

    def advance(self, day):
        for ledger in (self.book, *self.views.values()):
            ledger.advance(day)

    def fill(self, intents, marks, bps):
        day = self.book.day
        due = settlement_date(day, self.book.settlement_days)
        slip = Decimal(bps) / 10000
        orders = {}
        for name, ledger in self.views.items():
            desired = intents[name]
            buys = {symbol: quantity for symbol, quantity in desired.items() if quantity > 0}
            reserve = CENT * len(buys)
            budget = max(ZERO, ledger.available - reserve)
            needed = sum(marks[s] * q * (ONE + slip) * (ONE + FEE) for s, q in buys.items())
            fraction = min(ONE, budget / needed) if needed else ONE
            self.cash_limits += int(fraction < ONE)
            orders[name] = {}
            for symbol, units in desired.items():
                if units > 0:
                    units = int(units * fraction)
                    if units * marks[symbol] < MIN_TICKET:
                        continue
                if units:
                    orders[name][symbol] = units

        for symbol in sorted(set(orders["C"]) | set(orders["B"])):
            c = orders["C"].get(symbol, 0)
            b = orders["B"].get(symbol, 0)
            mark = marks[symbol]
            crossed = min(abs(c), abs(b)) if c * b < 0 else 0
            if crossed:
                transfer = crossed if c > 0 else -crossed
                self.views["C"].trade(symbol, transfer, mark, ZERO, fill_id=f"{day}-{symbol}-cross")
                self.views["B"].trade(symbol, -transfer, mark, ZERO, fill_id=f"{day}-{symbol}-cross")
                self.crosses.append({"date": day.isoformat(), "symbol": symbol, "units_to_c": transfer,
                                     "price": str(mark), "settlement": due.isoformat()})
                c -= transfer
                b += transfer
            units = c + b
            if not units:
                continue
            sale = units < 0
            price = mark * (ONE - slip if sale else ONE + slip)
            value = abs(units) * price
            commission, exchange = public_fee(value, sale, RATE(due) if sale else ZERO)
            fee = commission + exchange
            c_fee = (fee * Decimal(c) / units).quantize(CENT, rounding=ROUND_HALF_UP)
            attribution = {"C": (c, c_fee), "B": (b, fee - c_fee)}
            self.book.trade(symbol, units, price, fee, fill_id=f"{day}-{symbol}-venue")
            for name, (quantity, allocated_fee) in attribution.items():
                if quantity:
                    self.views[name].trade(symbol, quantity, price, allocated_fee,
                                           fill_id=f"{day}-{symbol}-venue")
            self.tickets.append({"date": day.isoformat(), "settlement": due.isoformat(), "symbol": symbol,
                                 "units": units, "price": str(price), "notional": str(value),
                                 "commission": str(commission), "exchange_fee": str(exchange),
                                 "slippage": str(abs(units) * abs(price - mark)),
                                 "c_units": c, "b_units": b, "c_fee": str(c_fee)})

    def reconcile(self, marks):
        c, b = self.views.values()
        if self.book.cash != c.cash + b.cash or min(self.book.available, c.available, b.available) < ZERO:
            raise ValueError("cash allocation or buying power mismatch")
        for symbol in set(self.book.positions) | set(c.positions) | set(b.positions):
            if self.book.positions.get(symbol, 0) != c.positions.get(symbol, 0) + b.positions.get(symbol, 0):
                raise ValueError(f"share attribution mismatch for {symbol}")
        settled = defaultdict(Decimal)
        for ledger, sign in ((self.book, 1), (c, -1), (b, -1)):
            for day, amount in ledger.unsettled:
                settled[day] += sign * amount
        if any(settled.values()):
            raise ValueError("settlement attribution mismatch")
        nav = self.book.nav(marks)
        sleeves = {name: ledger.nav(marks) for name, ledger in self.views.items()}
        if abs(nav - sum(sleeves.values())) > Decimal("0.000001"):
            raise ValueError("NAV attribution mismatch")
        return nav, sleeves


def signals(panel, window):
    """Build every decision using completed closes and volume only."""
    result = {}
    for index in range(200, len(panel["SPY"])):
        metrics = {}
        for symbol in POOL:
            bars = panel[symbol]
            end = bars[index - 1].close
            momentum = end / bars[index - window - 1].close - ONE
            trend = end / (sum(bar.close for bar in bars[index - 200:index]) / 200)
            adv = sum(bar.close * bar.volume for bar in bars[index - 20:index]) / 20
            metrics[symbol] = (momentum, trend, adv)
        result[index] = metrics
    return result


def b_weights(method, metrics):
    if method == "park":
        return {}
    if method == "spy":
        return {"SPY": ONE}
    if method in {"equal", "equal_monthly"}:
        return dict.fromkeys(POOL, ONE / len(POOL))
    ranked = sorted((symbol for symbol in POOL if metrics[symbol][2] >= ADV_MIN),
                    key=lambda symbol: (-metrics[symbol][0], symbol))[:3]
    if method == "selection":
        return dict.fromkeys(ranked, ONE / 3)
    active = [symbol for symbol in ranked if metrics[symbol][1] >= ONE and metrics[symbol][0] > ZERO]
    if method == "matched_spy":
        return {"SPY": Decimal(len(active)) / 3} if active else {}
    if method != "active":
        raise ValueError(f"unknown B method {method}")
    return dict.fromkeys(active, ONE / 3)


def make_targets(weights, ledger, marks, slip):
    nav = ledger.nav(marks)
    return {symbol: int(nav * weight / (marks[symbol] * (ONE + FEE + slip)))
            for symbol, weight in weights.items()}


def run(case, days, panel, all_signals):
    sessions = tuple(date.fromisoformat(f"{day[:4]}-{day[4:6]}-{day[6:]}") for day in days)
    first = next(i for i, day in enumerate(sessions) if day >= FIRST)
    last = len(days) - 1
    shared = SharedBook(case.core_pct, sessions)
    plans = {"C": {}, "B": {}}
    c_exposure = ONE
    slip = Decimal(case.slippage_bps) / 10000
    series = []
    by_year = defaultdict(list)
    peak = CAPITAL
    max_drawdown = ZERO
    for i in range(first, last + 1):
        day = sessions[i]
        shared.advance(day)
        opening = {symbol: values[i].opening / UNIT_SCALE for symbol, values in panel.items()}
        closing = {symbol: values[i].close / UNIT_SCALE for symbol, values in panel.items()}
        metric = all_signals[i]
        new_month = day.month != sessions[i - 1].month
        new_week = day.isocalendar()[:2] != sessions[i - 1].isocalendar()[:2]
        if i < last:
            prev_exposure = c_exposure
            if case.timing and (new_month if case.core_monthly else new_week):
                trend = metric["QQQ"][1]
                if trend < Decimal(".97"):
                    c_exposure = Decimal(".70")
                elif trend > Decimal("1.01"):
                    c_exposure = ONE
            if i == first or c_exposure != prev_exposure:
                plans["C"] = make_targets({case.core_asset: c_exposure}, shared.views["C"], opening, slip)
            b_update = i == first or (
                new_month and case.b_method in {"active", "selection", "matched_spy", "equal_monthly"}) or (
                new_month and day.month in (1, 4, 7, 10) and case.b_method == "equal")
            if b_update:
                plans["B"] = make_targets(b_weights(case.b_method, metric), shared.views["B"], opening, slip)
            if b_update or c_exposure != prev_exposure:
                total = shared.book.nav(opening)
                for symbol, target in plans["B"].items():
                    c_units = max(shared.views["C"].positions.get(symbol, 0), plans["C"].get(symbol, 0))
                    if c_units:
                        cap = int(total * RISK_CAP / opening[symbol]) - c_units
                        plans["B"][symbol] = min(target, max(0, cap))
            intents = {}
            for name, view in shared.views.items():
                intents[name] = {s: plans[name].get(s, 0) - view.positions.get(s, 0)
                                 for s in set(plans[name]) | set(view.positions)}
            if any(delta for orders in intents.values() for delta in orders.values()):
                shared.fill(intents, opening, case.slippage_bps)
        nav, sleeves = shared.reconcile(closing)
        peak = max(peak, nav)
        max_drawdown = min(max_drawdown, nav / peak - ONE)
        exposure = {name: sum((q * closing[s] for s, q in view.positions.items()), ZERO) / nav
                    for name, view in shared.views.items()}
        overlap = sum(min(shared.views["C"].positions.get(s, 0), shared.views["B"].positions.get(s, 0)) * price
                      for s, price in closing.items()) / nav
        previous_nav = series[-1]["nav"] if series else CAPITAL
        spy_entry = panel["SPY"][i].opening if i == first else panel["SPY"][i - 1].close
        by_year[day.year].append((float(nav / previous_nav - ONE),
                                  float(panel["SPY"][i].close / spy_entry - ONE)))
        single = max((units * closing[symbol] / nav for symbol, units in shared.book.positions.items()),
                     default=ZERO)
        series.append({"date": day.isoformat(), "signal_session": sessions[i - 1].isoformat(),
                       "nav": nav, "c_nav": sleeves["C"], "b_nav": sleeves["B"],
                       "cash": shared.book.cash, "available": shared.book.available,
                       "receivable": sum(max(ZERO, value) for _, value in shared.book.unsettled),
                       "payable": -sum(min(ZERO, value) for _, value in shared.book.unsettled),
                       "c_exposure": exposure["C"], "b_exposure": exposure["B"], "overlap": overlap,
                       "largest_ticker_exposure": single,
                       "holdings": dict(shared.book.positions)})
    if len(series) != 2262:
        raise ValueError("incomplete 2017–2025 replay")
    year_ends = {int(row["date"][:4]): row["nav"] for row in series}
    annual = {}
    prior = CAPITAL
    for year, end in year_ends.items():
        x, y = zip(*by_year[year])
        annual[year] = {"return": float(end / prior - ONE), "beta_spy": covariance(x, y) / variance(y),
                        "correlation_spy": correlation(x, y) if variance(x) else 0.0}
        prior = end
    years = (sessions[-1] - sessions[first]).days / 365.2425
    traded = sum(Decimal(t["notional"]) for t in shared.tickets)
    return {
        "case": case.__dict__, "terminal": nav, "cagr": float(nav / CAPITAL) ** (1 / years) - 1,
        "mdd": max_drawdown, "prefix_terminal": year_ends[2021],
        "2022_2025": nav / year_ends[2021] - ONE, "annual": annual,
        "c_terminal": sleeves["C"], "b_terminal": sleeves["B"],
        "mean_equity_exposure": fmean(row["c_exposure"] + row["b_exposure"] for row in series),
        "mean_b_exposure": fmean(row["b_exposure"] for row in series),
        "mean_b_equity_within_sleeve": fmean((row["b_exposure"] * row["nav"] / row["b_nav"]
                                            for row in series if row["b_nav"])) if case.core_pct < 100 else 0,
        "peak_equity_exposure": max(row["c_exposure"] + row["b_exposure"] for row in series),
        "peak_duplicate_ticker_exposure": max(row["overlap"] for row in series),
        "peak_single_ticker_exposure": max(row["largest_ticker_exposure"] for row in series),
        "mean_spendable_weight": fmean(row["available"] / row["nav"] for row in series),
        "tickets": len(shared.tickets), "crosses": len(shared.crosses), "cash_limits": shared.cash_limits,
        "combined_direction_tickets": sum(bool(t["c_units"] and t["b_units"]) for t in shared.tickets),
        "annual_turnover": float(traded) / fmean(row["nav"] for row in series) / years,
        "commission": sum(Decimal(t["commission"]) for t in shared.tickets),
        "exchange_fee": sum(Decimal(t["exchange_fee"]) for t in shared.tickets),
        "slippage": sum(Decimal(t["slippage"]) for t in shared.tickets),
    }, {"daily": series, "fills": shared.tickets, "internal_crosses": shared.crosses}


def cases():
    result = [Case(split, timing, b)
              for split in (90, 80, 70) for timing in (False, True)
              for b in ("park", "active", "spy", "equal", "equal_monthly", "matched_spy", "selection")]
    result += [Case(80, timing, b, slip) for timing in (False, True)
               for b in ("park", "active") for slip in (0, 25)]
    result += [Case(80, False, method, window=window) for method in ("active", "matched_spy")
               for window in (63, 189)]
    result += [Case(100, False, "park", core_asset=asset) for asset in ("QQQ", "SPY")]
    result += [Case(80, True, b, core_monthly=True) for b in ("park", "active", "equal")]
    return result


def dump(path, data):
    path.write_text(json.dumps(data, default=float, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
                    encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if any(not path.resolve().is_relative_to(LOCAL.resolve()) for path in (args.archive, args.out)):
        parser.error("the archive and results must stay in DATA/local")
    args.out.mkdir(parents=True, exist_ok=True)
    starts = dict.fromkeys(SYMBOLS, "20160101")
    days, panel = build_panel(load_prices(args.archive, starts), starts)
    inputs = {window: signals(panel, window) for window in (63, 126, 189)}
    summaries = {}
    for case in cases():
        metrics, history = run(case, days, panel, inputs[case.window])
        dump(args.out / f"{case.name}.json", history)
        summaries[case.name] = metrics
        print(case.name, round(metrics["terminal"], 2), round(metrics["cagr"]*100, 2),
              round(metrics["mdd"]*100, 2), metrics["tickets"], metrics["crosses"], flush=True)
    with args.archive.open("rb") as source:
        archive_hash = hashlib.file_digest(source, "sha256").hexdigest()
    windows = [Case(80, False, "active", window=n).name for n in (63, 126, 189)]
    picked = max(windows, key=lambda name: summaries[name]["prefix_terminal"])
    dump(args.out / "metrics.json", {"period": ["2017-01-03", "2025-12-31"], "sessions": 2262,
                                     "prefix_pick": picked, "archive_sha256": archive_hash,
                                     "cases": summaries})


if __name__ == "__main__":
    main()
