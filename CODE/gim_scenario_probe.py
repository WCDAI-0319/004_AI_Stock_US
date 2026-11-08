"""Translate explicit research limits into long-only portfolio weights."""

from decimal import Decimal

ZERO = Decimal(0)
ONE = Decimal(1)
CORE = Decimal(".70")


def allocation(market_cap, targets, core_symbols, policy, event=None, quality_caps=None):
    """Apply a single issuer event. An absent ETF exposure is distinct from zero."""
    if not ZERO <= market_cap <= ONE or sum(targets.values(), ZERO) > ONE:
        raise ValueError("invalid total exposure")
    if not core_symbols <= targets.keys() or any(not ZERO <= w <= ONE for w in targets.values()):
        raise ValueError("invalid target weights")
    if sum(targets[s] for s in core_symbols) > CORE:
        raise ValueError("invalid core weights")
    if sum(w for s, w in targets.items() if s not in core_symbols) > ONE - CORE:
        raise ValueError("invalid satellite weights")

    if policy == "proportional":
        weights = {s: w * market_cap for s, w in targets.items()}
    elif policy in {"core_first", "risk_first"}:
        weights = targets.copy()
    else:
        raise ValueError("unknown defense policy")

    blocked = set()
    for symbol, cap in (quality_caps or {}).items():
        if symbol not in weights or not ZERO <= cap <= ONE:
            raise ValueError("invalid quality cap")
        weights[symbol] = min(weights[symbol], cap)

    if policy == "core_first":
        _trim_total(weights, market_cap, core_symbols, {})

    exposure = None
    fractions = {}
    if event is not None:
        issuer, state, cap, fund_exposure = event
        if state not in {"confirmed", "unknown", "closed"}:
            raise ValueError("invalid event state")
        if issuer in core_symbols:
            raise ValueError("issuer must identify a direct security")
        if any(w is not None and not ZERO <= w <= ONE for w in fund_exposure.values()):
            raise ValueError("invalid fund exposure")
        fractions = {s: fund_exposure.get(s) for s in core_symbols if weights[s]}
        if issuer in weights:
            fractions[issuer] = ONE
        unknown = {s for s, fraction in fractions.items() if fraction is None}
        if state != "closed":
            blocked.update(unknown)
        if state == "unknown":
            blocked.update(s for s, fraction in fractions.items() if fraction)
        elif state == "confirmed":
            if cap is None or not ZERO <= cap <= ONE:
                raise ValueError("confirmed event requires a valid issuer cap")
            known = sum((weights[s] * f for s, f in fractions.items() if f), ZERO)
            for s in sorted(fractions, key=lambda s: (s != issuer, s)):
                f = fractions[s]
                if f and known > cap:
                    previous = weights[s]
                    weights[s] = max(ZERO, previous - (known - cap) / f)
                    # A rounded decimal division must never leave exposure above the cap.
                    if known - (previous - weights[s]) * f > cap and weights[s]:
                        weights[s] = weights[s].next_minus()
                    known -= (previous - weights[s]) * f

    if policy == "risk_first":
        _trim_total(weights, market_cap, core_symbols, fractions)
    if event is not None and not any(f is None and weights[s] for s, f in fractions.items()):
        exposure = sum((weights[s] * f for s, f in fractions.items() if f), ZERO)

    return weights, frozenset(blocked), exposure


def _trim_total(weights, cap, core_symbols, fractions):
    excess = sum(weights.values(), ZERO) - cap
    for s in sorted(weights, key=lambda s: (-(fractions.get(s) or ZERO), s in core_symbols, s)):
        if excess <= ZERO:
            break
        cut = min(weights[s], excess)
        weights[s] -= cut
        excess -= cut
