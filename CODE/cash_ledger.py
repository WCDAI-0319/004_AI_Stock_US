"""Cash-only accounting primitive for the 2017–2025 US research window."""

from bisect import bisect_left
from csv import DictReader
from datetime import date
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
from pathlib import Path


ZERO = Decimal(0)
CENT = Decimal("0.01")
PUBLIC_COMMISSION_BPS = 25
FIRST = date(2017, 1, 1)
LAST = date(2025, 12, 31)
SECTION31 = Path(__file__).resolve().parents[1] / "DATA" / "SEC_SECTION31_2017_2025.csv"


def settlement_date(trade_day, settlement_days):
    """Exchange regular-way settlement; caller supplies clearing business days."""
    if not FIRST <= trade_day <= LAST:
        raise ValueError("trade outside 2017–2025")
    lag = 3 if trade_day < date(2017, 9, 5) else 2
    if trade_day >= date(2024, 5, 28):
        lag = 1
    start = bisect_left(settlement_days, trade_day)
    if start + lag >= len(settlement_days) or settlement_days[start] != trade_day:
        raise ValueError("settlement calendar missing trade date or its forward coverage")
    return settlement_days[start + lag]


def _amount(value, *, positive=False):
    if not isinstance(value, Decimal) or not value.is_finite() or value < 0:
        raise ValueError("amount must be a finite nonnegative Decimal")
    if positive and value == 0:
        raise ValueError("amount must be positive")
    return value


def public_fee(notional, sale, sell_rate_per_million, *, commission_bps=PUBLIC_COMMISSION_BPS):
    """Commission scenario plus the independently specified sell-side fee."""
    _amount(notional, positive=True)
    _amount(sell_rate_per_million)
    commission_rate = _amount(Decimal(commission_bps)) / 10000
    commission = (notional * commission_rate).quantize(CENT, rounding=ROUND_HALF_UP)
    exchange_fee = ZERO
    if sale:
        exchange_fee = (notional * sell_rate_per_million / 1_000_000).quantize(
            CENT, rounding=ROUND_CEILING
        )
    return commission, exchange_fee


def section31_rate(charge_day):
    """SRO rate only. Caller must establish the applicable charge date."""
    if not FIRST <= charge_day <= LAST:
        raise ValueError("charge date outside the verified 2017–2025 table")
    with SECTION31.open(encoding="utf-8", newline="") as stream:
        return next(
            Decimal(row["usd_per_million"])
            for row in reversed(list(DictReader(stream)))
            if date.fromisoformat(row["first_charge_date"]) <= charge_day
        )


class CashLedger:
    """A research ledger using confirmed cash and trade-date economic shares.

    For broker cash posting, supply a validated cash_date per fill. Otherwise
    regular-way settlement is used as a named research convention.
    """

    def __init__(self, initial_cash, settlement_days):
        self.cash = _amount(initial_cash)
        self.settlement_days = tuple(settlement_days)
        if not self.settlement_days or self.settlement_days != tuple(
            sorted(set(self.settlement_days))
        ):
            raise ValueError("settlement days must be unique and increasing")
        self.positions = {}
        self.day = None
        self._opening_positions = {}
        self._pending = []
        self._fill_ids = set()
        self._dividend_ids = set()

    @property
    def available(self):
        return self.cash + sum((min(ZERO, amount) for _, amount in self._pending), ZERO)

    @property
    def unsettled(self):
        return tuple(self._pending)

    def advance(self, day):
        if not FIRST <= day <= LAST or (self.day is not None and day <= self.day):
            raise ValueError("account dates must increase within 2017–2025")
        self.cash += sum((amount for due, amount in self._pending if due <= day), ZERO)
        self._pending = [(due, amount) for due, amount in self._pending if due > day]
        self.day = day
        self._opening_positions = self.positions.copy()

    def trade(self, symbol, shares, price, fee, *, fill_id, cash_date=None):
        if not fill_id or fill_id in self._fill_ids:
            raise ValueError("missing or duplicate fill ID")
        if self.day is None or type(shares) is not int or not shares or not symbol:
            raise ValueError("trade requires an account day, symbol and nonzero whole shares")
        _amount(price, positive=True)
        _amount(fee)
        market_due = settlement_date(self.day, self.settlement_days)
        cash_due = market_due if cash_date is None else cash_date
        if cash_due <= self.day:
            raise ValueError("cash posting date must follow the trade")
        new_position = self.positions.get(symbol, 0) + shares
        movement = -shares * price - fee
        if new_position < 0:
            raise ValueError("sale exceeds economic shares")
        if shares < 0 and movement < 0:
            raise ValueError("sale fee exceeds proceeds")
        if -movement > self.available:
            raise ValueError("insufficient confirmed cash for order and fee")
        self.positions[symbol] = new_position
        self._pending.append((cash_due, movement))
        self._fill_ids.add(fill_id)

    def dividend(self, event_id, symbol, net_per_share, pay_date):
        if not event_id or event_id in self._dividend_ids:
            raise ValueError("missing or duplicate dividend ID")
        if self.day is None or pay_date <= self.day:
            raise ValueError("pay date must follow the ex-date")
        _amount(net_per_share)
        amount = self._opening_positions.get(symbol, 0) * net_per_share
        self._pending.append((pay_date, amount))
        self._dividend_ids.add(event_id)

    def nav(self, marks):
        value = self.cash + sum((amount for _, amount in self._pending), ZERO)
        for symbol, shares in self.positions.items():
            if shares:
                value += shares * _amount(marks[symbol], positive=True)
        return value
