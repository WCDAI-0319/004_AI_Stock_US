"""Evaluate two fixed buy-and-hold cases using local, unadjusted ETF data."""

import argparse
import csv
import hashlib
import io
import json
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from CODE.cash_ledger import CENT, FIRST, LAST, CashLedger, public_fee
from tools.check_etf_slice import COLUMNS, check_rows


CAPITAL = Decimal("100000")
SYMBOLS = ("QQQ", "SPY")
COMMISSION_SCENARIO = "fubon_public_online_25bps"


def load_prices(directory, sessions):
    normalized = io.StringIO(newline="")
    writer = csv.writer(normalized)
    writer.writerow(COLUMNS)
    prices, hashes = {}, {}
    for symbol in SYMBOLS:
        path = directory / f"kibot-{symbol}.csv"
        payload = path.read_bytes()
        hashes[symbol] = hashlib.sha256(payload).hexdigest()
        prices[symbol] = {}
        for day, op, high, low, close, volume in csv.reader(
            io.StringIO(payload.decode("utf-8-sig"))
        ):
            parsed_day = datetime.strptime(day, "%m/%d/%Y").date()
            writer.writerow((parsed_day.isoformat(), symbol, op, high, low, close, volume))
            prices[symbol][parsed_day] = Decimal(op), Decimal(close)
    normalized.seek(0)
    check_rows(normalized, set(sessions))
    return prices, hashes


def load_dividends(root, manifest):
    dividends = {}
    for entry in manifest["datasets"]:
        if entry["kind"] != "issuer_cash_distribution" or entry["symbol"] not in SYMBOLS:
            continue
        payload = (root / entry["local_path"]).read_bytes()
        if hashlib.sha256(payload).hexdigest() != entry["sha256"]:
            raise ValueError(f"issuer file hash differs for {entry['symbol']}")
        selected = {}
        rows = list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
        for row in rows:
            ex_date = date.fromisoformat(row["ex_date"])
            pay_date = date.fromisoformat(row["issuer_pay_date"])
            gross = Decimal(row.get("gross_distribution") or row["cash_dividend"])
            if not entry["start"] <= ex_date.isoformat() <= entry["end"]:
                raise ValueError(f"issuer event is out of range: {ex_date}")
            if ex_date in selected or pay_date <= ex_date or gross <= 0:
                raise ValueError(f"invalid or duplicate issuer event: {ex_date}")
            selected[ex_date] = pay_date, gross
        if len(selected) != entry["rows"] or entry["symbol"] in dividends:
            raise ValueError(f"unexpected issuer data for {entry['symbol']}")
        dividends[entry["symbol"]] = selected
    return dividends


