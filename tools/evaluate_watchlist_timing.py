"""Run the 004 fixed-watchlist historical timing experiment on local Stooq data."""

import argparse
from bisect import bisect_left
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
import math
from pathlib import Path
from statistics import fmean, median, stdev
from zipfile import ZipFile

from CODE.cash_ledger import CENT, FIRST, LAST, ZERO, CashLedger, public_fee, section31_rate, settlement_date

CAPITAL = Decimal("100000")
UNIT_SCALE = Decimal(1000)
ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "DATA/local"
FEE = Decimal("0.0025")


@dataclass(frozen=True)
class Bar:
    opening: Decimal
    close: Decimal
    volume: Decimal


def load_prices(archive, starts):
    prices = {}
    with ZipFile(archive) as source:
        members = {}
        for name in source.namelist():
            members.setdefault(Path(name).name.lower(), []).append(name)
        for symbol, first in starts.items():
            matches = members.get(f"{symbol.lower()}.us.txt", [])
            if len(matches) != 1:
                raise ValueError(f"expected one archive member for {symbol}")
            bars = {}
            with source.open(matches[0]) as stream:
                if not stream.readline().startswith(b"<TICKER>,<PER>,<DATE>"):
                    raise ValueError("unexpected Stooq columns")
                for line in stream:
                    ticker, period, stamp, remainder = line.split(b",", 3)
                    day = stamp.decode()
                    if not max(first, "20160101") <= day <= "20251231":
                        continue
                    _, op, hi, lo, cl, vol, _ = remainder.decode().strip().split(",")
                    opening, high, low, close, volume = map(Decimal, (op, hi, lo, cl, vol))
                    if (ticker != f"{symbol}.US".encode() or period != b"D" or day in bars
                            or not ZERO < low <= min(opening, close) <= max(opening, close) <= high
                            or not volume > ZERO):
                        raise ValueError(f"invalid bar for {symbol} on {day}")
                    bars[day] = Bar(opening, close, volume)
            prices[symbol] = bars
    return prices


def build_panel(prices, starts):
    days = sorted(prices["SPY"])
    if len(days) != 2514 or days[0] != "20160104" or days[-1] != "20251231":
        raise ValueError("calendar differs from the verified local sample")
    panel = {}
    for symbol, first in starts.items():
        expected = [day for day in days if day >= first]
        if sorted(prices[symbol]) != expected or not expected:
            raise ValueError(f"session gap or missing data for {symbol}")
        panel[symbol] = [prices[symbol].get(day) for day in days]
    return days, panel


def features(panel, satellites):
    """At index i, only completed sessions strictly before i are read."""
    rows = []
    for index in range(len(panel["QQQ"])):
        if index < 127:
            rows.append(None)
            continue
        market = [float(bar.close) for bar in panel["QQQ"][index-126:index]]
        vol = stdev(math.log(b / a) for a, b in zip(market[-21:], market[-20:])) * math.sqrt(252)
        weekly = market[-1] / market[-6] - 1
        trend = market[-1] >= fmean(market)
        pullback = market[-1] / max(market[-60:]) - 1
        slow, fast = [], []
        for symbol in satellites:
            bars = panel[symbol]
            last, long_start, short_start = (bars[index - offset] for offset in (1, 127, 21))
            if last and long_start:
                strength = last.close / long_start.close - 1
                if strength > 0:
                    slow.append((strength, symbol))
            if last and short_start:
                strength = last.close / short_start.close - 1
                average = sum(bar.close for bar in bars[index-20:index]) / 20
                if strength > 0 and last.close > average:
                    fast.append((strength, symbol))
        eligible = tuple(symbol for symbol in satellites if panel[symbol][index - 1])
        rows.append((vol, trend, weekly, pullback, eligible, rank(slow), rank(fast)))
    return rows


def rank(scored):
    return tuple(symbol for _, symbol in sorted(scored, key=lambda row: (-row[0], row[1]))[:3])


