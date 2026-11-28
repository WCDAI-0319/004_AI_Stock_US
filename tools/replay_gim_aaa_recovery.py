"""Apply the dated AAA confirmation to the original 004 GIM recovery accounts."""
import argparse
from datetime import date
from decimal import Decimal as D
from hashlib import sha256
import json

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools import replay_gim_early_warning as gim

OUT = gim.ROOT / "RESULTS/us-gim-aaa-recovery-20261129"
LOCAL = gim.ROOT / "DATA/local" / OUT.name
CORE_MODULES = {gim.LOW, gim.ONE}


def confirmation_mask(states):
    """Each value describes <= 1 on an index session. None means unavailable."""
    confirmed, possible = set(), set()
    previous = False
    for day, state in states.items():
        if previous is True and state is True:
            confirmed.add(day)
        if previous is not False and state is not False:
            possible.add(day)
        previous = state
    return confirmed, possible


def overlay_factors(daily_original, confirmations):
    early = False
    adjusted = {}
    for day, row in daily_original.items():
        original = row["scale"]
        if original not in CORE_MODULES:
            raise ValueError("unexpected original GIM scale")
        if original == gim.ONE:
            early = False
        elif row["asof"] in confirmations:
            early = True
        adjusted[day] = gim.ONE if early else original
    return adjusted


def calendar_fingerprint(days):
    hash_value = 2166136261
    for day in days:
        for value in (day.isoformat() + "\n").encode("ascii"):
            hash_value = ((hash_value ^ value) * 16777619) & 0xFFFFFFFF
    return f"{hash_value:08x}"


def validate_source(record, dates):
    limits = (date.fromisoformat(record["first"]), date.fromisoformat(record["last"]))
    covered = tuple(day for day in dates if limits[0] <= day <= limits[1])
    if ((covered[0], covered[-1]) != limits or len(covered) != record["sessions"]
            or calendar_fingerprint(covered) != record["calendar_fnv32"]):
        raise ValueError("FRED calendar does not match the original replay")
    missing, under = ({date.fromisoformat(d) for d in record[key]} for key in ("missing", "under"))
    if missing & under or (missing | under) - set(covered) or len(covered) - len(missing) != record["paired"]:
        raise ValueError("source coverage counts differ from the observed mask")
    if (D(record["min"]["score"]) > 1) != (not under):
        raise ValueError("trigger mask contradicts the daily minimum")
    states = {d: None if d in missing else d in under for d in covered}
    confirmed, possible = confirmation_mask(states)
    if ([d.isoformat() for d in sorted(confirmed)] != record["confirmed_two_day"]
            or [d.isoformat() for d in sorted(possible)] != record["possibly_two_day_with_missing"]):
        raise ValueError("consecutive observations differ from the captured source")
    return confirmed, possible