def evaluate(symbol, days, prices, events, buy_bps, cash_fraction):
    ledger = CashLedger(CAPITAL, days)
    fill = prices[days[0]][0] * (1 + Decimal(buy_bps) / 10_000)
    shares = int(CAPITAL / fill)
    while True:
        commission, _ = public_fee(shares * fill, False, Decimal(0))
        residual = CAPITAL - shares * fill - commission
        if residual >= 0:
            break
        shares -= 1

    year_end_nav = {}
    cumulative_entitlement = Decimal(0)
    prior_peak = CAPITAL
    max_drawdown = Decimal(0)
    reconciled_days = 0
    for day in days:
        ledger.advance(day)
        if day == days[0]:
            ledger.trade(symbol, shares, fill, commission, fill_id=f"{symbol}-entry")
        if day in events and day != days[0]:
            pay_date, gross = events[day]
            payment = gross * cash_fraction
            ledger.dividend(f"{symbol}-{day}", symbol, payment, pay_date)
            cumulative_entitlement += shares * payment
        close = prices[day][1]
        nav = ledger.nav({symbol: close})
        expected = residual + shares * close + cumulative_entitlement
        if nav != expected or ledger.available < 0:
            raise ValueError(f"cash or valuation mismatch for {symbol} on {day}")
        reconciled_days += 1
        prior_peak = max(prior_peak, nav)
        max_drawdown = min(max_drawdown, nav / prior_peak - 1)
        year_end_nav[day.year] = nav

    previous = CAPITAL
    annual_returns = {}
    for year, year_end in year_end_nav.items():
        annual_returns[year] = (year_end / previous - 1) * 100
        previous = year_end
    years = Decimal((days[-1] - days[0]).days) / Decimal("365.2425")
    terminal_nav = year_end_nav[days[-1].year]
    terminal_receivable = sum(
        (shares * gross * cash_fraction for ex_date, (pay_date, gross) in events.items()
         if days[0] < ex_date <= days[-1] < pay_date),
        Decimal(0),
    )
    if ledger.cash != residual + cumulative_entitlement - terminal_receivable:
        raise ValueError(f"ending cash mismatch for {symbol}")
    return {
        "symbol": symbol,
        "entry_slippage_bps_scenario": buy_bps,
        "commission_scenario": COMMISSION_SCENARIO,
        "whole_shares": shares,
        "buy_commission_usd": commission,
        "days_reconciled": reconciled_days,
        "terminal_nav_usd": terminal_nav,
        "cagr_pct": ((terminal_nav / CAPITAL) ** (1 / years) - 1) * 100,
        "max_drawdown_pct": max_drawdown * 100,
        "annual_returns_pct": annual_returns,
        "cash_distribution_component_usd": cumulative_entitlement,
        "terminal_receivable_usd": terminal_receivable,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_directory", type=Path)
    parser.add_argument("calendar", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    local_data = (root / "DATA/local").resolve()
    output_dir = args.data_directory.resolve()
    if not output_dir.is_relative_to(local_data):
        parser.error("output directory must be inside DATA/local")
    sessions = [date.fromisoformat(line) for line in args.calendar.read_text().splitlines()]
    if sessions != sorted(set(sessions)) or len(sessions) != 2514:
        parser.error("expected 2,514 sorted, unique sessions for 2016–2025")
    days = [day for day in sessions if FIRST <= day <= LAST]
    if len(days) != 2262 or days[0] != date(2017, 1, 3) or days[-1] != LAST:
        parser.error("calendar does not match the required 2017–2025 period")
    prices, hashes = load_prices(output_dir, sessions)
    manifest_bytes = (root / "DATA/SOURCE_MANIFEST.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    dividends = load_dividends(root, manifest)
    scenarios = []
    for symbol in SYMBOLS:
        for bps in (0, 10, 25):
            outcome = evaluate(symbol, days, prices[symbol], {}, bps, Decimal(0))
            scenarios.append({"scope": "price_path_only", **outcome})
        events = {day: event for day, event in dividends[symbol].items() if day in days}
        for fraction in (Decimal("1"), Decimal("0.70")):
            outcome = evaluate(symbol, days, prices[symbol], events, 10, fraction)
            scenarios.append({
                "scope": "verified_issuer_events_cash_scenario",
                "event_count": len(events),
                "first_ex_date": min(events).isoformat(),
                "last_ex_date": max(events).isoformat(),
                "cash_fraction_scenario": fraction,
                **outcome,
            })
    payload = {
        "classification": "KIBOT_INTERNAL_EVALUATION_PROXY",
        "period": [days[0].isoformat(), days[-1].isoformat()],
        "starting_capital_usd": CAPITAL,
        "price_source_sha256": hashes,
        "issuer_source_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "calendar_sha256": hashlib.sha256(args.calendar.read_bytes()).hexdigest(),
        "scenarios": scenarios,
    }
    path = output_dir / "etf-proxy-metrics.json"
    path.write_text(json.dumps(payload, indent=2, default=_format_decimal) + "\n",
                    encoding="utf-8")
    print(f"PASS: {len(scenarios)} scenarios, {len(days)} reconciled NAV dates each")
    print(f"metrics_sha256={hashlib.sha256(path.read_bytes()).hexdigest()}")


def _format_decimal(value):
    return str(value.quantize(CENT, rounding=ROUND_HALF_UP))


if __name__ == "__main__":
    main()