@dataclass(frozen=True)
class Scenario:
    name: str
    method: str
    core_weight: Decimal = Decimal("0.70")
    parking: bool = False
    vol_limit: float = 0.25
    slippage_bps: int = 10
    commission: bool = True
    adverse_settlement: bool = False
    min_turnover: int = 0
    opening_gap_limit: Decimal | None = None


class Sleeve:
    """Existing cash ledger with integer units on a synthetic adjusted scale."""

    def __init__(self, name, budget, sessions):
        self.name = name
        self.ledger = CashLedger(budget, sessions)
        self.targets = {}
        self.ready = None
        self.events = []
        self.held_before = set()
        self.cost_basis = {}
        self.deferred_limit_attempts = 0

    def order(self, symbol, quantity, mark, day, scenario):
        current = self.ledger.positions.get(symbol, 0)
        sale = quantity < 0
        impact = Decimal(scenario.slippage_bps) / 10000
        fill = mark / UNIT_SCALE * (1 - impact if sale else 1 + impact)
        due = settlement_date(day, self.ledger.settlement_days)
        fee_day = due if sale else day
        commission, exchange = public_fee(abs(quantity) * fill, sale, section31_rate(fee_day))
        if not scenario.commission:
            commission = exchange = ZERO
        cash_due = due
        if sale and scenario.adverse_settlement:
            calendar = self.ledger.settlement_days
            next_index = bisect_left(calendar, due) + 1
            if next_index < len(calendar):
                cash_due = calendar[next_index]
            else:
                raise ValueError("settlement-delay scenario outside supplied calendar")
        action = ("EXIT" if current + quantity == 0 else "REDUCE") if sale else (
            "ADD" if current else "REENTER" if symbol in self.held_before else "BUY")
        if self.name == "satellite" and symbol == "SGOV" and not sale:
            action = "PARK"
        self.ledger.trade(symbol, quantity, fill, commission + exchange,
                          fill_id=f"{self.name}-{len(self.events)}", cash_date=cash_due)
        cost = self.cost_basis.get(symbol, ZERO)
        realized_pnl = None
        if sale:
            self.ready = max(self.ready or cash_due, cash_due)
            sold_basis = cost * abs(quantity) / current
            realized_pnl = abs(quantity) * fill - commission - exchange - sold_basis
            self.cost_basis[symbol] = cost - sold_basis
        else:
            self.cost_basis[symbol] = cost + quantity * fill + commission + exchange
        self.held_before.add(symbol)
        self.events.append({
            "date": day.isoformat(), "sleeve": self.name, "symbol": symbol, "action": action,
            "adjusted_units": quantity, "notional": abs(quantity) * fill,
            "commission": commission, "exchange_fee": exchange,
            "slippage": abs(quantity) * abs(fill - mark / UNIT_SCALE),
            "settlement": cash_due.isoformat(), "available": self.ledger.available,
            "realized_sale_pnl_average_basis": realized_pnl,
        })

    def rebalance(self, weights, marks, scenario):
        nav = self.ledger.nav({symbol: mark / UNIT_SCALE for symbol, mark in marks.items()})
        fee_buffer = FEE if scenario.commission else ZERO
        slip_buffer = Decimal(scenario.slippage_bps) / 10000
        self.targets = {
            symbol: int(nav * weight * UNIT_SCALE / (marks[symbol] * (1 + fee_buffer + slip_buffer)))
            for symbol, weight in weights.items()
        }
    def execute(self, marks, prior_closes, day, scenario):
        def gap_exceeds(symbol, side):
            limit = scenario.opening_gap_limit
            if limit is None or symbol not in prior_closes:
                return False
            gap = marks[symbol] / prior_closes[symbol] - 1
            return side * gap > limit

        sales_deferred = False
        for symbol, held in sorted(self.ledger.positions.items()):
            excess = held - self.targets.get(symbol, 0)
            if excess <= 0:
                continue
            if gap_exceeds(symbol, -1):
                self.deferred_limit_attempts += 1
                sales_deferred = True
            else:
                self.order(symbol, -excess, marks[symbol], day, scenario)
        if sales_deferred:
            return
        if self.ready is not None and self.ready > day:
            return
        missing = {
            symbol: target - self.ledger.positions.get(symbol, 0)
            for symbol, target in self.targets.items()
            if target > self.ledger.positions.get(symbol, 0)
        }
        if not missing:
            return
        if any(gap_exceeds(symbol, 1) for symbol in missing):
            self.deferred_limit_attempts += 1
            return
        slip = Decimal(scenario.slippage_bps) / 10000
        gross = sum(marks[symbol] * units / UNIT_SCALE * (1 + slip) for symbol, units in missing.items())
        fee_buffer = FEE if scenario.commission else ZERO
        cash = self.ledger.available
        reserve = CENT * len(missing) if scenario.commission else ZERO
        scale = min(Decimal(1), max(ZERO, cash - reserve) / (gross * (1 + fee_buffer)))
        for symbol, units in sorted(missing.items()):
            quantity = int(units * scale)
            if quantity:
                self.order(symbol, quantity, marks[symbol], day, scenario)
        # This plan was attempted at its first eligible open. Any remainder
        # from price movement or rounding waits for the next policy rebalance.
        self.targets = {symbol: self.ledger.positions.get(symbol, 0) for symbol in self.targets}


