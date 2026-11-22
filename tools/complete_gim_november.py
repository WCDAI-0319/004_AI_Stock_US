"""Compare the frozen 004 risk paths on the separately authorized November event."""
import argparse
from bisect import bisect_right
from csv import reader
from datetime import date, datetime, timedelta
from decimal import Decimal as D
import json
from statistics import median
from subprocess import run
from zipfile import ZipFile

from CODE.cash_ledger import public_fee
from CODE.fubon_buying_power import FubonLedger
from CODE.preopen_batch import build_batch
from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.diagnose_gim_november import (
    ARCHIVE, ARCHIVE_SHA256, END, HISTORICAL as FREEZE, OUT as PREVIOUS, SEED, START,
    WARMUP_FIRST, close_window, get_vix, require_frozen, rows_for, sessions,
)
from tools.replay_approved_etf_frontier import OUT as FRONTIER
from tools.replay_approved_lly_cap import OUT as CAP_OUT
from tools.replay_fixed_approved import HISTORICAL as HOLDINGS, ROOT
from tools.replay_gim_early_warning import ARMS_NEW, SYMBOLS, digest, serialize
from tools.replay_idle_cash_carry import cash_bases, daily_interest, rate_for_day
from tools.replay_lly_cap_equity_exposure import base_reviews
from tools.replay_portfolio_prototype import CAPITAL, SCENARIOS
from tools.replay_portfolio_risk_cycle import checked_json

TASK = "us-gim-november-event-completion-20261122"
OUT, LOCAL = ROOT / "RESULTS" / TASK, ROOT / "DATA/local" / TASK
PRIOR_SOURCE = "1ad7f65f23f31d75383046be7a92009ca723dc9a"
ALL_SYMBOLS = tuple(sorted(set(SYMBOLS) | set(HOLDINGS)))
COSTS = ("25c_10s", "50c_10s")
ARMS = ("FIXED", "ORIGINAL", *ARMS_NEW)
OVERLAP_END = date(2026, 11, 6)
ANCHOR = date(2026, 10, 30)
SEC_FEE = D("20.60")
ONE, ZERO = D(1), D(0)


def parse_kibot(path):
    bars = {}
    with path.open(newline="", encoding="ascii") as stream:
        for stamp, *values in reader(stream):
            day = datetime.strptime(stamp, "%m/%d/%Y").date()
            opening, high, low, close, volume = map(D, values)
            if (not WARMUP_FIRST <= day <= END or day in bars or volume <= ZERO
                    or not ZERO < low <= min(opening, close) <= max(opening, close) <= high):
                raise ValueError(f"invalid or out-of-scope price in {path.name}")
            bars[day] = (opening, close, volume)
    if tuple(bars) != tuple(sorted(bars)):
        raise ValueError("unsorted day")
    return bars


def guest_month():
    folder = LOCAL / "kibot"
    receipt, receipt_sha = checked_json(folder / "receipt.json")
    result = {"adjusted": {}, "raw": {}}
    if set(receipt["symbols"]) != set(ALL_SYMBOLS):
        raise ValueError("unexpected evaluation universe")
    for mode, series in result.items():
        for symbol, modes in receipt["symbols"].items():
            record = modes[mode]
            path = folder / f"{symbol}_{mode}.csv"
            if record["status"] != 200 or record["file"] != path.name or digest(path) != record["sha256"]:
                raise ValueError(f"unverified guest input: {symbol} {mode}")
            series[symbol] = parse_kibot(path)
            if len(series[symbol]) != record["rows"]:
                raise ValueError(f"guest receipt count mismatch: {symbol} {mode}")
    day_keys = tuple(result["raw"]["SPY"])
    if (day_keys[0] != WARMUP_FIRST or day_keys[-1] != END
            or tuple(d for d in day_keys if d >= SEED) != sessions(SEED, END)
            or any(tuple(bars) != day_keys for series in result.values() for bars in series.values())):
        raise ValueError("daily tapes have different calendars")
    return result, receipt_sha


