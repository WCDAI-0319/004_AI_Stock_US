"""One immutable research batch sized before the opening price is available."""
from dataclasses import dataclass
from decimal import Decimal as D

from CODE.cash_ledger import ZERO, public_fee, section31_rate

TICKET_LIMIT = 15
ONE = D(1)
LIMIT_BAND = D(".02")


@dataclass(frozen=True)
class Ticket:
    id: str
    symbol: str
    shares: int
    limit: D
    reserve: D
    expiry: str = "OPEN_ONLY"


def cost(shares, limit, commission):
    gross = shares * limit
    return gross + public_fee(gross, False, ZERO, commission_bps=commission)[0]


def affordable_at_limit(shares, limit, cash, commission):
    low, high = 0, shares
    while low < high:
        mid = (low + high + 1) // 2
        if cost(mid, limit, commission) <= cash:
            low = mid
        else:
            high = mid - 1
    return low


def build_batch(book, demands, marks, block_adds, commission):
    """Reserve every purchase before execution can change the account."""
    items = sorted(((s, q) for s, q in demands.items() if q),
                   key=lambda pair: (pair[1] > 0, -abs(pair[1]) * marks[pair[0]], pair[0]))
    tickets, excluded = [], []
    for symbol, wanted in items:
        if wanted < -book.positions.get(symbol, 0):
            raise ValueError("cannot submit an uncovered sale")
        reason = block_adds.get(symbol) if wanted > 0 else None
        if reason is None and len(tickets) == TICKET_LIMIT:
            reason = "TICKET_CAP"
        if reason:
            excluded.append(dict(symbol=symbol, shares=wanted, reason=reason))
            continue
        limit = marks[symbol] * (ONE + LIMIT_BAND if wanted > 0 else ONE - LIMIT_BAND)
        shares, reserve = wanted, ZERO
        order_id = f"{book.day}/{len(tickets)+1:02}/{symbol}"
        if wanted > 0:
            shares = affordable_at_limit(wanted, limit, book.funds_available(long_order=True), commission)
            if shares < wanted:
                excluded.append(dict(symbol=symbol, shares=wanted-shares,
                                     reason="BUYING_POWER_CLIPPED" if shares else "NO_BUYING_POWER"))
            if not shares:
                continue
            reserve = cost(shares, limit, commission)
            book.reserve(order_id, reserve, long_order=True)
        tickets.append(Ticket(order_id, symbol, shares, limit, reserve))
    return tuple(tickets), excluded


def execute_batch(book, tickets, openings, capacity, commission, slip_bps):
    """Opening-only price proxy. Each ticket has one fill opportunity."""
    if len(tickets) > TICKET_LIMIT or len({t.id for t in tickets}) != len(tickets):
        raise ValueError("invalid frozen batch")
    slip = D(slip_bps) / 10000
    records = []
    for order in tickets:
        symbol, shares = order.symbol, order.shares
        sale = shares < 0
        opening = openings[symbol]
        price = opening * (ONE - slip if sale else ONE + slip)
        can_cross = price >= order.limit if sale else price <= order.limit
        quantity = min(abs(shares), capacity[symbol]) if can_cross else 0
        if order.reserve:
            book.release(order.id)
        row = dict(id=order.id, symbol=symbol, open_reference=opening, shares=0, remainder=shares,
                   status="LIMIT_MISS" if not can_cross else "CAPACITY_MISS")
        if quantity:
            market, _ = book.dates(book.day, sale)
            gross = quantity * price
            commission_fee, regulatory = public_fee(gross, sale, section31_rate(market) if sale else ZERO,
                                                    commission_bps=commission)
            signed = -quantity if sale else quantity
            fee = commission_fee + regulatory
            if not sale and gross + fee > order.reserve:
                raise ValueError("purchase exceeds its preopen reserve")
            book.trade(symbol, signed, price, fee, fill_id=order.id, long_order=True,
                       proceeds_recyclable=False)
            row.update(book.journal[-1], commission=commission_fee, section31=regulatory,
                       slippage=quantity * abs(price-opening), remainder=shares-signed,
                       status="FILLED" if shares == signed else "PARTIAL")
        records.append(row)
    return records