def weights_for(scenario, signal, can_park, high):
    _, trend, _, _, eligible, slow, fast = signal
    method = scenario.method
    if method in {"fixed", "buy_hold"}:
        return {symbol: Decimal(1) / len(eligible) for symbol in eligible} if eligible else {}
    picked = fast if high and method in {"daily", "weekly", "trend_gate", "reentry"} else slow
    if method in {"trend_gate", "reentry"} and high and not trend:
        picked = ()
    result = {symbol: Decimal(1) / 3 for symbol in picked}
    if scenario.parking and can_park and len(picked) < 3:
        result["SGOV"] = Decimal(3 - len(picked)) / 3
    return result


def run(scenario, days, panel, signals):
    sessions = tuple(date(int(d[:4]), int(d[4:6]), int(d[6:])) for d in days)
    first_index = next(i for i, day in enumerate(sessions) if day >= FIRST)
    benchmark = scenario.method in {"QQQ", "SPY"}
    core = Sleeve("core", CAPITAL * (Decimal(1) if benchmark else scenario.core_weight), sessions)
    satellite = Sleeve("satellite", CAPITAL * (ZERO if benchmark else 1 - scenario.core_weight), sessions)
    core_symbol = None
    previous_high = False
    previous_weights = {}
    navs, cash_weights, position_weights, decisions = [], [], [], []
    high_count = 0
    peak = CAPITAL
    max_drawdown = ZERO
    last_trade_index = len(days) - (3 if scenario.adverse_settlement else 2)

    for index in range(first_index, len(days)):
        day = sessions[index]
        marks = {symbol: bars[index].opening for symbol, bars in panel.items() if bars[index]}
        closes = {symbol: bars[index].close / UNIT_SCALE for symbol, bars in panel.items() if bars[index]}
        prior_closes = {symbol: bars[index - 1].close for symbol, bars in panel.items() if bars[index - 1]}
        vol, trend, weekly_return, _, _, _, _ = signals[index]
        high = vol >= scenario.vol_limit
        high_count += high
        new_month = day.month != sessions[index - 1].month
        new_week = day.isocalendar()[:2] != sessions[index - 1].isocalendar()[:2]
        for sleeve in (core, satellite):
            sleeve.ledger.advance(day)

        if index <= last_trade_index:
            new_core = scenario.method if benchmark else "QQQM" if panel["QQQM"][index - 1] else "QQQ"
            if new_core != core_symbol:
                core.rebalance({new_core: Decimal(1)}, marks, scenario)
                core_symbol = new_core
            core.execute(marks, prior_closes, day, scenario)

            if not benchmark:
                daily = scenario.method in {"daily", "trend_gate", "reentry"}
                fast_mode = daily or scenario.method == "weekly"
                update = new_month or (fast_mode and high != previous_high) or (
                    fast_mode and high and (daily or new_week))
                if scenario.method == "buy_hold":
                    update = index == first_index
                if update:
                    signal = signals[index]
                    if scenario.min_turnover:
                        permitted = set()
                        for symbol in signal[4]:
                            history = panel[symbol][index - 20:index]
                            if all(history) and sum(bar.close * bar.volume for bar in history) >= 20 * scenario.min_turnover:
                                permitted.add(symbol)
                        signal = (*signal[:4], *(tuple(symbol for symbol in group if symbol in permitted)
                                                 for group in signal[4:]))
                    targets = weights_for(scenario, signal, bool(panel["SGOV"][index - 1]), high)
                    if scenario.method == "reentry" and high and trend and weekly_return <= 0:
                        targets = {symbol: weight for symbol, weight in targets.items()
                                   if symbol == "SGOV" or satellite.ledger.positions.get(symbol, 0)}
                        if scenario.parking and panel["SGOV"][index - 1]:
                            targets["SGOV"] = 1 - sum(weight for symbol, weight in targets.items() if symbol != "SGOV")
                    if targets != previous_weights or new_month:
                        satellite.rebalance(targets, marks, scenario)
                        previous_weights = targets
                satellite.execute(marks, prior_closes, day, scenario)

        nav = core.ledger.nav(closes) + satellite.ledger.nav(closes)
        assert nav > ZERO and all(s.ledger.available >= ZERO for s in (core, satellite))
        navs.append((day, nav))
        peak = max(peak, nav)
        max_drawdown = min(max_drawdown, nav / peak - 1)
        spendable = core.ledger.available + satellite.ledger.available
        safe = satellite.ledger.positions.get("SGOV", 0) * closes.get("SGOV", ZERO)
        invested = sum(units * closes[symbol] for sleeve in (core, satellite)
                       for symbol, units in sleeve.ledger.positions.items() if units)
        cash_weights.append((spendable / nav, (nav - invested + safe) / nav))
        position_weights.append(max((units * closes[symbol] / nav for sleeve in (core, satellite)
                                     for symbol, units in sleeve.ledger.positions.items() if units), default=ZERO))
        decisions.append({
            "date": day.isoformat(), "signal_asof": sessions[index - 1].isoformat(),
            "volatility": vol, "high_volatility": high, "above_trend": trend,
            "core_target": core_symbol, "satellite_target_within_sleeve": dict(previous_weights),
            "holdings": {symbol: units for sleeve in (core, satellite)
                         for symbol, units in sleeve.ledger.positions.items() if units},
            "nav": nav, "available_cash": spendable,
        })
        previous_high = high

    events = sorted(core.events + satellite.events, key=lambda event: event["date"])
    year_ends = {day.year: nav for day, nav in navs}
    previous = CAPITAL
    annual = {}
    for year, end in year_ends.items():
        annual[year] = float(end / previous - 1)
        previous = end
    assert len(annual) == 9 and len(navs) == 2262
    years = (navs[-1][0] - navs[0][0]).days / 365.2425
    total_notional = sum(event["notional"] for event in events)
    sale_pnls = [event["realized_sale_pnl_average_basis"] for event in events
                 if event["realized_sale_pnl_average_basis"] is not None]
    return {
        "name": scenario.name, "parameters": scenario.__dict__, "annual_returns": annual,
        "terminal": navs[-1][1], "cagr": float(navs[-1][1] / CAPITAL) ** (1 / years) - 1,
        "max_drawdown": max_drawdown, "prefix_terminal": year_ends[2021],
        "2022_2025_return": navs[-1][1] / year_ends[2021] - 1,
        "annual_two_way_turnover": float(total_notional) / fmean(nav for _, nav in navs) / years,
        "commission": sum(event["commission"] for event in events),
        "exchange_fee": sum(event["exchange_fee"] for event in events),
        "slippage": sum(event["slippage"] for event in events), "trades": len(events),
        "deferred_limit_attempts": core.deferred_limit_attempts + satellite.deferred_limit_attempts,
        "worst_realized_sale": min(sale_pnls, default=None),
        "mean_available_cash_weight": fmean(x[0] for x in cash_weights),
        "mean_cash_plus_sgov_weight": fmean(x[1] for x in cash_weights),
        "peak_single_position_weight": max(position_weights), "high_volatility_days": high_count,
        "daily": decisions, "trades_log": events,
    }


