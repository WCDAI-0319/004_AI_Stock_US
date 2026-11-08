"""Replay short GIM event windows with local, non-admitted price proxies."""

import argparse
import csv
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from CODE.cash_ledger import CashLedger, public_fee, section31_rate, settlement_date
from CODE.gim_scenario_probe import allocation
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, build_panel, load_prices

D = Decimal
ONE = D(1)
ZERO = D(0)
SYMBOLS = ("XLV", "LLY", "ETN")
TARGETS = dict(zip(SYMBOLS, map(D, (".70", ".15", ".15"))))
POLICIES = ("core_first", "proportional", "risk_first")
MODULES = ("G", "G+I", "G+M", "G+I+M")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_vix(path):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = csv.DictReader(stream)
        values = {}
        for row in rows:
            day = date.fromisoformat(row["observation_date"])
            if not date(2016, 1, 1) <= day <= date(2025, 12, 31) or day in values:
                raise ValueError("invalid VIX date or duplicate")
            values[day] = None if row["VIXCLS"] in {"", "."} else D(row["VIXCLS"])
        return values


def market_states(sessions, market, vix):
    """Exploratory rule, driven only by prior completed sessions."""
    states = {}
    cap = ONE
    for i in range(126, len(sessions)):
        closes = [bar.close for bar in market[i - 126:i]]
        prior = vix.get(sessions[i - 1])
        below = closes[-1] < sum(closes) / 126
        if prior is None:
            states[sessions[i]] = ("unknown", cap, below, None)
            continue
        if below and prior >= 25:
            cap = D(".50")
        elif not below and prior < 25:
            cap = ONE
        states[sessions[i]] = ("defense" if cap < ONE else "normal", cap, below, prior)
    return states


def rebalance(book, weights, blocked, marks, fees, halted=(), *, slippage_bps=10):
    """Size in modeled opening snapshot and simulate same-open fills."""
    nav = book.nav(marks)
    desired = {s: int(nav * weights[s] / marks[s]) for s in weights}
    slippage = D(slippage_bps) / 10000
    fills, skipped = [], {}
    due = settlement_date(book.day, book.settlement_days)
    for sell in (True, False):
        for s in sorted(weights):
            qty = desired[s] - book.positions.get(s, 0)
            if qty == 0 or (qty < 0) != sell:
                continue
            if s in halted or (not sell and s in blocked):
                skipped[s] = "HALTED" if s in halted else "ADDITION_BLOCKED"
                continue
            fill = marks[s] * (ONE - slippage if sell else ONE + slippage)
            fee_rate = section31_rate(due) if sell else ZERO
            if not sell:
                affordable = int(max(ZERO, book.available - D(".01")) / (fill * D("1.0025")))
                if affordable < qty:
                    skipped[s] = "INSUFFICIENT_SETTLED_CASH"
                qty = min(qty, affordable)
            if not qty:
                continue
            commission, regulatory = public_fee(abs(qty) * fill, sell, fee_rate)
            cost = commission + regulatory
            book.trade(s, qty, fill, cost, fill_id=f"{book.day}-{s}")
            fees[0] += cost
            fees[1] += abs(qty) * abs(fill - marks[s])
            fills.append({"ticker": s, "units": qty, "fee": cost, "settlement": due})
    return fills, skipped


def run_window(sessions, panel, states, start, end, fraction, policy, modules, mode, event_action, financials):
    first = sessions.index(start)
    last = sessions.index(end)
    book = CashLedger(CAPITAL, sessions)
    fees = [ZERO, ZERO]
    daily = []
    old_target = None
    for i in range(first - 3, last + 1):
        day = sessions[i]
        book.advance(day)
        marks = {s: panel[s][i].opening for s in SYMBOLS}
        closes = {s: panel[s][i].close for s in SYMBOLS}
        state, cap, below, vix = states[day]
        event_day = i >= first
        event = None
        if event_action == "close":
            status = "closed" if event_day and "I" in modules else "confirmed"
            event = ("LLY", status, D(".08"), {"XLV": fraction})
        elif event_day and event_action == "confirm" and "I" in modules:
            event = ("LLY", "confirmed", D(".08"), {"XLV": fraction})
        quality = None
        if event_day and financials is not None and "M" in modules:
            revenue, fcf, prior_revenue, prior_fcf = financials
            if fcf / revenue < prior_fcf / prior_revenue:
                quality = {"LLY": D(".06")}
        if not event_day:
            cap = ONE
        elif mode == "stress":
            cap = D(".5") if i < first + 3 else ONE
        weights, blocked, _ = allocation(cap, TARGETS, {"XLV"}, policy, event, quality)
        if event_day and mode == "observed" and state == "unknown":
            blocked |= frozenset(SYMBOLS)
        open_nav = book.nav(marks)
        before = book.available
        fills, skipped = [], {}
        target = (weights, blocked)
        if target != old_target or i == first:
            fills, skipped = rebalance(book, weights, blocked, marks, fees)
        old_target = target
        nav = book.nav(closes)
        actual = {s: book.positions.get(s, 0) * closes[s] / nav for s in SYMBOLS}
        daily.append(dict(day=day, state=state, spy_below=below, vix=vix, cap=cap,
                          targets=weights, holdings=book.positions.copy(), exposure=sum(actual.values()),
                          issuer=actual["LLY"] + actual["XLV"] * fraction,
                          available_before=before, available_after=book.available, pending=book.unsettled,
                          open_nav=open_nav, nav=nav, fills=fills, skipped=skipped))
    base = daily[2]["nav"]
    peak = base
    mdd = ZERO
    for row in daily[3:]:
        peak = max(peak, row["nav"])
        mdd = min(mdd, row["nav"] / peak - ONE)
    return dict(start=start, policy=policy, modules=modules, mode=mode, gain=daily[-1]["nav"] / base - ONE,
                mdd=mdd, fee=fees[0], slippage=fees[1], tickets=sum(len(row["fills"]) for row in daily),
                daily=daily)