def prior_prices():
    original = close_window(ARCHIVE)
    with ZipFile(ARCHIVE) as source:
        members = {s: [n for n in source.namelist() if n.rsplit("/", 1)[-1] == f"{s.lower()}.us.txt"]
                   for s in HOLDINGS if s not in original}
        for symbol, paths in members.items():
            if len(paths) != 1:
                raise ValueError(f"ambiguous predecessor holding {symbol}")
            bars = {}
            with source.open(paths[0]) as stream:
                next(stream)
                for record in stream:
                    raw = record.split(b",")
                    if WARMUP_FIRST.strftime("%Y%m%d").encode() <= raw[2] <= b"20261106":
                        d = date.fromisoformat(raw[2].decode())
                        bars[d] = (D(raw[4].decode()), D(raw[7].decode()))
            original[symbol] = bars
    if any(max(bars) != OVERLAP_END for bars in original.values()):
        raise ValueError("predecessor boundary differs")
    return original


def bridge_prices(original, adjusted):
    bridged, audit = {}, {}
    for s in ALL_SYMBOLS:
        first, second = original[s], adjusted[s]
        overlap = sorted(first.keys() & second.keys())
        latest = [day for day in overlap if SEED <= day <= OVERLAP_END]
        if tuple(latest) != sessions(SEED, OVERLAP_END):
            raise ValueError(f"overlap calendar gap: {s}")
        scale = median(first[d][1] / second[d][1] for d in latest)
        discrepancies = {idx: [abs(scale * second[d][idx] / first[d][idx] - ONE)
                               for d in latest] for idx in (0, 1)}
        audit[s] = {"warmup_overlap": len(overlap), "near_overlap": len(latest), "scale": scale,
                    "max_open_gap": max(discrepancies[0]), "max_close_gap": max(discrepancies[1])}
        bridged[s] = {**first, **{d: (o*scale, c*scale) for d, (o,c,_) in second.items() if d > OVERLAP_END}}
    return bridged, audit


def to_prices(series):
    return {s: {d: (o, c) for d, (o, c, _) in series[s].items()} for s in SYMBOLS}


def decision(row):
    return (row["alert"], row["original"], row["factors"])


def check_signals(original, bridged, alternate, anchor, prior_anchor, alternate_anchor):
    if not decision(anchor) == decision(prior_anchor) == decision(alternate_anchor):
        raise ValueError("initial trading decision differs from predecessor")
    for a, b, c in zip(original, bridged, alternate, strict=True):
        if a["signal_date"] != b["signal_date"] or b["signal_date"] != c["signal_date"]:
            raise ValueError("prior and candidate calendars differ")
        if b["alert"] is None or b["original"] is None or None in b["factors"].values():
            raise ValueError("extended signal incomplete")
        if b["signal_date"] <= OVERLAP_END:
            if (decision(a) != decision(b) or a["credit"] != b["credit"]
                    or a["sectors_below_ma100"] != b["sectors_below_ma100"]):
                raise ValueError("published reference dates changed")
        if (decision(b) != decision(c) or b["sectors_below_ma100"] != c["sectors_below_ma100"]
                or b["spy_below_ma50"] != c["spy_below_ma50"]):
            raise ValueError("source replacement changes a decision or a qualifying input")


class NovemberCash(FubonLedger):
    """November-only clock for the existing BANK_ONLY posting convention."""

    def __init__(self):
        calendar = sessions(START, date(2026, 11, 24))
        super().__init__(CAPITAL, calendar, calendar, recycle=False)
        self.clearing = tuple(d for d in calendar if d != date(2026, 11, 11))

    def advance(self, day):
        if not START <= day <= END or (self.day is not None and day <= self.day):
            raise ValueError("trading must stay inside the November diagnostic")
        postings = {}
        for due, amount in self.unsettled:
            if due <= day:
                postings[due] = postings.get(due, ZERO) + amount
        for due in sorted(postings):
            self.cash += postings[due]
            if self.cash < ZERO:
                raise ValueError("negative settled balance")
        self._sales = [sale for sale in self._sales if sale.bank_due > day]
        self._debits = [(d, a) for d, a in self._debits if d > day]
        self._dividends = [(d, a) for d, a in self._dividends if d > day]
        self.day, self._opening = day, self.positions.copy()


