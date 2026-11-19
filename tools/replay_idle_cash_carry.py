"""Reprice interest on the fixed 004 equity trade path without moving buying power."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from hashlib import sha256
import json

from tools.governance import fields
from tools.native_research_routing import ROOT, verify_dispatch
from tools.replay_fixed_approved import BENCHMARKS, COSTS, END, HISTORICAL, START, digest
from tools.replay_portfolio_discovery import window
from tools.replay_portfolio_prototype import CAPITAL, serialize

TASK = "us-approved-universe-idle-cash-carry-20261119"
PREDECESSOR = "us-approved-universe-reduce-reentry-20261119"
OUT = ROOT / "RESULTS" / TASK
LOCAL = ROOT / "DATA" / "local" / TASK
PRIOR = ROOT / "RESULTS" / PREDECESSOR / "METRICS.json"
BASE_LEDGER = ROOT / "DATA" / "local" / PREDECESSOR
RATE_FILE = OUT / "TREASURY_13_WEEK_RELEASES.csv"
RATE_SHA = "c17d3f23da06416d9514e5ea0637bb27c9372f9ac0e0136f0d6ab71d1f3d525a"
ARMS = ("VOL_SIZING", "HALF_IMMEDIATE", "FULL_IMMEDIATE")
ZERO, ONE, DAYS = D(0), D(1), D(365)
STEP = timedelta(days=1)


def cash_bases(settled, opening_commitments, reservation, closing_commitments):
    opening = settled - opening_commitments
    closing = settled - closing_commitments
    free_after_reserving = opening - reservation
    if min(opening, closing, free_after_reserving) < ZERO:
        raise ValueError("stock path had insufficient settled buying power")
    return closing, min(free_after_reserving, closing), opening


def daily_interest(gross_cash, net_cash, annual_rate):
    net_rate = max(ZERO, annual_rate - D(".005")) * D(".70")
    return gross_cash * annual_rate / DAYS, net_cash * net_rate / DAYS


def rate_for_day(curve, day):
    available = sorted(curve)
    index = bisect_right(available, day) - 1
    if index < 0 or (day - available[index]).days > 9:
        raise ValueError(f"no timely official result for {day}")
    return available[index], curve[available[index]]


def load_curve():
    if sha256(RATE_FILE.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != RATE_SHA:
        raise ValueError("Treasury release file does not match its verified digest")
    rates = {}
    with RATE_FILE.open(encoding="utf-8", newline="") as stream:
        for item in DictReader(stream):
            auction = date.fromisoformat(item["auction_date"])
            released = datetime.fromisoformat(item["release_time_et"])
            usable = date.fromisoformat(item["usable_from_et"])
            pct = D(item["investment_rate_pct"])
            if not (released.date() == auction < usable <= END and usable == auction + STEP
                    and ZERO <= pct < 20 and item["security_term"] == "13-Week" and usable not in rates):
                raise ValueError(f"invalid recorded original release: {auction}")
            rates[usable] = pct / D(100)
    if len(rates) != 211:
        raise ValueError("official auction panel is incomplete")
    return rates


def obligations(pending):
    return -sum((amount for _, amount in pending if amount < ZERO), ZERO)


def expected_cash_rows(raw, expected, *, start=START, market_days=1003, symbols=HISTORICAL):
    balance, prior_nav = CAPITAL, CAPITAL
    pending, positions = [], {}
    summary = Counter()
    stock_hash = sha256()
    fees = dict.fromkeys(("commission", "section31", "slippage"), ZERO)
    result = []
    for record in raw:
        day = date.fromisoformat(record["day"])
        if not (start <= day <= END and record["asof"] < record["day"]
                and D(record["prior_nav"]) == prior_nav):
            raise ValueError(f"market date or prior NAV differs: {day}")
        by_day = defaultdict(lambda: ZERO)
        for due, amount in pending:
            if due <= day:
                by_day[due.isoformat()] += amount
                balance += amount
        recorded_postings = {k: D(amount) for k, amount in record["postings"]}
        if by_day != recorded_postings or balance != D(record["cash"]):
            raise ValueError(f"bank posting mismatch: {day}")
        pending = [(due, amount) for due, amount in pending if due > day]
        open_debit = obligations(pending)
        holds = {ticket["id"]: D(ticket["reserve"]) for ticket in record["tickets"]}
        reserve = sum(holds.values(), ZERO)
        if set(holds) != {fill["id"] for fill in record["executions"]}:
            raise ValueError(f"order reservation lifecycle mismatch: {day}")
        new_debit = ZERO
        for fill in record["executions"]:
            size, symbol = fill["shares"], fill["symbol"]
            if not size:
                continue
            due = date.fromisoformat(fill["bank_due"])
            amount = -size * D(fill["price"]) - D(fill["fee"])
            if (amount != D(fill["bank_amount"]) or due <= day or fill["matched"] or symbol not in symbols
                    or (size > 0 and (amount >= ZERO or -amount > holds[fill["id"]]))
                    or (size < 0 and amount <= ZERO)):
                raise ValueError(f"invalid original stock movement: {day}")
            positions[symbol] = positions.get(symbol, 0) + size
            pending.append((due, amount))
            new_debit -= min(ZERO, amount)
            summary["filled"] += 1
            for key in fees:
                fees[key] += D(fill[key])
        close_debit = obligations(pending)
        gross, net, opened = cash_bases(balance, open_debit, reserve, close_debit)
        original_pending = Counter((date.fromisoformat(due), D(amount)) for due, amount in record["pending"])
        nav = D(record["nav"])
        pnl = sum(map(D, record["pnl"].values()), ZERO)
        if (Counter(pending) != original_pending or positions != record["positions"]
                or min(positions.values(), default=0) < 0 or close_debit != open_debit + new_debit
                or gross != D(record["buying_power"]) or opened != D(record["opening_buying_power"])
                or abs(nav - prior_nav - pnl) > D("1e-17")):
            raise ValueError(f"closing cash, positions or zero-interest NAV mismatch: {day}")
        summary["tickets"] += len(holds)
        summary["market_days"] += 1
        summary["days_reserve_below_close"] += net < gross
        for k in ("day", "targets", "target_shares", "positions", "tickets", "executions", "postings", "pending"):
            stock_hash.update(serialize({k: record[k]}))
        original_sales = sum((amount for _, amount in pending if amount > ZERO), ZERO)
        result.append(dict(day=day, nav=nav, bank_cash=balance, posted_cash=dict(by_day),
                           opening_debit=open_debit, new_debit=new_debit, closing_debit=close_debit,
                           stock_order_reserve=reserve, opening_buying_power=opened, closing_buying_power=gross,
                           unposted_sales=original_sales, gross_base=gross, conservative_base=net))
        prior_nav = nav
    if (len(result) != market_days or pending or summary["tickets"] != expected["orders"]
            or summary["filled"] != expected["filled_orders"]
            or any(fees[key] != D(expected[key]) for key in fees)):
        raise ValueError("original stock path or fees do not match the predecessor account")
    return result, {**summary, "stock_path_sha256": stock_hash.hexdigest(),
                    "fees": fees, "final_shares": positions, "final_bank_cash": balance}


def overlay(rows, curve, emit):
    total_gross = total_net = ZERO
    traces = {"zero": [], "gross": [], "net": []}
    buckets = defaultdict(lambda: defaultdict(lambda: ZERO))
    for i, row in enumerate(rows):
        day = row["day"]
        for name, addition in zip(traces, (ZERO, total_gross, total_net), strict=True):
            traces[name].append({"day": day, "nav": row["nav"] + addition})
        emit({"kind": "valuation_close", **row, "gross_nav": row["nav"] + total_gross,
              "net_nav": row["nav"] + total_net})
        if i + 1 == len(rows):
            break
        days = (rows[i + 1]["day"] - day).days
        for elapsed in range(days):
            accrual = day + timedelta(days=elapsed)
            available, rate = rate_for_day(curve, accrual)
            gross = row["gross_base"]
            net = row["conservative_base"] if elapsed == 0 else gross
            gross_add, net_add = daily_interest(gross, net, rate)
            total_gross += gross_add
            total_net += net_add
            bucket = buckets[accrual.year]
            for key, value in (
                ("calendar_days", ONE), ("stock_session_accrual_days", D(elapsed == 0)),
                ("gross_principal_days", gross), ("net_principal_days", net),
                ("gross_idle_days", D(gross > ZERO)), ("net_idle_days", D(net > ZERO)),
                ("gross_interest", gross_add), ("net_interest", net_add),
                ("known_reserve_days", row["stock_order_reserve"] if elapsed == 0 else ZERO),
                ("known_unposted_sale_days", row["unposted_sales"]),
            ):
                bucket[key] += value
            emit({"kind": "accrual_day", **row, "accrual_day": accrual,
                  "is_market_session": elapsed == 0, "effective_reserve": row["stock_order_reserve"] if elapsed == 0 else ZERO,
                  "gross_base": gross, "conservative_base": net, "rate_available": available, "rate": rate,
                  "gross_interest": gross_add, "net_interest": net_add, "gross_cumulative": total_gross,
                  "net_cumulative": total_net})
    if sum(b["calendar_days"] for b in buckets.values()) != (END - rows[0]["day"]).days:
        raise ValueError("calendar accrual days did not bridge all market marks")
    for bucket in buckets.values():
        for name in ("gross", "net"):
            bucket[f"{name}_average_cash"] = bucket[f"{name}_principal_days"] / bucket["calendar_days"]
    return traces, dict(buckets)


def performance(traces, prior_account, buckets):
    result = {}
    for name, valuations in traces.items():
        full = window(valuations, CAPITAL, 4)
        yearly = {}
        opening = CAPITAL
        for year in range(START.year, END.year + 1):
            group = [r for r in valuations if r["day"].year == year]
            yearly[year] = window(group, opening, 1)
            opening = group[-1]["nav"]
        result[name] = dict(full, yearly=yearly, interest=full["end_nav"] - D(prior_account["end_nav"]))
    for key in ("cagr", "mdd", "end_nav"):
        if result["zero"][key] != D(prior_account[key]):
            raise ValueError(f"zero-interest predecessor parity failed: {key}")
    if any(result["zero"]["yearly"][y]["net_return"] != D(prior_account["annual_returns"][str(y)])
           for y in result["zero"]["yearly"]):
        raise ValueError("zero-interest annual NAV differs")
    for name in ("gross", "net"):
        if abs(result[name]["interest"] - sum((b[f"{name}_interest"] for b in buckets.values()), ZERO)) > D("1e-20"):
            raise ValueError("annual interest does not reconcile to ending NAV")
    return result


def contrasts(reference, arm, ref_cash, arm_cash):
    result = {}
    for name in ("gross", "net"):
        base_gap = reference["zero"]["cagr"] - arm["zero"]["cagr"]
        remaining = reference[name]["cagr"] - arm[name]["cagr"]
        dollar_gap = reference["zero"]["end_nav"] - arm["zero"]["end_nav"]
        dollar_remaining = reference[name]["end_nav"] - arm[name]["end_nav"]
        ref_years = sum((v[f"{name}_principal_days"] for v in ref_cash.values()), ZERO) / DAYS
        arm_years = sum((v[f"{name}_principal_days"] for v in arm_cash.values()), ZERO) / DAYS
        result[name] = {
            "zero_cagr_gap": base_gap, "remaining_cagr_gap": remaining,
            "cagr_gap_recovered": base_gap - remaining, "share_of_cagr_gap_recovered": (base_gap - remaining) / base_gap,
            "zero_terminal_gap": dollar_gap, "remaining_terminal_gap": dollar_remaining,
            "terminal_gap_recovered": dollar_gap - dollar_remaining,
            "share_of_terminal_gap_recovered": (dollar_gap - dollar_remaining) / dollar_gap,
            "reference_dollar_years": ref_years, "exit_dollar_years": arm_years,
            "common_break_even_effective_annual_rate": dollar_gap / (arm_years - ref_years),
        }
    return result


def rebounds(events, market_series):
    navs = {arm: {variant: {p["day"]: p["nav"] for p in points} for variant, points in traces.items()}
            for arm, traces in market_series.items()}
    outputs = []
    for event in events:
        if event["status"] != "COMPLETE":
            outputs.append({"status": event["status"], "start": event["start"]})
            continue
        low, end = map(date.fromisoformat, (event["trough"], event["end"]))
        returns = {arm: {variant: {"rebound": by_day[end] / by_day[low] - ONE}
                         for variant, by_day in traces.items()} for arm, traces in navs.items()}
        outputs.append(dict(start=event["start"], trough=low, end=end,
                            spy_index_rebound=event["spy_index_rebound"], returns=returns))
    return outputs


def run():
    prior_bytes = PRIOR.read_bytes().replace(b"\r\n", b"\n")
    prior = json.loads(prior_bytes)
    if prior["holdout_2026_opened"] or prior["last_session"] != END.isoformat():
        raise ValueError("invalid predecessor boundaries")
    curve = load_curve()
    LOCAL.mkdir(parents=True, exist_ok=True)
    output = {"research_only": True, "holdout_2026_opened": False, "deployment": "UNKNOWN",
              "principal_convention": "ACT/365 simple interest; no cash, rate or equity reinvestment",
              "net_spread_annual": D(".005"), "net_retained_share": D(".70"),
              "first_valuation": prior["first_session"], "last_valuation": prior["last_session"],
              "start_nav_usd": CAPITAL, "price_archive_sha256": prior["price_archive_sha256"],
              "bank_calendar_sha256": prior["bank_calendar_sha256"],
              "prior_metrics_sha256_lf": sha256(prior_bytes).hexdigest(), "rate_table_sha256_lf": RATE_SHA,
              "rate_count": len(curve), "costs": {}}
    for cost in COSTS:
        info = prior["daily_ledgers"][cost]
        source = BASE_LEDGER / info["file"]
        if digest(source) != info["sha256"]:
            raise ValueError(f"original replay ledger digest differs: {cost}")
        records = {name: [] for name in ARMS}
        with gzip_open(source, "rb") as f:
            for line in f:
                record = json.loads(line)
                name = record["account"]
                if name in records:
                    records[name].append(record)
        by_name, cash, audits, all_traces = {}, {}, {}, {}
        local = LOCAL / f"CASH_NAV_{cost}.jsonl.gz"
        with local.open("wb") as disk, GzipFile(filename="", mode="wb", fileobj=disk, mtime=0) as saved:
            for name in ARMS:
                def save(record):
                    saved.write(serialize({"account": name, **record}))

                account = prior["accounts"][cost][name]
                rows, audits[name] = expected_cash_rows(records[name], account)
                all_traces[name], cash[name] = overlay(rows, curve, save)
                by_name[name] = performance(all_traces[name], account, cash[name])
        comparisons = {name: contrasts(by_name[ARMS[0]], by_name[name], cash[ARMS[0]], cash[name]) for name in ARMS[1:]}
        output["costs"][cost] = {
            "stock_audits": audits, "annual_cash": cash, "accounts": by_name, "gap_recovery": comparisons,
            "benchmarks_original_fee_basis": {name: prior["accounts"][cost][name] for name in BENCHMARKS},
            "rebound_returns": rebounds(prior["selloff_events"][cost], all_traces),
            "fixed_stock_ledger_sha256": info["sha256"],
            "cash_nav_daily": {"file": local.name, "sha256": digest(local)},
        }
        for name, variants in by_name.items():
            print(cost, name, *(f"{v['cagr']:.4%} ({v['interest']:.2f} USD)" for v in variants.values()))
    (LOCAL / "METRICS.json").write_bytes(serialize(output))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--turn-id")
    modes.add_argument("--reproduce-closed", action="store_true")
    args = parser.parse_args()
    if args.turn_id:
        (OUT / "NATIVE_START.json").write_bytes(serialize(verify_dispatch(OUT / "STATE.md", args.turn_id)))
    elif not str(fields(OUT / "STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed research required for reproduction")
    run()
    if args.turn_id:
        (OUT / "NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT / "STATE.md", args.turn_id)))


if __name__ == "__main__":
    main()
