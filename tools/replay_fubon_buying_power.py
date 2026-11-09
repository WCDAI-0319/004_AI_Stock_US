"""Replay the fixed GIM signal path with matched broker funding scenarios."""
import argparse
from bisect import bisect_right
from collections import Counter
import csv
import hashlib
from datetime import date, datetime, timedelta
from decimal import Decimal as D
import json
from pathlib import Path

from CODE.cash_ledger import FIRST, LAST, PUBLIC_COMMISSION_BPS, public_fee, section31_rate, settlement_date
from CODE.fubon_buying_power import FubonLedger, T1
from CODE.gim_satellite_inputs import HISTORY, cohort, financial_records
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, build_panel, load_prices
from tools.replay_gim_events import digest
from tools.replay_gim_satellite import (
    BREADTH, DEFENSE, ONE, ZERO, episodes, exposure_path, identity_gate, load_series,
    metrics, quarter_inputs, replay, risk_inputs,
)

PREVIOUS_SHA = "9977168216c9100cff770d547a3f2ca2509286375cca4f6e95845dec61e9f1ee"
MODES = {
    "BANK_ONLY": (T1, False, False, True, 0),
    "B_PHASE": (T1, True, False, True, 0),
    "C_PHASE": (T1, True, True, True, 0),
    "B_WIDE": (FIRST, True, False, True, 0),
    "C_WIDE": (FIRST, True, True, True, 0),
    "B_PHASE_STRESS": (T1, True, False, False, 10),
    "B_WIDE_STRESS": (FIRST, True, False, False, 10),
    "B_PHASE_DELAY_ONLY": (T1, True, False, False, 0),
    "B_PHASE_SLIP_ONLY": (T1, True, False, True, 10),
}