def execute_open(book, tickets, tape, d, volume, commission, slip, capacity_fraction):
    fills = []
    for order in tickets:
        symbol, shares = order.symbol, order.shares
        sales = shares < 0
        opening = tape[symbol][d][0]
        price = opening * (ONE - slip if sales else ONE + slip)
        crossed = price >= order.limit if sales else price <= order.limit
        fill_qty = min(abs(shares), int(volume[symbol] * capacity_fraction)) if crossed else 0
        if order.reserve:
            book.release(order.id)
        if not fill_qty:
            fills.append({"symbol": symbol, "shares": 0, "status": "LIMIT_MISS" if not crossed else "CAPACITY_MISS"})
            continue
        notional = fill_qty * price
        fee, reg = public_fee(notional, sales, SEC_FEE if sales else ZERO, commission_bps=commission)
        if not sales and notional + fee + reg > order.reserve:
            raise ValueError("open execution exceeded reserved buying power")
        book.trade(symbol, -fill_qty if sales else fill_qty, price, fee+reg, fill_id=order.id,
                   long_order=True, proceeds_recyclable=False)
        fills.append({**book.journal[-1], "commission": fee, "section31": reg,
                      "slippage": fill_qty * abs(price-opening),
                      "status": "FILLED" if fill_qty == abs(shares) else "PARTIAL"})
    return fills


def pending_debits(book):
    return -sum((min(ZERO, amount) for _, amount in book.unsettled), ZERO)


def play(weights, factors, tape, curve, dividends, scenario):
    commission, slip_bps, participation = SCENARIOS[scenario]
    book, output, desired = NovemberCash(), {}, {}
    history = tuple(tape[next(iter(weights))])
    interest = ZERO
    prior_factor = None
    for day, factor in factors.items():
        i = history.index(day)
        before = history[i-1]
        marks = {s: tape[s][before][1] for s in weights}
        closing = {s: tape[s][day][1] for s in weights}
        adv = {s: sum((tape[s][d][2] for d in history[i-20:i]), ZERO)/20 for s in weights}
        book.advance(day)
        before_pending = pending_debits(book)
        previous = book.nav(marks)
        earned = ZERO
        for s, ex, pay, value in dividends:
            if s in weights and ex == day:
                earned += book.positions.get(s, 0) * value
                book.dividend(f"{s}/{ex}", s, value, pay)
        if prior_factor != factor:
            desired = {s: int(previous * w * factor / marks[s]) for s,w in weights.items()}
        prior_factor = factor
        demands = {s: q - book.positions.get(s, 0) for s,q in desired.items()}
        tickets, rejects = build_batch(book, demands, marks, {}, commission)
        reserved = sum((t.reserve for t in tickets), ZERO)
        fills = execute_open(book, tickets, tape, day, adv, commission, D(slip_bps)/10000, participation)
        gross_base, net_base, _ = cash_bases(book.cash, before_pending, reserved, pending_debits(book))
        nav = book.nav(closing)
        positions_before = book._opening
        pnl = sum((positions_before.get(s, 0)*(closing[s]-marks[s]) for s in weights), ZERO) + earned
        pnl += sum((f["shares"]*(closing[f["symbol"]]-f["price"])-f["fee"] for f in fills if f["shares"]), ZERO)
        if abs(nav-previous-pnl) > D("1e-16") or book._holds or book.bank_available < ZERO:
            raise ValueError("November cash, positions, cost or mark did not reconcile")
        output[day] = {"asof": before, "factor": factor, "prior_nav": previous, "nav": nav,
                       "nav_net_interest": nav+interest, "holding": book.positions.copy(),
                       "pending": book.unsettled, "cash": book.cash, "dividend_receivable_added": earned,
                       "beginning_nav_net_interest": previous+interest, "reserved": reserved,
                       "fills": fills, "rejects": rejects}
        if day != END:
            next_session = history[i+1]
            for offset in range((next_session - day).days):
                _, rate = rate_for_day(curve, day + timedelta(days=offset))
                _, amount = daily_interest(gross_base, net_base if offset == 0 else gross_base, rate)
                interest += amount
    return output


