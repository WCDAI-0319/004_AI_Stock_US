"""Matched 2017–2025 satellite and defense research on local price proxies."""
import argparse
from collections import Counter
import csv
from datetime import date, datetime
from decimal import Decimal as D
import json
from pathlib import Path
from statistics import covariance, variance

from CODE.cash_ledger import PUBLIC_COMMISSION_BPS, CashLedger, public_fee, section31_rate, settlement_date
from CODE.gim_satellite_inputs import HISTORY, SECTORS, cohort, financial_records, select_financial, top_quality
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, build_panel, load_prices
from tools.replay_gim_events import digest, rebalance

ONE, ZERO = D(1), D(0)
BREADTH = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")
DEFENSE = {"hold": (None, 0), "half2": (D(".5"), 2), "exit2": (ZERO, 2), "exit5": (ZERO, 5), "no_credit": (D(".5"), 2), "no_breadth": (D(".5"), 2)}
I_START, I_END = date(2025, 1, 13), date(2025, 1, 27)
NVDA_IN_SPY = D(36172995440) / D(589650892870)


def load_series(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = {}
        for row in csv.DictReader(stream):
            day = date.fromisoformat(row["observation_date"])
            value = row[path.stem]
            if not date(2016, 1, 1) <= day <= date(2025, 12, 31) or day in rows:
                raise ValueError("invalid FRED bounds or duplicate date")
            rows[day] = D(value) if value not in {"", "."} else None
    return rows


def risk_inputs(sessions, panel, vix, cp, bill):
    close = {s: [bar.close for bar in panel[s]] for s in ("SPY", *BREADTH)}
    risk = {}
    for i in range(200, len(sessions)):
        prev, rate_day = sessions[i - 1], sessions[i - 2]
        trend = close["SPY"][i - 1] < sum(close["SPY"][i - 200:i]) / 200
        broad = sum(close[s][i - 1] < sum(close[s][i - 100:i]) / 100 for s in BREADTH)
        above = sum(close[s][i - 1] > sum(close[s][i - 100:i]) / 100 for s in BREADTH)
        vol, commercial, treasury = vix.get(prev), cp.get(rate_day), bill.get(rate_day)
        spread = None if commercial is None or treasury is None else commercial - treasury
        risk[sessions[i]] = (trend, broad, above, vol, spread)
    return risk


def exposure_path(risk, name):
    floor, required = DEFENSE[name]
    cap, streak = ONE, 0
    path = {}
    for day, (trend, broad, above, vol, spread) in risk.items():
        unknown = vol is None or (spread is None and name != "no_credit")
        if floor is None:
            path[day] = ONE, False
            continue
        if unknown:
            streak = 0
        else:
            funding_stress = name != "no_credit" and spread >= D(".50")
            breadth_stress = broad >= 6 or name == "no_breadth"
            severe = trend and breadth_stress and vol >= 30 and funding_stress
            caution = trend and breadth_stress and (vol >= 30 or funding_stress)
            recovered = not trend if name == "no_breadth" else above >= 5
            streak = streak + 1 if recovered and vol < 25 else 0
            if severe:
                cap = floor
            elif caution:
                cap = min(cap, D(".5"))
            elif streak >= required:
                cap = ONE
        path[day] = cap, unknown
    return path


def quarter_inputs(sessions, records):
    result = {}
    previous = None
    for day in sessions:
        if day.year < 2017:
            continue
        key = (day.year, (day.month - 1) // 3)
        if key != previous:
            result[day] = {s: select_financial(values, day) for s, values in records.items()}
            previous = key
    return result


def target_weights(variant, pool, rows):
    if variant in {"SPY", "QQQ"}:
        return {variant: ONE}
    weights = {"SPY": D(".70")}
    for sector, stocks in pool.items():
        if variant == "sector" or not stocks:
            selected = [sector]
        elif variant == "liquidity":
            selected = stocks[:1]
        elif variant == "equal":
            selected = stocks
        else:
            selected = [top_quality({s: rows.get(s) for s in stocks}, variant == "value") or sector]
        weight = D(".10") / len(selected)
        for s in selected:
            weights[s] = weight
    return weights


def identity_gate(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = {}
        for stamp, op, high, low, close, volume in csv.reader(stream):
            d = datetime.strptime(stamp, "%m/%d/%Y").date()
            o, h, l, c, v = map(D, (op, high, low, close, volume))
            if d in rows or not ZERO < l <= min(o, c) <= max(o, c) <= h or not v > ZERO:
                raise ValueError(f"invalid identity price slice {path.name}")
            rows[d] = c
    return (rows.get(date(2016, 12, 30), ZERO) >= 5
            and date(2017, 1, 3) in rows)


def replay(sessions, panel, quarters, pool, path, variant, bps, issuer_gate, *, execution=None,
           weight_builder=None, cap_allocator=None, weight_schedule=None, execution_end=None):
    weights_for = target_weights if weight_builder is None else weight_builder
    book = CashLedger(CAPITAL, sessions) if execution is None else execution.book
    commission_bps = getattr(execution, "commission_bps", PUBLIC_COMMISSION_BPS)
    fees = [ZERO, ZERO]
    commission, sec = ZERO, ZERO
    fills_count = pending_buy = 0
    daily, orders = [], []
    target = previous = previous_cap = None
    retry_on = None
    deferred = set()
    for i, day in enumerate(sessions):
        if day.year < 2017:
            continue
        book.advance(day)
        open_marks = {s: bars[i].opening for s, bars in panel.items()}
        closes = {s: bars[i].close for s, bars in panel.items()}
        cap, unknown = path[day]
        if day in quarters:
            target = weights_for(variant, pool, quarters[day])
        scaled = ({s: w * cap for s, w in target.items()} if cap_allocator is None
                  else cap_allocator(target, cap))
        if weight_schedule is not None:
            scaled = weight_schedule(day, scaled)
        inside_event = issuer_gate and I_START <= day <= I_END
        if inside_event and "NVDA" in scaled:
            scaled["NVDA"] = min(scaled["NVDA"], max(ZERO, D(".08") - scaled["SPY"] * NVDA_IN_SPY))
        scheduled = day in quarters and variant not in {"SPY", "QQQ"}
        full_plan = previous is None or cap != previous_cap or scheduled
        changed = {s: w for s, w in scaled.items() if previous is not None and previous.get(s) != w}
        retry = deferred and not unknown and retry_on is not None and day >= retry_on
        if (full_plan or changed or retry) and i < len(sessions) - 1 and (
                execution_end is None or day <= execution_end):
            open_nav = book.nav(open_marks)
            if full_plan:
                targets = {**dict.fromkeys(book.positions, ZERO), **scaled}
            else:
                targets = changed
                if retry:
                    targets = {**{s: scaled[s] for s in sorted(deferred)
                                  if int(open_nav * scaled[s] / open_marks[s]) > book.positions.get(s, 0)},
                               **changed}
                    deferred.clear()
            blocked = set(targets) if unknown else set()
            if execution is None:
                filled, skipped = rebalance(book, targets, blocked, open_marks, fees, slippage_bps=bps)
            else:
                recovery = previous_cap is not None and cap > previous_cap
                filled, skipped = execution.rebalance(targets, blocked, open_marks, fees, bps,
                                                      priority=scheduled or recovery,
                                                      retry=bool(retry and not full_plan))
            deferred = (deferred - targets.keys()) | {s for s, reason in skipped.items() if reason in
                                                     {"INSUFFICIENT_SETTLED_CASH", "ADDITION_BLOCKED"}}
            due = settlement_date(day, sessions)
            for item in filled:
                s, q = item["ticker"], item["units"]
                slip = D(bps) / 10000
                price = item.get("price", open_marks[s] * (ONE + slip if q > 0 else ONE - slip))
                c, x = public_fee(
                    abs(q) * price, q < 0, section31_rate(due) if q < 0 else ZERO,
                    commission_bps=commission_bps)
                if c + x != item["fee"]:
                    raise ValueError("fill fee mismatch")
                commission += c
                sec += x
            fills_count += len(filled)
            if "INSUFFICIENT_SETTLED_CASH" in skipped.values():
                pending_buy += 1
            retry_on = None
            if deferred:
                dates = ([d for d, amount in book.unsettled if amount > 0]
                         if execution is None else book.retry_dates())
                if dates:
                    retry_on = min(dates)
                elif unknown:
                    retry_on = sessions[i + 1]
            if filled or skipped:
                orders.append(dict(day=day, fills=filled, skipped=skipped, open_nav=open_nav,
                                   available=book.available, target=targets))
        previous, previous_cap = scaled, cap
        nav = book.nav(closes)
        equity = {s: q * closes[s] for s, q in book.positions.items() if q}
        unsettled = sum((amount for _, amount in book.unsettled), ZERO)
        if book.cash + unsettled + sum(equity.values(), ZERO) != nav or book.available < 0:
            raise ValueError("cash or NAV reconciliation error")
        daily.append(dict(day=day, nav=nav, cap=cap, unknown=unknown, issuer_gate=inside_event,
                          available=book.available, cash=book.cash, unsettled=unsettled,
                          exposure=sum(equity.values(), ZERO) / nav, positions=book.positions.copy(),
                          largest_direct=max(equity.values(), default=ZERO) / nav,
                          largest_stock=max((v for s, v in equity.items() if s not in (*BREADTH, "SPY", "QQQ")),
                                            default=ZERO) / nav))
    return dict(daily=daily, orders=orders, tickets=fills_count, pending_buy=pending_buy,
                fees=fees[0], commission=commission, section31=sec, slippage=fees[1])


def metrics(daily, reference, first, last):
    indices = [i for i, row in enumerate(daily) if first <= row["day"].year <= last]
    begin = indices[0]
    prev = daily[begin - 1]["nav"] if begin else CAPITAL
    baseline = reference[begin - 1]["nav"] if begin else CAPITAL
    initial = peak = prev
    peak_day = trough = recovery = daily[begin]["day"]
    mdd = ZERO
    own, market = [], []
    for i in indices:
        day, nav = daily[i]["day"], daily[i]["nav"]
        if nav > peak:
            peak, peak_day = nav, day
        drawdown = nav / peak - ONE
        if drawdown < mdd:
            mdd, trough, recovery = drawdown, day, None
            deepest_peak, start = peak, peak_day
        elif recovery is None and nav >= deepest_peak:
            recovery = day
        own.append(float(nav / prev - ONE))
        market.append(float(reference[i]["nav"] / baseline - ONE))
        prev, baseline = nav, reference[i]["nav"]
    beta = covariance(own, market) / variance(market)
    annual_intercept = 252 * (sum(own) - beta * sum(market)) / len(own)
    return dict(cagr=(prev / initial) ** (ONE / (last - first + 1)) - ONE, mdd=mdd, trough=trough,
                recovery=recovery, recovery_days=None if recovery is None else (recovery - trough).days,
                peak_day=start if mdd else daily[begin]["day"], beta=beta, annual_intercept=annual_intercept)


def episodes(daily, control):
    result = []
    start = None
    for i, row in enumerate(daily):
        if row["cap"] < ONE and start is None:
            start = i
        if start is not None and (row["cap"] == ONE or i == len(daily) - 1):
            stop = i - 1 if row["cap"] == ONE else i
            base = start - 1
            defense_base = daily[base]["nav"] if base >= 0 else CAPITAL
            control_base = control[base]["nav"] if base >= 0 else CAPITAL
            segment = [x["nav"] / defense_base - ONE for x in daily[start:stop + 1]]
            other = [x["nav"] / control_base - ONE for x in control[start:stop + 1]]
            five = min(stop + 5, len(daily) - 1)
            result.append(dict(start=daily[start]["day"], end=daily[stop]["day"], sessions=stop-start+1,
                               exit_sessions=sum(x["cap"] == 0 for x in daily[start:stop+1]),
                               control_trough=min(other), defense_trough=min(segment),
                               control_gain=other[-1], defense_gain=segment[-1],
                               false_alarm=min(other) >= D("-.02"),
                               control_rebound=control[five]["nav"]/min(x["nav"] for x in control[start:stop+1])-ONE))
            start = None
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("local", type=Path)
    args = parser.parse_args()
    if any(not p.resolve().is_relative_to(LOCAL.resolve()) for p in (args.archive, args.local)):
        parser.error("use ignored DATA/local inputs and output")
    history = Path(HISTORY)
    audit = history / "q1-2017/PROXY_2017Q1_CANDIDATE_AUDIT.csv"
    sic_file = history / "SEC_SIC_OBSERVATIONS.csv"
    sampled = cohort(audit, sic_file)
    gate = {r["symbol"]: identity_gate(args.local / f"identity-{r['symbol']}.csv")
            for rows in sampled.values() for r in rows}
    pool = {k: [r["symbol"] for r in v if gate[r["symbol"]]] for k, v in sampled.items()}
    records = {r["symbol"]: financial_records(args.local / f"CIK{r['issuer_cik']}.json")
               for rows in sampled.values() for r in rows if gate[r["symbol"]]}
    starts = dict.fromkeys(sorted(set((*BREADTH, "SPY", "QQQ", *records))), "20160104")
    dates, panel = build_panel(load_prices(args.archive, starts), starts)
    sessions = tuple(datetime.strptime(d, "%Y%m%d").date() for d in dates)
    risk = risk_inputs(sessions, panel, *(load_series(args.local / f"{s}.csv")
                                         for s in ("VIXCLS", "DCPF3M", "DTB3")))
    paths = {k: exposure_path(risk, k) for k in DEFENSE}
    quarters = quarter_inputs(sessions, records)
    cases = {}
    selections = {str(day): {k: target_weights(k, pool, facts) for k in ("quality", "value")}
                  for day, facts in quarters.items()}
    for variant in ("SPY", "QQQ", "sector", "equal", "liquidity", "quality", "value"):
        for regime in DEFENSE if variant in {"SPY", "equal", "quality"} else ("hold",):
            if regime in {"no_credit", "no_breadth"} and variant == "equal":
                continue
            for bps in (0, 10, 25) if variant in {"equal", "quality"} and regime not in {"no_credit", "no_breadth"} else (10,):
                name = f"{variant}/{regime}/{bps}"
                cases[name] = replay(sessions, panel, quarters, pool, paths[regime], variant, bps, False)
    for regime in ("half2", "exit2", "exit5"):
        cases[f"quality/{regime}/10/I"] = replay(sessions, panel, quarters, pool, paths[regime], "quality", 10, True)
    for label, exclusions in (("without_spinoffs", {"GE", "EXC"}), ("without_nvda", {"NVDA"})):
        reduced = {k: [s for s in v if s not in exclusions] for k, v in pool.items()}
        for variant in ("equal", "quality"):
            cases[f"{variant}/hold/10/{label}"] = replay(sessions, panel, quarters, reduced, paths["hold"], variant, 10, False)
    reference = cases["SPY/hold/10"]["daily"]
    for name, case in cases.items():
        daily = case["daily"]
        case["metrics"] = {f"{first}-{last}": metrics(daily, reference, first, last)
                           for first, last in ((2017, 2025), (2017, 2021), (2022, 2025),
                                               *((y, y) for y in range(2017, 2026)))}
        variant, regime, bps, *_ = name.split("/")
        if regime != "hold":
            case["episodes"] = episodes(daily, cases[f"{variant}/hold/{bps}"]["daily"])
    hashes = {p.name: digest(p) for p in (args.archive, audit, sic_file, *sorted(args.local.glob("CIK*.json")),
                                        *sorted(args.local.glob("identity-*.csv")),
                                        *(args.local / f"{s}.csv" for s in ("VIXCLS", "DCPF3M", "DTB3")))}
    result = dict(pool=pool, gate=gate, candidates=sampled, input_sha256=hashes,
                  asof={str(k): v for k, v in quarters.items()}, selections=selections,
                  risk_counts=dict(Counter(str(cap) if not unknown else "UNKNOWN"
                                           for day, (cap, unknown) in paths["exit2"].items() if day.year >= 2017)),
                  cases=cases)
    (args.local / "replay.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