def market_reference(sessions, bars, states, defensive):
    book = CashLedger(CAPITAL, sessions)
    fees = [ZERO, ZERO]
    daily = {}
    prior_cap = None
    tickets = 0
    deferred = 0
    for i, day in enumerate(sessions):
        if day.year < 2017:
            continue
        book.advance(day)
        state, market_cap, _, _ = states[day]
        cap = market_cap if defensive else ONE
        if cap != prior_cap:
            if i == len(sessions) - 1:
                deferred += 1
            else:
                fills, _ = rebalance(book, {"SPY": cap}, {"SPY"} if defensive and state == "unknown" else set(),
                                     {"SPY": bars[i].opening}, fees)
                tickets += len(fills)
                prior_cap = cap
        daily[day] = book.nav({"SPY": bars[i].close})
    periods = {}
    initial = CAPITAL
    for first, last in ((2017, 2021), (2022, 2025)):
        peak = initial
        mdd = ZERO
        for day, nav in daily.items():
            if first <= day.year <= last:
                peak = max(peak, nav)
                mdd = min(mdd, nav / peak - ONE)
        end_nav = daily[max(d for d in daily if d.year == last)]
        periods[f"{first}-{last}"] = {"cagr": (end_nav / initial) ** (ONE / (last - first + 1)) - ONE,
                                      "mdd": mdd}
        initial = end_nav
    return {"defensive": defensive, "periods": periods, "tickets": tickets,
            "fee": fees[0], "slippage": fees[1], "deferred": deferred}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("vix", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if any(not p.resolve().is_relative_to(LOCAL.resolve()) for p in (args.archive, args.vix, args.out)):
        parser.error("use ignored DATA/local files")
    starts = dict.fromkeys(("SPY", *SYMBOLS), "20160104")
    days, panel = build_panel(load_prices(args.archive, starts), starts)
    sessions = tuple(date(int(d[:4]), int(d[4:6]), int(d[6:])) for d in days)
    states = market_states(sessions, panel["SPY"], load_vix(args.vix))
    cases = [
        (date(2022, 5, 16), date(2022, 5, 24), D(".038"), "none",
         tuple(map(D, ("7810", "2133.8", "6805.6", "1397.1")))),
        (date(2023, 1, 20), date(2023, 1, 27), D(".056"), "confirm",
         tuple(map(D, ("21239.6", "4151.1", "20318.5", "4085.8")))),
        (date(2023, 12, 22), date(2024, 1, 3), D(".089"), "none", None),
    ]
    rows = [
        run_window(sessions, panel, states, start, end, fraction, policy, modules, mode, event, financials)
        for start, end, fraction, event, financials in cases
        for mode in ("observed", "stress")
        for policy in POLICIES
        for modules in MODULES
    ]
    rows.extend(
        run_window(sessions, panel, states, date(2024, 7, 3), date(2024, 7, 11),
                   D(".113"), "proportional", modules, "observed", "close", None)
        for modules in ("G", "G+I")
    )
    false_alarm = run_window(sessions, panel, states, date(2023, 12, 22), date(2024, 1, 3),
                             D(".089"), "proportional", "G+I", "observed", "confirm", None)
    false_alarm["mode"] = "false_issuer_mapping"
    rows.append(false_alarm)
    args.out.write_text(json.dumps(dict(archive_sha256=digest(args.archive), vix_sha256=digest(args.vix),
                                        cases=rows, market_reference=[market_reference(sessions, panel['SPY'], states, d)
                                                                    for d in (False, True)]), indent=2, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