def initial_weights():
    cap, cap_sha = checked_json(CAP_OUT/"METRICS.json")
    front, front_sha = checked_json(FRONTIER/"METRICS.json")
    weights = {}
    for family in ("CAP", "ETF"):
        earlier = base_reviews(cap["costs"]["25c_10s"]["long"], front["costs"]["25c_10s"]["long"],
                               "unscaled", family)
        values = earlier[max(earlier)]
        if any(r != values for d, r in earlier.items() if "2022" <= d[:4] <= "2025"):
            raise ValueError("original full-composition weights changed")
        weights[family] = {s: D(v) for s,v in values.items()}
    return weights, (cap_sha, front_sha)


def factor_paths(rows, anchor):
    out = {arm: {} for arm in ARMS}
    for current in (anchor, *rows):
        day = current.get("open", current.get("earliest_open"))
        if day > END:
            continue
        out["FIXED"][day], out["ORIGINAL"][day] = ONE, current["original"]
        for arm in ARMS_NEW:
            out[arm][day] = current["factors"][arm]
    if any(tuple(v) != sessions(START, END) for v in out.values()):
        raise ValueError("trade calendar, including 11/23, crossed the evaluation boundary")
    return out


def account_summary(rows):
    peak, mdd, mdd_date = CAPITAL, ZERO, None
    fills = [f for r in rows.values() for f in r["fills"] if f["shares"]]
    for day, row in rows.items():
        nav = row["nav_net_interest"]
        peak = max(peak, nav)
        drawdown = nav/peak-ONE
        if drawdown < mdd:
            mdd, mdd_date = drawdown, day
    sales = [f for f in fills if f["shares"] < 0]
    end = rows[END]
    return {"nav": end["nav_net_interest"], "mdd": mdd, "mdd_date": mdd_date, "fills": len(fills),
            "sale_fills": len(sales), "first_sale": sales[0]["day"] if sales else None,
            "notes": "CASH_START_NORMALIZED_SIMULATION", "end_target_scale": end["factor"],
            "fees": sum((f["commission"]+f["section31"]+f["slippage"] for f in fills), ZERO),
            "sale_cost": sum((f["commission"]+f["section31"]+f["slippage"] for f in sales), ZERO),
            "net_interest": end["nav_net_interest"]-end["nav"],
            "nov20_close_minus_prior_close": end["nav_net_interest"]-end["beginning_nav_net_interest"],
            "capital_stock_exposure_end": (end["nav"]-end["cash"]-sum(a for _,a in end["pending"]))/end["nav"]}


def swing(prices):
    spy = prices["SPY"]
    trough = min(sessions(START, OVERLAP_END), key=lambda d: spy[d][1])
    bounce = max(sessions(trough+timedelta(days=1), date(2026,11,19)), key=lambda d: spy[d][1])
    return {"first_trough": trough, "rebound_peak": bounce, "mark": END,
            "initial_from_oct30": spy[trough][1]/spy[ANCHOR][1]-ONE,
            "bounce_since_trough": spy[bounce][1]/spy[trough][1]-ONE,
            "second_drawdown_since_bounce": spy[END][1]/spy[bounce][1]-ONE,
            "total_from_oct30": spy[END][1]/spy[ANCHOR][1]-ONE,
            "nov20_open_vs_nov19_close": spy[END][0]/spy[date(2026,11,19)][1]-ONE,
            "nov20_close_vs_open": spy[END][1]/spy[END][0]-ONE}