def main(turn):
    if turn:
        verify_dispatch(OUT / "STATE.md", turn)
    elif not str(fields(OUT / "STATE.md")["status"]).startswith("COMPLETE_"):
        raise ValueError("closed work order required")
    source, source_sha = gim.checked_json(OUT / "SOURCE_CHECK.json")
    original, original_sha = gim.checked_json(gim.PRIOR / "METRICS.json")
    prior, prior_sha = gim.checked_json(gim.OUT / "METRICS.json")
    cap, cap_sha = gim.checked_json(gim.CAP_OUT / "METRICS.json")
    frontier, frontier_sha = gim.checked_json(gim.FRONTIER / "METRICS.json")
    if any(book["holdout_2026_opened"] for book in (original, prior, cap, frontier)):
        raise ValueError("historical metrics must exclude 2026")
    if (gim.digest(gim.ARCHIVE) != gim.ARCHIVE_SHA256 or source["cutoff"] != gim.END.isoformat()
            or prior["sources"]["old_overlay_metrics_sha256"] != original_sha
            or prior["sources"]["cap_metrics_sha256"] != cap_sha
            or prior["sources"]["frontier_metrics_sha256"] != frontier_sha):
        raise ValueError("original model inputs changed")
    dates, panel, context, _, _ = gim.prepare_market()
    observed, risk, _ = gim.historical_signals(dates, context)
    trace_file = gim.LOCAL / "HISTORICAL_SIGNALS.jsonl"
    if gim.digest(trace_file) != prior["history_signal_sha256"]:
        raise ValueError("predecessor signal tape changed")
    with trace_file.open(encoding="utf-8") as trace:
        for row, day in zip(map(json.loads, trace), context, strict=True):
            if (row["open"] != day.isoformat() or row["asof"] != observed[day]["asof"].isoformat()
                    or row["original"] != json.loads(gim.serialize(risk[day]))):
                raise ValueError("original GIM decisions differ from the pinned signal tape")
    confirmed, possible = validate_source(source["moody"], dates)
    ice_confirmed, ice_possible = validate_source(source["available_ice"], dates)
    if possible != confirmed or ice_possible != ice_confirmed:
        raise ValueError("at least one missing data window could change a decision")
    if source["pre_first_confirmed_two_day"]:
        raise ValueError("there is a carried signal before the replay start")
    timed_original = {d: {**r, "asof": observed[d]["asof"]} for d, r in risk.items()}
    factors = overlay_factors(timed_original, confirmed)
    original_factors = {d: risk[d]["scale"] for d in context}
    altered = tuple(d for d in context if original_factors[d] != factors[d])
    curve, curve_sha = gim.early_curve()
    bank_shas = {n: gim.digest(gim.BROKER / n) for n in cap["bank_calendar_sha256"]}
    if curve_sha != cap["interest_sha256"] or bank_shas != cap["bank_calendar_sha256"]:
        raise ValueError("cash or settlement source changed")
    bank = gim.bank_calendar(gim.BROKER)
    accounts = {}
    args = (dates, panel, bank, {}, {min(context): {}}, gim.HISTORICAL, context, {},
            gim.last_execution_day(dates, bank))
    calendar = gim.fixed_calendar(tuple(context), "month")
    for cost in gim.COSTS:
        old = original["costs"][cost]["long"]
        old_nav, old_accounts, _, old_trades = gim.previous_accounts(cost, old, context)
        accounts[cost] = {}
        for scope in gim.SCOPES:
            for family in gim.FAMILIES:
                name = f"{family}_75"
                key = scope, name
                book = gim.base_reviews(cap["costs"][cost]["long"], frontier["costs"][cost]["long"], scope, family)
                rows = gim.replay("prototype", gim.SCENARIOS[cost], *args,
                                  policy=gim.overlay_policy(book, factors), rebalance_calendar=calendar)
                allowed = gim.HISTORICAL if family == "CAP" else ("QQQ", "SMH")
                proof = gim.audit_daily(rows, panel, context, allowed)
                stock = gim.stats(rows, gim.year_span(min(context), max(context).year))
                stock["filled_orders"] = sum(bool(f["shares"]) for row in rows for f in row["executions"])
                raw_rows = [json.loads(gim.serialize(row)) for row in rows]
                balances, cash_proof = gim.expected_cash_rows(raw_rows, stock, start=min(context),
                                                             market_days=len(context), symbols=allowed)
                nav_traces, _ = gim.overlay(balances, curve, lambda _: None)
                nav = {mode: {row["day"]: row["nav"] for row in seq} for mode, seq in nav_traces.items()}
                trades = {row["day"]: gim.fill_summary(row) for row in rows}
                old_periods = old_accounts[key]["modes"]["net"]["periods"]
                adjusted = json.loads(gim.serialize(gim.summarize(nav, stock)["modes"]["net"]["periods"]))
                comparable_nav = {mode: nav[mode] for mode in old_nav[key]}
                parity = (comparable_nav == old_nav[key], trades == old_trades[key], adjusted == old_periods)
                if not altered and not all(parity):
                    differences = {
                        mode: next(((d, value, old_nav[key][mode].get(d))
                                    for d, value in path.items() if value != old_nav[key][mode].get(d)), None)
                        for mode, path in comparable_nav.items()
                    }
                    raise ValueError(f"no-trigger replay mismatch {cost}/{scope}/{family}: {parity}, {differences}")
                for row, (day, targets) in zip(rows, gim.daily_weights(book, context), strict=True):
                    if row["day"] != day or row["targets"] != gim.scaled_weights(targets, factors[day]):
                        raise ValueError("replay targets differ from the approved decisions")
                accounts[cost][f"{scope}/{family}"] = {
                    "baseline_nav_bytes": old["nav"]["sha256"], "baseline_ledger_bytes": old["ledger"]["sha256"],
                    "new_nav_sha256": sha256(gim.serialize({m: list(s.items()) for m, s in comparable_nav.items()})).hexdigest(),
                    "same_daily_nav": parity[0], "same_daily_fills_and_cost": parity[1],
                    "position_bridge": proof["cash_and_share_bridge"], "cash_bridge": cash_proof,
                    "actual_fills": stock["filled_orders"],
                    "periods": {p: {"original": old_periods[p], "with_aaa": adjusted[p]} for p in adjusted},
                }
    transitions = sum(a < b for a, b in zip(original_factors.values(), list(original_factors.values())[1:]))
    result = {"source_receipt_sha256_lf": source_sha, "historical_gim_sha256_lf": prior_sha,
              "original_ledger_meta_sha256_lf": original_sha, "calendar_days": len(context),
              "historical_first": min(context), "historical_last": max(context), "holdout_2026_opened": False,
              "confirmed_research_proxy": sorted(confirmed), "ice_overlap_confirmations": sorted(ice_confirmed),
              "changed_order_days": altered, "original_reduced_days": sum(v < 1 for v in original_factors.values()),
              "original_recovery_transitions": transitions, "books": accounts}
    LOCAL.mkdir(exist_ok=True, parents=True)
    (LOCAL / "METRICS.json").write_bytes(gim.serialize(result))
    print(len(context), "days;", len(altered), "different order targets;", sum(map(len, accounts.values())), "accounts verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--turn-id")
    mode.add_argument("--reproduce-closed", action="store_true")
    main(parser.parse_args().turn_id)