def bank_calendar(local):
    days = []
    for year in range(2017, 2026):
        path = local / f"tw-{year}.csv"
        with path.open(encoding="cp950" if year == 2025 else "utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream))[1:]
        start = date(year, 1, 1)
        expected = [start + timedelta(days=i) for i in range((date(year + 1, 1, 1) - start).days)]
        parsed = [datetime.strptime(row[0], "%Y%m%d").date() for row in rows]
        if sorted(parsed) != expected or any(row[2] not in {"0", "2"} for row in rows):
            raise ValueError(f"invalid Taiwan calendar {year}")
        days.extend(day for day, row in zip(parsed, rows) if row[2] == "0" and day.weekday() < 5)
    return tuple(sorted(days))


def affordable(cash, price, commission_bps=PUBLIC_COMMISSION_BPS):
    multiplier = ONE + D(commission_bps) / 10000
    return int(max(ZERO, cash - D(".01")) / (price * multiplier))


def proportional_quantities(wanted, prices, cash, commission_bps=PUBLIC_COMMISSION_BPS):
    multiplier = ONE + D(commission_bps) / 10000
    full = sum((qty * prices[s] * multiplier for s, qty in wanted.items()), ZERO)
    fraction = min(ONE, max(ZERO, cash - D(".01") * len(wanted)) / full)
    quotas = {s: wanted[s] * fraction for s in wanted}
    filled = {s: int(qty) for s, qty in quotas.items()}
    remaining = cash - sum((q * prices[s] + public_fee(q * prices[s], False, ZERO, commission_bps=commission_bps)[0]
                            for s, q in filled.items() if q), ZERO)
    for s in sorted(wanted, key=lambda s: (-(quotas[s] - filled[s]), s)):
        q, price = filled[s], prices[s]
        if q == wanted[s]:
            continue
        prior_fee = public_fee(q * price, False, ZERO, commission_bps=commission_bps)[0] if q else ZERO
        cost = price + public_fee((q + 1) * price, False, ZERO, commission_bps=commission_bps)[0] - prior_fee
        if cost <= remaining:
            remaining -= cost
            filled[s] += 1
    return filled


class BrokerExecution:
    def __init__(self, sessions, bank, mode, *, settled_only_asset=None,
                 commission_bps=PUBLIC_COMMISSION_BPS):
        start, recycle, self.dynamic, same_day, self.extra = MODES[mode]
        if settled_only_asset is not None and self.dynamic:
            raise ValueError("Settled-only parking needs equity-first execution")
        self.settled_only_asset = settled_only_asset
        self.commission_bps = commission_bps
        self.book = FubonLedger(CAPITAL, sessions, bank, from_day=start, recycle=recycle, same_day=same_day)
        self.pending_priority = False
        self.priority_batches = []
        self.shortages = []

    def rebalance(self, weights, blocked, marks, fees, bps, *, priority, retry):
        book = self.book
        nav = book.nav(marks)
        sequence = sorted(weights, key=lambda s: (s == self.settled_only_asset, s))
        wanted = {s: int(nav * weights[s] / marks[s]) - book.positions.get(s, 0) for s in sequence}
        due = settlement_date(book.day, book.settlement_days)
        slip = D(bps) / 10000
        fills, skipped = [], {}

        def fill(s, qty, price):
            commission, regulatory = public_fee(
                abs(qty) * price, qty < 0, section31_rate(due) if qty < 0 else ZERO,
                commission_bps=self.commission_bps)
            fee = commission + regulatory
            settled_only = s == self.settled_only_asset
            book.trade(s, qty, price, fee, fill_id=f"{book.day}-{s}", long_order=settled_only,
                       proceeds_recyclable=not settled_only)
            fees[0] += fee
            fees[1] += abs(qty) * abs(price - marks[s])
            fills.append(dict(ticker=s, units=qty, fee=fee, settlement=book.dates(book.day, qty < 0)[0], price=price))

        for s, qty in wanted.items():
            if qty < 0:
                fill(s, qty, marks[s] * (ONE - slip))
        phase = book.day >= book.from_day
        buy_slip = slip + (D(self.extra) / 10000 if phase and fills else ZERO)
        demand = {s: qty for s, qty in wanted.items() if qty > 0 and s not in blocked}
        skipped.update({s: "ADDITION_BLOCKED" for s in sorted(blocked) if wanted[s] > 0})
        prices = {s: marks[s] * (ONE + buy_slip) for s in demand}
        use_priority = phase and self.dynamic and (priority or (retry and self.pending_priority))
        full_cost = sum((qty * prices[s] + public_fee(qty * prices[s], False, ZERO,
                                                    commission_bps=self.commission_bps)[0]
                         for s, qty in demand.items()), ZERO)
        allocation = None
        if use_priority and demand and full_cost > book.available:
            allocation = proportional_quantities(demand, prices, book.available, self.commission_bps)
            self.priority_batches.append(dict(day=book.day, cash=book.available, demand=demand, allocation=allocation))
        for s, qty in demand.items():
            available = book.funds_available(long_order=s == self.settled_only_asset)
            amount = (min(qty, affordable(available, prices[s], self.commission_bps))
                      if allocation is None else allocation[s])
            if amount < qty:
                self.shortages.append(dict(day=book.day, symbol=s, wanted=qty, filled=amount,
                                           bank_available=book.bank_available, available=book.available))
                skipped[s] = "INSUFFICIENT_SETTLED_CASH"
            if amount:
                fill(s, amount, prices[s])
        self.pending_priority = use_priority and "INSUFFICIENT_SETTLED_CASH" in skipped.values()
        return fills, skipped


def plain(result):
    return json.loads(json.dumps(result, default=str))


def a_audit(case, sessions, panel):
    rows, volume = [], ZERO
    opens = {d: i for i, d in enumerate(sessions)}
    orders = case["orders"]
    daily = {row['day']: row for row in case['daily']}
    for j, order in enumerate(orders):
        day = date.fromisoformat(order["day"])
        i = opens[day]
        fills = {f["ticker"]: f["units"] for f in order["fills"]}
        for s, qty in fills.items():
            volume += abs(qty) * panel[s][i].opening
        for s, reason in order["skipped"].items():
            if reason != "INSUFFICIENT_SETTLED_CASH":
                continue
            weight = D(order["target"][s])
            next_trade = next((o for o in orders[j + 1:] if s in o["target"]), None)
            delay = None
            if next_trade and D(next_trade["target"][s]) == weight:
                units = next((f["units"] for f in next_trade["fills"] if f["ticker"] == s), 0)
                if units > 0:
                    delay = opens[date.fromisoformat(next_trade["day"])] - i
            held = daily[order["day"]]["positions"].get(s, 0)
            missed = int(D(order["open_nav"]) * weight / panel[s][i].opening) - held
            rows.append(dict(day=day, symbol=s, intended_unfilled=missed, filled=fills.get(s, 0),
                             next_same_target_buy_sessions=delay))
    return rows, volume


def summarize(case, reference, control, volume, shortages, execution=None):
    daily = case["daily"]
    exposure = sum((x["exposure"] for x in daily), ZERO) / len(daily)
    mean_nav = sum((x["nav"] for x in daily), ZERO) / len(daily)
    recoveries = []
    for i, row in enumerate(daily[1:], 1):
        if row["cap"] <= daily[i - 1]["cap"]:
            continue
        reached = None
        for j in range(i, len(daily)):
            if daily[j]["cap"] != row["cap"]:
                break
            if daily[j]["exposure"] >= row["cap"] - D(".05"):
                reached = j - i
                break
        recoveries.append(dict(day=row["day"], sessions=reached))
    peak, start = CAPITAL, daily[0]["day"]
    underwater = False
    longest = (0, start, start, True)
    for row in daily:
        day, nav = row["day"], row["nav"]
        if nav < peak:
            underwater = True
        elif nav >= peak:
            if underwater and (day - start).days > longest[0]:
                longest = ((day - start).days, start, day, True)
            peak, start, underwater = nav, day, False
    end = daily[-1]["day"]
    if underwater and (end - start).days > longest[0]:
        longest = ((end - start).days, start, end, False)
    journal = [] if execution is None else execution.book.journal
    sale_balances = {}
    matched = ZERO
    same_day = ZERO
    for fill in journal:
        if fill["gross_net_of_fees"] + sum((v for _, v in fill["matched"]), ZERO) != fill["bank_amount"]:
            raise ValueError("fill funding allocation mismatch")
        if fill["shares"] < 0:
            sale_balances[fill["id"]] = fill["gross_net_of_fees"], fill
        for source, amount in fill["matched"]:
            left, sale = sale_balances[source]
            if not ZERO < amount <= left or sale["market_due"] > fill["market_due"]:
                raise ValueError("ineligible or repeated sale claims")
            sale_balances[source] = left - amount, sale
            matched += amount
            if sale["day"] == fill["day"]:
                same_day += amount
    quarter_ends = {f"{row['day'].year}Q{(row['day'].month-1)//3+1}": row for row in daily}
    return dict(final=daily[-1]["nav"], metrics={
                    f"{a}-{b}": metrics(daily, reference, a, b)
                    for a, b in ((2017, 2025), (2017, 2021), (2022, 2025), *((y, y) for y in range(2017, 2026)))},
                episodes=episodes(daily, control), recoveries=recoveries,
                longest_underwater=dict(zip(("days", "from", "through", "recovered"), longest)),
                quarter_ends=quarter_ends, cash_exposure_gap=ONE-exposure,
                tickets=case["tickets"], shortage_rows=len(shortages), shortage_days=case["pending_buy"],
                traded_at_open=volume, annualized_gross_turnover=volume/mean_nav/9,
                fees=case["fees"], commission=case["commission"], section31=case["section31"],
                slippage=case["slippage"], matched=matched, same_day_matched=same_day,
                priority_batches=0 if execution is None else len(execution.priority_batches))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("prior", type=Path)
    parser.add_argument("local", type=Path)
    args = parser.parse_args()
    if any(not p.resolve().is_relative_to(LOCAL.resolve()) for p in (args.archive, args.prior, args.local)):
        parser.error("use ignored DATA/local inputs and output")
    prior_file = args.prior / "replay.json"
    if digest(prior_file) != PREVIOUS_SHA:
        raise ValueError("unrecognized previous replay")
    prior = json.loads(prior_file.read_text(encoding="utf-8"))
    history = Path(HISTORY)
    audit = history / "q1-2017/PROXY_2017Q1_CANDIDATE_AUDIT.csv"
    sic = history / "SEC_SIC_OBSERVATIONS.csv"
    source_files = [args.archive, audit, sic, *args.prior.glob("CIK*.json"), *args.prior.glob("identity-*.csv"),
                    *(args.prior / f"{s}.csv" for s in ("VIXCLS", "DCPF3M", "DTB3"))]
    if {p.name: digest(p) for p in source_files} != prior["input_sha256"]:
        raise ValueError("previous inputs differ")
    sampled = cohort(audit, sic)
    gate = {r["symbol"]: identity_gate(args.prior / f"identity-{r['symbol']}.csv")
            for rows in sampled.values() for r in rows}
    pool = {k: [r["symbol"] for r in rows if gate[r["symbol"]]] for k, rows in sampled.items()}
    if plain(pool) != prior["pool"] or gate != prior["gate"]:
        raise ValueError("candidate identities differ")
    records = {r["symbol"]: financial_records(args.prior / f"CIK{r['issuer_cik']}.json")
               for rows in sampled.values() for r in rows if gate[r["symbol"]]}
    starts = dict.fromkeys(sorted(set((*BREADTH, "SPY", "QQQ", *records))), "20160104")
    dates, panel = build_panel(load_prices(args.archive, starts), starts)
    sessions = tuple(datetime.strptime(d, "%Y%m%d").date() for d in dates)
    quarters = quarter_inputs(sessions, records)
    if plain({str(k): v for k, v in quarters.items()}) != prior["asof"]:
        raise ValueError("quarterly PIT financial inputs differ")
    risk = risk_inputs(sessions, panel, *(load_series(args.prior / f"{s}.csv") for s in ("VIXCLS", "DCPF3M", "DTB3")))
    paths = {name: exposure_path(risk, name) for name in DEFENSE}
    bank = bank_calendar(args.local)
    a_evidence = {}
    keys = [f"{v}/{g}/10" for v in ("equal", "quality") for g in ("hold", "half2", "exit2", "exit5")]
    keys += ["quality/half2/10/I"]
    for key, case in prior["cases"].items():
        shortages, volume = a_audit(case, sessions, panel)
        a_evidence[key] = dict(shortages=shortages, volume=volume)
    a = {}
    a_parity = {}
    reference = [{**row, "day": date.fromisoformat(row["day"]), "nav": D(row["nav"])}
                 for row in prior["cases"]["SPY/hold/10"]["daily"]]
    for key in keys:
        variant, regime, bps, *issuer = key.split("/")
        a[key] = replay(sessions, panel, quarters, pool, paths[regime], variant, int(bps), bool(issuer))
        original = {k: prior["cases"][key][k] for k in a[key]}
        canonical = json.dumps(a[key], indent=2, default=str).encode()
        if canonical != json.dumps(original, indent=2).encode():
            raise ValueError(f"original A parity failed {key}")
        a_parity[key] = hashlib.sha256(canonical).hexdigest()
    summary = {"A": {key: summarize(case, reference, a[key.split("/")[0]+"/hold/10"]["daily"],
                                    a_evidence[key]["volume"], a_evidence[key]["shortages"])
                     for key, case in a.items()}}
    output = dict(original_sha256=PREVIOUS_SHA, original_accounts=len(prior["cases"]),
                  a_parity=a_parity, a_funding_audit=a_evidence, modes={})
    session_index = {day: i for i, day in enumerate(sessions)}
    for mode, params in MODES.items():
        results = {}
        for key in keys:
            variant, regime, bps, *issuer = key.split("/")
            execution = BrokerExecution(sessions, bank, mode)
            case = replay(sessions, panel, quarters, pool, paths[regime], variant, int(bps), bool(issuer), execution=execution)
            for row, baseline in zip(case["daily"], a[key]["daily"], strict=True):
                if (row["day"], row["cap"], row["unknown"], row["issuer_gate"]) != (
                        baseline["day"], baseline["cap"], baseline["unknown"], baseline["issuer_gate"]):
                    raise ValueError("signal parity failed")
                if row["day"] < params[0] and row != baseline:
                    raise ValueError(f"pre-policy daily parity failed {mode}/{key}/{row['day']}")
            results[key] = case, execution
        output["modes"][mode] = {}
        summary[mode] = {}
        for key, (case, execution) in results.items():
            volume = sum((abs(f["shares"]) * panel[f["symbol"]][session_index[f["day"]]].opening
                          for f in execution.book.journal), ZERO)
            control = results[key.split("/")[0]+"/hold/10"][0]["daily"]
            summary[mode][key] = summarize(case, reference, control, volume, execution.shortages, execution)
            output["modes"][mode][key] = dict(**case, funding_journal=execution.book.journal,
                                              shortages=execution.shortages, priority=execution.priority_batches,
                                              unsettled_at_end=execution.book.unsettled)
    for mode in MODES:
        for variant in ("equal", "quality"):
            hold = f"{variant}/hold/10"
            for regime in ("half2", "exit2", "exit5"):
                key = f"{variant}/{regime}/10"
                summary[mode][key]["g_funding_log_interaction"] = (
                    (summary[mode][key]["final"] / summary["A"][key]["final"]).ln()
                    - (summary[mode][hold]["final"] / summary["A"][hold]["final"]).ln())
    interactions = {}
    for base, candidate in (("A", "BANK_ONLY"), ("BANK_ONLY", "B_PHASE"), ("B_PHASE", "C_PHASE"),
                            ("A", "B_WIDE"), ("B_WIDE", "C_WIDE")):
        effect = {key: (summary[candidate][key]["final"] / summary[base][key]["final"]).ln()
                  for key in keys}
        contrasts = {}
        for regime in ("hold", "half2", "exit2", "exit5"):
            equal, quality = (f"{v}/{regime}/10" for v in ("equal", "quality"))
            equal_hold, quality_hold = "equal/hold/10", "quality/hold/10"
            quality_g = effect[quality] - effect[quality_hold]
            equal_g = effect[equal] - effect[equal_hold]
            contrasts[regime] = dict(quality_minus_equal=effect[quality]-effect[equal],
                                     g_quality=quality_g, g_equal=equal_g, g_x_quality=quality_g-equal_g)
        interactions[f"{candidate}_minus_{base}"] = dict(log_effect=effect, contrasts=contrasts)
    output["summary"] = summary
    output["interactions"] = interactions
    for filename, result in (("replay.json", output), ("summary.json", summary), ("interactions.json", interactions)):
        (args.local / filename).write_text(json.dumps(result, default=str, separators=(",", ":")), encoding="utf-8")
    print(f"{len(prior['cases'])} prior accounts audited, {len(a)} A accounts exactly reproduced, "
          f"{len(MODES) * len(keys)} broker runs x {len(reference)} sessions.")


if __name__ == "__main__":
    main()
