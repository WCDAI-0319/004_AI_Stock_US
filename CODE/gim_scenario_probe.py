"""Research-only GIM constraint translation for scenario verification."""
from decimal import Decimal


def decision(market_cap, event_state, quality, event_cap=None):
    if not Decimal(0) <= market_cap <= Decimal(1):
        raise ValueError("market cap must be between zero and one")
    if event_state not in {"clear", "confirmed", "unknown"}:
        raise ValueError("unknown event state")
    if quality not in {"high", "weak", "unknown"}:
        raise ValueError("unknown quality")
    if event_cap is not None and not Decimal(0) <= event_cap <= Decimal(1):
        raise ValueError("event cap must be between zero and one")
    core = min(Decimal(".70"), market_cap)
    satellite = min(Decimal(".30"), market_cap - core)
    if event_state == "confirmed":
        if event_cap is None:
            raise ValueError("confirmed event requires an explicit decision cap")
        satellite = min(satellite, event_cap)
    if event_state == "unknown" or quality == "unknown":
        return {"core": core, "satellite_max": satellite, "new_satellite_buy": False}
    return {"core": core, "satellite_max": satellite, "new_satellite_buy": quality == "high" and satellite > 0}
