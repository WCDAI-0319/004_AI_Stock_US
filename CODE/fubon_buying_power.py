"""Cash-funded US sub-brokerage scenario with separate market and bank clocks."""
from bisect import bisect_right
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D

from CODE.cash_ledger import FIRST, LAST, ZERO, _amount, settlement_date

T1 = date(2024, 5, 28)
T2 = date(2017, 9, 5)
# Specific notices document non-settlement while exchanges were trading.
NO_US_CLEARING = frozenset(map(date.fromisoformat, (
    "2024-10-14", "2024-11-11", "2025-10-13", "2025-11-11",
)))


@dataclass
class Sale:
    fill_id: str
    trade_day: date
    market_due: date
    bank_due: date
    balance: D
    eligible: bool


class FubonLedger:
    """Scenario that earmarks compatible sale claims before paying the residual bank debit."""

    def __init__(self, initial_cash, sessions, bank_days, *, from_day=T1, recycle=True, same_day=True):
        self.cash = _amount(initial_cash)
        self.settlement_days = tuple(sessions)
        self.bank_days = tuple(bank_days)
        self.clearing = tuple(d for d in self.settlement_days if d not in NO_US_CLEARING)
        if any(not days or days != tuple(sorted(set(days))) for days in (self.settlement_days, self.bank_days)):
            raise ValueError("invalid calendar")
        self.from_day = from_day
        self.recycle = recycle
        self.same_day = same_day
        self.positions = {}
        self.day = None
        self._opening = {}
        self._sales = []
        self._debits = []
        self._dividends = []
        self._holds = {}
        self._fill_ids = set()
        self._dividend_ids = set()
        self.journal = []

    def dates(self, day, sale):
        if day < self.from_day:
            due = settlement_date(day, self.settlement_days)
            return due, due
        lag = 3 if day < T2 else (2 if day < T1 else 1)
        market_index = bisect_right(self.clearing, day) + lag - 1
        if market_index >= len(self.clearing):
            raise ValueError("missing forward US settlement")
        market_due = self.clearing[market_index]
        bank_index = bisect_right(self.bank_days, market_due if sale else day)
        if not sale and day < T2:
            bank_index += 1
        if bank_index >= len(self.bank_days):
            raise ValueError("missing forward bank calendar")
        return market_due, self.bank_days[bank_index]

    @property
    def unsettled(self):
        return tuple((s.bank_due, s.balance) for s in self._sales if s.balance) + tuple(self._debits + self._dividends)

    def advance(self, day):
        if not FIRST <= day <= LAST or (self.day is not None and day <= self.day):
            raise ValueError("account dates must increase within 2017–2025")
        postings = {}
        for due, amount in self.unsettled:
            if due <= day:
                postings[due] = postings.get(due, ZERO) + amount
        for due in sorted(postings):
            self.cash += postings[due]
            if self.cash < ZERO:
                raise ValueError("negative bank balance")
        self._sales = [s for s in self._sales if s.bank_due > day]
        self._debits = [(d, a) for d, a in self._debits if d > day]
        self._dividends = [(d, a) for d, a in self._dividends if d > day]
        self.day = day
        self._opening = self.positions.copy()

    @property
    def bank_available(self):
        return self.cash + sum((amount for _, amount in self._debits), ZERO)

    def _eligible(self, long_order=False):
        if (long_order or not self.recycle or self.day is None or self.day < self.from_day
                or self.day == self.settlement_days[-1] or not self._sales):
            return []
        due, _ = self.dates(self.day, False)
        return [s for s in self._sales if s.eligible and s.balance > ZERO and s.market_due <= due
                and (self.same_day or s.trade_day < self.day)]

    def funds_available(self, *, long_order=False, currency="USD", market="US"):
        if currency != "USD" or market != "US":
            return ZERO
        held = sum(self._holds.values(), ZERO)
        return max(ZERO, self.bank_available + sum((s.balance for s in self._eligible(long_order)), ZERO) - held)

    @property
    def available(self):
        return self.funds_available()

    def reserve(self, order_id, amount, *, long_order=False):
        _amount(amount, positive=True)
        if not order_id or order_id in self._holds or amount > self.funds_available(long_order=long_order):
            raise ValueError("insufficient unreserved buying power or duplicate hold")
        self._holds[order_id] = amount

    def release(self, order_id):
        del self._holds[order_id]

    def trade(self, symbol, shares, price, fee, *, fill_id, long_order=False, currency="USD", market="US",
              proceeds_recyclable=True):
        if not fill_id or fill_id in self._fill_ids:
            raise ValueError("missing or duplicate fill ID")
        if self.day is None or type(shares) is not int or not shares or not symbol:
            raise ValueError("trade requires date, symbol and nonzero whole shares")
        if (currency, market) != ("USD", "US"):
            raise ValueError("foreign currency or market is outside this account")
        _amount(price, positive=True)
        _amount(fee)
        held = self.positions.get(symbol, 0) + shares
        if held < 0:
            raise ValueError("sale exceeds economic shares")
        market_due, bank_due = self.dates(self.day, shares < 0)
        movement = -shares * price - fee
        allocations = []
        cash_movement = movement
        if shares < 0:
            if movement < ZERO:
                raise ValueError("sale fee exceeds proceeds")
            self._sales.append(Sale(fill_id, self.day, market_due, bank_due, movement,
                                    proceeds_recyclable and self.day >= self.from_day))
        else:
            if -movement > self.funds_available(long_order=long_order):
                raise ValueError("insufficient eligible cash or sale proceeds")
            for claim in self._eligible(long_order):
                amount = min(-cash_movement, claim.balance)
                if not amount:
                    break
                claim.balance -= amount
                cash_movement += amount
                allocations.append((claim.fill_id, amount))
            if cash_movement:
                self._debits.append((bank_due, cash_movement))
        self.positions[symbol] = held
        self._fill_ids.add(fill_id)
        self.journal.append(dict(id=fill_id, day=self.day, symbol=symbol, shares=shares, price=price, fee=fee, market_due=market_due,
                                 bank_due=bank_due, gross_net_of_fees=movement,
                                 bank_amount=cash_movement, matched=allocations))

    def dividend(self, event_id, symbol, net_per_share, pay_date):
        if not event_id or event_id in self._dividend_ids or self.day is None or pay_date <= self.day:
            raise ValueError("invalid or duplicate dividend")
        amount = self._opening.get(symbol, 0) * _amount(net_per_share)
        self._dividends.append((pay_date, amount))
        self._dividend_ids.add(event_id)

    def nav(self, marks):
        return (self.cash + sum((amount for _, amount in self.unsettled), ZERO)
                + sum((shares * _amount(marks[s], positive=True) for s, shares in self.positions.items() if shares), ZERO))

    def retry_dates(self):
        dates = [d for d, amount in self.unsettled if amount > ZERO]
        if self.recycle and self.day >= self.from_day and any(s.eligible and s.balance for s in self._sales):
            i = bisect_right(self.settlement_days, self.day)
            if i < len(self.settlement_days):
                dates.append(self.settlement_days[i])
        return dates