def event_study(days, panel, signals):
    events = {"deep_rebound": [], "trend_weakens": [], "strong_continues": []}
    prior = {}
    for i, day in enumerate(days):
        if day < "20170101":
            continue
        _, trend, weekly, pullback, _, _, _ = signals[i]
        status = {
            "deep_rebound": pullback <= -0.10 and weekly >= 0.03,
            "trend_weakens": not trend,
            "strong_continues": trend and pullback >= -0.03 and weekly >= 0.02,
        }
        for key, active in status.items():
            if active and not prior.get(key, False):
                events[key].append(i)
        prior = status
    qqq = panel["QQQ"]
    results = {}
    for key, indices in events.items():
        results[key] = {}
        for horizon in (1, 5, 20, 60):
            sample = [float(qqq[i + horizon - 1].close / qqq[i].opening - 1)
                      for i in indices if i + horizon <= len(days)]
            results[key][horizon] = {
                "count": len(sample), "median": median(sample),
                "positive_share": fmean(value > 0 for value in sample),
                "minimum": min(sample), "maximum": max(sample),
            }
    return results


def scenarios():
    result = [Scenario("QQQ", "QQQ"), Scenario("SPY", "SPY"), Scenario("fixed", "fixed"),
              Scenario("buy_hold", "buy_hold"), Scenario("monthly", "monthly"), Scenario("high_weekly", "weekly"),
              Scenario("high_daily", "daily"), Scenario("high_trend_gate", "trend_gate"),
              Scenario("high_reentry", "reentry"), Scenario("high_daily_60core", "daily", Decimal(".60")),
              Scenario("high_daily_60core_sgov", "daily", Decimal(".60"), parking=True),
              Scenario("high_daily_sgov", "daily", parking=True)]
    for method in ("monthly", "daily"):
        result.extend([
            Scenario(f"{method}_frictionless", method, slippage_bps=0, commission=False),
            Scenario(f"{method}_25bps_slip", method, slippage_bps=25),
            Scenario(f"{method}_delayed_cash", method, adverse_settlement=True),
            Scenario(f"{method}_opening_limit", method, opening_gap_limit=Decimal(".01")),
            Scenario(f"{method}_liquidity10m", method, min_turnover=10_000_000),
        ])
    result.extend(Scenario(f"daily_vol_{limit}", "daily", vol_limit=limit) for limit in (0.225, 0.275))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("config", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    if any(not path.resolve().is_relative_to(LOCAL.resolve()) for path in
           (args.archive, args.config, args.output_dir)):
        parser.error("inputs and outputs must stay inside DATA/local")
    config = json.loads(args.config.read_text(encoding="utf-8-sig"))
    starts = config["starts"]
    satellites = tuple(config["satellites"])
    prices = load_prices(args.archive, starts)
    days, panel = build_panel(prices, starts)
    signals = features(panel, satellites)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summaries = {}
    for scenario in scenarios():
        result = run(scenario, days, panel, signals)
        history = {"daily": result.pop("daily"), "trades": result.pop("trades_log")}
        dump(args.output_dir / f"{scenario.name}-history.json", history)
        summaries[scenario.name] = result
        print(scenario.name, round(result["cagr"] * 100, 2), round(result["max_drawdown"] * 100, 2),
              round(result["terminal"], 2), result["trades"])
    eligible = ("high_daily", "daily_vol_0.225", "daily_vol_0.275")
    prefix_pick = max(eligible, key=lambda key: summaries[key]["prefix_terminal"])
    with args.archive.open("rb") as stream:
        archive_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    dump(args.output_dir / "metrics.json", {
        "scope": "USER_CURATED_RETROSPECTIVE adjusted-price simulation",
        "dates": ["2017-01-03", "2025-12-31"], "sessions": 2262,
        "source_sha256": archive_hash, "config_sha256": hashlib.sha256(args.config.read_bytes()).hexdigest(),
        "prefix_pick": prefix_pick, "summaries": summaries, "market_event_study": event_study(days, panel, signals),
    })


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, default=float, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