def run_event():
    require_frozen()
    run(["git", "diff", "--quiet", PRIOR_SOURCE, "--", "tools/diagnose_gim_november.py",
         "tools/replay_gim_early_warning.py", "CODE/preopen_batch.py", "CODE/fubon_buying_power.py"], check=True)
    if digest(ARCHIVE) != ARCHIVE_SHA256:
        raise ValueError("prior price archive changed")
    guest, guest_sha = guest_month()
    old_prices = prior_prices()
    bridge, overlap = bridge_prices(old_prices, guest["adjusted"])
    vix, vix_sha, _ = get_vix(False)
    criteria = json.loads((PREVIOUS/"CALIBRATION.json").read_bytes())["signals"]
    old_rows, old_anchor = rows_for(old_prices,vix,criteria)
    rows, anchor = rows_for(bridge,vix,criteria)
    alt_rows, alt_anchor = rows_for(to_prices(guest["adjusted"]),vix,criteria)
    check_signals(old_rows, rows, alt_rows, anchor, old_anchor, alt_anchor)
    factor_path = factor_paths(rows,anchor)
    weights, weights_shas = initial_weights()
    references, official_sha = checked_json(OUT/"PUBLIC_INPUTS.json")
    if D(references["section31_usd_per_million"]) != SEC_FEE:
        raise ValueError("SEC rate changed")
    curve = {date.fromisoformat(r["auction"])+timedelta(days=1):D(r["investment_pct"])/100
             for r in references["treasury_13_week"]}
    declared = [(row["ticker"], date.fromisoformat(row["ex"]), date.fromisoformat(row["pay"]),
                 D(row["gross_usd"])*D(".70")) for row in references["dividends"]]
    summaries, ledgers = {}, {}
    for variant in ("adjusted", "raw_confirmed_dividends"):
        tape = guest["adjusted"] if variant == "adjusted" else guest["raw"]
        dividends = () if variant == "adjusted" else declared
        summaries[variant], ledgers[variant] = {}, {}
        for cost in COSTS:
            summaries[variant][cost], ledgers[variant][cost] = {}, {}
            for family, composition in weights.items():
                accounts = {arm: play(composition,factor_path[arm],tape,curve,dividends,cost) for arm in ARMS}
                summary = {arm: account_summary(book) for arm,book in accounts.items()}
                for arm, a in summary.items():
                    a["delta_vs_fixed"] = a["nav"] - summary["FIXED"]["nav"]
                    a["mdd_improvement_vs_fixed"] = a["mdd"] - summary["FIXED"]["mdd"]
                    a["delta_vs_original"] = a["nav"] - summary["ORIGINAL"]["nav"]
                for arm in ARMS_NEW:
                    if factor_path[arm] == factor_path["ORIGINAL"] and accounts[arm] != accounts["ORIGINAL"]:
                        raise ValueError("identical policy path diverged in execution")
                summaries[variant][cost][family] = summary
                ledgers[variant][cost][family] = {arm: {d.isoformat(): r for d,r in book.items()}
                                                   for arm,book in accounts.items()}
    ledger = LOCAL/"EVENT_LEDGERS.json"
    ledger.write_bytes(serialize(ledgers))
    data = {"freeze_sha": FREEZE, "prior_source_sha": PRIOR_SOURCE, "archive_sha256": ARCHIVE_SHA256,
            "cash_and_rights_sha256": official_sha, "guest_receipt_sha256": guest_sha, "vix_sha256": vix_sha,
            "weights_source_sha256": weights_shas, "ledger_sha256": digest(ledger), "overlap": overlap,
            "warmup_sessions": len(guest["raw"]["SPY"]), "symbols": len(ALL_SYMBOLS),
            "close_first_alert": next((r["signal_date"] for r in rows if r["alert"]), None),
            "market_swing": swing(bridge), "initial_open": anchor, "rows": rows, "accounts": summaries,
            "actual_broker_accounts": "UNKNOWN", "formal_holdout_opened": False}
    (LOCAL/"EVENT_RESULTS.json").write_bytes(serialize(data))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--turn-id")
    options.add_argument("--reproduce", action="store_true")
    args = parser.parse_args()
    state = OUT / "STATE.md"
    if args.turn_id:
        verify_dispatch(state, args.turn_id)
    elif not str(fields(state)["status"]).startswith("COMPLETE_"):
        parser.error("completed event required for offline reproduction")
    data = run_event()
    if args.turn_id:
        (OUT / "NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(state, args.turn_id)))
    print(f"{len(data['rows'])} sessions, {data['symbols']} verified tickers, "
          f"first fresh warning close {data['close_first_alert']}, ledger {data['ledger_sha256']}")


if __name__ == "__main__":
    main()
