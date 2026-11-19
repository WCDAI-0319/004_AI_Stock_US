"""Run the registered C1 portfolio with a cash-funded, frozen preopen batch."""
import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from datetime import date
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
from statistics import mean

from CODE.cash_ledger import public_fee, section31_rate
from CODE.preopen_batch import TICKET_LIMIT, build_batch, execute_batch
from tools.evaluate_watchlist_timing import CAPITAL, LOCAL, build_panel, load_prices
from tools.replay_forward_pool import last_execution_day
from tools.replay_fubon_buying_power import BrokerExecution, plain
from tools.replay_g_etf_priority import prepare
from tools.replay_gim_satellite import I_END, ONE, ZERO, target_weights
from tools.replay_gim_timing import ARCHIVE, inputs
from tools.replay_portfolio_discovery import fixed_calendar, prior_trend, window

TASK = "us-c1-portfolio-prototype-20261110"
ETFS = ("QQQ", "SMH", "XLK", "XLI", "XLU")
I_FIRST = date(2025, 1, 14)
SCENARIOS = {
    "25c_10s": (25, 10, D(".0005")), "25c_0s": (25, 0, D(".0005")),
    "25c_25s": (25, 25, D(".0005")), "50c_10s": (50, 10, D(".0005")),
    "0c_0s": (0, 0, D(".0005")), "100c_10s": (100, 10, D(".0005")),
    "25c_10s_low_capacity": (25, 10, D(".0001")),
}
BENCHMARKS = ("passive", "SPY", "QQQ", "SMH", "etf_70_30", "quality_70_30")


def market_context(sessions, panel, pool, quarter_rows, candidates):
    """Build the decision tape using completed sessions and carried PIT facts."""
    quarter_facts, context = {}, {}
    stock_group = {s: group for group, members in pool.items() for s in members}
    for i, day in enumerate(sessions):
        if day.year < 2017:
            continue
        if day in quarter_rows:
            quarter_facts = quarter_rows[day]
        marks = {s: panel[s][i-1].close for s in panel}
        rank, denied, adv, drawdowns = {}, {}, {}, {}
        for symbol, bars in panel.items():
            adv[symbol] = mean(bar.volume for bar in bars[i-20:i])
            if symbol not in candidates:
                continue
            if symbol in stock_group:
                fact = quarter_facts.get(symbol)
                if (not fact or fact["status"] != "ELIGIBLE" or fact.get("margin") is None
                        or fact["margin"] <= ZERO):
                    denied[symbol] = "M_INELIGIBLE_OR_UNKNOWN"
                    continue
                if fact["filed"] >= day:
                    raise ValueError("PIT filing is not available before decision")
            if not prior_trend(panel, symbol, i):
                denied[symbol] = "BELOW_TREND"
                continue
            momentum = marks[symbol] / bars[i-127].close - ONE
            drawdowns[symbol] = marks[symbol] / max(bar.close for bar in bars[i-63:i]) - ONE
            rank[symbol] = momentum
        context[day] = dict(i=i, marks=marks, rank=rank, rejected=denied, adv=adv, drawdowns=drawdowns,
                            cap=ONE if prior_trend(panel, "SPY", i) else D(".5"),
                            filings={s: (r.get("filed"), r.get("accession"), r.get("status"))
                                     for s,r in quarter_facts.items() if r},
                            issuer_block={"NVDA": "I_BLOCK"} if I_FIRST <= day <= I_END else {})
    return context, stock_group


def select_targets(previous, data, stock_group, monthly):
    ordered = sorted(data["rank"], key=lambda s: (-data["rank"][s], s))
    retained = [s for s in ordered if s in previous and data["drawdowns"][s] >= D("-.15")]
    if not monthly:
        return tuple(retained)
    preferred = [s for s in retained if s in ordered[:8]]
    used_groups, result = set(), []
    for s in dict.fromkeys(preferred + ordered):
        if data["rank"][s] <= ZERO or data["drawdowns"][s] < D("-.15"):
            continue
        group = stock_group.get(s)
        if group is not None and (group in used_groups or len(used_groups) == 3):
            continue
        if group is not None:
            used_groups.add(group)
        result.append(s)
        if len(result) == 5:
            break
    return tuple(result)


def control_weights(name, candidates, pool, facts):
    if name in ("SPY", "QQQ", "SMH"):
        return {name: ONE}
    if name == "passive":
        return dict.fromkeys(candidates, ONE/len(candidates))
    if name == "etf_70_30":
        return {"QQQ": D(".70"), **dict.fromkeys(("XLK","XLI","XLU"), D(".10"))}
    return target_weights("quality", pool, facts)


def replay(name, scenario, sessions, panel, bank, pool, quarter_facts, candidates, context, stock_group, end, *, policy=None, rebalance_calendar=None, allocation=None):
    commission, slip, fraction = scenario
    book = BrokerExecution(sessions, bank, "BANK_ONLY", commission_bps=commission).book
    monthly = fixed_calendar(sessions, "month") if rebalance_calendar is None else rebalance_calendar
    rows, selected = [], ()
    desired, old_weights = {}, {}
    old_nav, old_positions = CAPITAL, {}
    expected_cash, pending = CAPITAL, defaultdict(lambda: ZERO)
    last_day = None
    for day, info in context.items():
        i, marks = info["i"], info["marks"]
        book.advance(day)
        due_today = {d: pending.pop(d) for d in sorted(pending) if d <= day}
        expected_cash += sum(due_today.values(), ZERO)
        opening_cash, buying_power = book.cash, book.available
        if opening_cash != expected_cash or buying_power != expected_cash + sum(
                (a for d, a in book.unsettled if a < ZERO), ZERO):
            raise ValueError(f"cash or purchase reserve mismatch before trading {day}")
        if name == "prototype":
            refresh = day in monthly
            if policy is None:
                selected = select_targets(selected, info, stock_group, refresh)
                blocked = info["issuer_block"]
                weights = dict.fromkeys(selected, D(".2")*info["cap"])
            else:
                selected, blocked, weights, trace = policy(day, info, selected, book.positions, refresh)
        else:
            refresh = not rows or (name not in ("SPY","QQQ","SMH") and day in quarter_facts)
            weights = control_weights(name, candidates, pool, quarter_facts[day]) if refresh else old_weights
            blocked = {}
        nav_reference = book.nav(marks)
        if nav_reference != old_nav:
            raise ValueError(f"settlement changed economic NAV before execution {day}")
        for symbol in sorted(old_weights.keys() | weights.keys()):
            weight = weights.get(symbol, ZERO)
            if refresh or weight != old_weights.get(symbol, ZERO):
                desired[symbol] = int(nav_reference*weight / marks[symbol])
        old_weights = weights
        planned_shares = desired
        if allocation is not None:
            planned_shares = allocation.plan(day, info, book.positions, desired, weights,
                                             nav_reference, buying_power, refresh)
        demands = {s: target-book.positions.get(s, 0) for s,target in planned_shares.items()
                   if target != book.positions.get(s, 0)}
        tickets, excluded = (), []
        if day <= end:
            tickets, excluded = build_batch(book, demands, marks, blocked, commission)
        else:
            excluded = [dict(symbol=s, shares=q, reason="SETTLEMENT_CUTOFF") for s,q in demands.items()]
        if sum(t.reserve for t in tickets) > buying_power:
            raise ValueError("tickets reserve more than preopen buying power")
        ticket_symbols = {ticket.symbol for ticket in tickets}
        openings = {s: panel[s][i].opening for s in sorted(ticket_symbols)}
        capacity = {s: int(q*fraction) for s,q in info["adv"].items()}
        fills = execute_batch(book, tickets, openings, capacity, commission, slip)
        after_positions = old_positions.copy()
        close = {s: panel[s][i].close for s in sorted(old_positions.keys() | ticket_symbols)}
        realized = {}
        for fill in fills:
            q, s = fill["shares"], fill["symbol"]
            if not q:
                continue
            market, bank_due = book.dates(day, q < 0)
            fee_parts = public_fee(abs(q)*fill["price"], q < 0, section31_rate(market) if q < 0 else ZERO,
                                   commission_bps=commission)
            movement = -q*fill["price"]-sum(fee_parts)
            if (fee_parts != (fill["commission"], fill["section31"])
                    or fill["bank_amount"] != movement or fill["bank_due"] != bank_due
                    or fill["market_due"] != market or fill["matched"]):
                raise ValueError("trade amounts, dates or non-recycled cash do not reconcile")
            pending[bank_due] += movement
            after_positions[s] = after_positions.get(s, 0) + q
            realized[s] = q * (close[s] - fill["price"]) - fill["fee"]
        pnl = {s: q*(close[s]-marks[s]) for s,q in old_positions.items() if q}
        for s,v in realized.items():
            pnl[s] = pnl.get(s,ZERO)+v
        nav = book.nav(close)
        invested = sum((q*close[s] for s,q in book.positions.items()), ZERO)
        largest = max((q*close[s] for s,q in book.positions.items()), default=ZERO)
        if (after_positions != book.positions or min(book.positions.values(), default=0) < 0
                or nav != expected_cash + sum(pending.values(), ZERO) + invested
                or abs(nav-old_nav-sum(pnl.values(), ZERO)) > D("1e-17") or book.bank_available < ZERO
                or len(tickets) != len(fills)):
            raise ValueError(f"ledger continuity failed {day}")
        rows.append(dict(day=day, asof=sessions[i-1], previous_day=last_day, nav=nav, prior_nav=old_nav,
                         cash=book.cash, buying_power=book.available, opening_buying_power=buying_power,
                         postings=[(d,v) for d,v in due_today.items()], pending=book.unsettled,
                         exposure=invested/nav, largest=largest/nav, positions=book.positions.copy(), pnl=pnl,
                         targets=weights, target_shares=desired.copy(), selected=selected, g_cap=info["cap"],
                         rank=info["rank"] if name == "prototype" else {}, issuer_add_blocks=blocked,
                         trailing_drawdown=info["drawdowns"] if name == "prototype" else {},
                         planned_capacity={t.symbol: capacity[t.symbol] for t in tickets},
                         candidate_rejects=info["rejected"] if name == "prototype" else {},
                         filings=info["filings"] if name == "prototype" else {},
                         tickets=[asdict(t) for t in tickets], excluded=excluded, executions=fills))
        if policy is not None:
            rows[-1]["policy_trace"] = trace
        if allocation is not None:
            rows[-1]["allocation"] = allocation.observe(day, tickets, fills, book.available)
            rows[-1]["effective_target_shares"] = planned_shares
        old_nav, old_positions, last_day = nav, book.positions.copy(), day
    return rows


def stats(rows, years):
    result = window(rows, rows[0]["prior_nav"], years)
    fills = [f for r in rows for f in r["executions"]]
    executions = [(r, f) for r in rows for f in r["executions"] if f["shares"]]
    result.update(
        days=len(rows), orders=len(fills), max_tickets=max(len(r["tickets"]) for r in rows),
        execution_status=dict(Counter(f["status"] for f in fills)),
        rejected_orders=dict(Counter(f["reason"] for r in rows for f in r["excluded"])),
        sell_gaps=sum(1 for r in rows for f in r["executions"] if f["remainder"] < 0),
        cash_ratio=mean(ONE-r["exposure"] for r in rows),
        avg_buying_power=mean(r["buying_power"] for r in rows),
        avg_exposure=mean(r["exposure"] for r in rows),
        avg_largest=mean(r["largest"] for r in rows),
        max_largest=max(r["largest"] for r in rows),
        notional=sum((abs(f["shares"])*f["price"] for _, f in executions), ZERO),
        yearly_two_way_turnover=sum((abs(f["shares"])*f["price"]/r["prior_nav"] for r,f in executions),ZERO)/years,
        **{k: sum((f[k] for _, f in executions), ZERO) for k in ("commission", "section31", "slippage")})
    pnl = defaultdict(lambda: ZERO)
    for r in rows:
        for s,v in r["pnl"].items():
            pnl[s] += v
    result["symbol_net_pnl"] = dict(pnl)
    return result


def serialize(data):
    return (json.dumps(plain(data), sort_keys=True, separators=(",", ":"))+"\n").encode()


def replay_inputs():
    sessions, panel, quarter_facts, pool, _, _, _, _ = inputs()
    confirmed, _, _, bank, frozen, _, _ = prepare()
    if sessions != confirmed:
        raise ValueError("Equity and ETF calendars diverged")
    _, extra = build_panel(load_prices(ARCHIVE, dict.fromkeys(("SPY", "SMH"), "20160104")),
                           dict.fromkeys(("SPY", "SMH"), "20160104"))
    if panel["SPY"] != extra["SPY"]:
        raise ValueError("SPY mark mismatch")
    panel["SMH"] = extra["SMH"]
    candidates = tuple(sorted({*ETFS, *(s for group in pool.values() for s in group)}))
    panel = {s: panel[s] for s in (*candidates, "SPY")}
    context, stock_group = market_context(sessions, panel, pool, quarter_facts, candidates)
    end = last_execution_day(sessions, bank)
    return sessions, panel, bank, pool, quarter_facts, candidates, context, stock_group, end, frozen


def run(output):
    *args, frozen = replay_inputs()
    sessions, _, _, _, _, candidates, context, stock_group, end = args
    results, hashes = {}, {}
    output.mkdir(parents=True, exist_ok=True)
    with (output/"LEDGERS.jsonl").open("wb") as stream:
        full_digest = hashlib.sha256()
        for fee_name, scenario in SCENARIOS.items():
            results[fee_name], hashes[fee_name] = {}, {}
            for name in ("prototype", *BENCHMARKS):
                rows = replay(name, scenario, *args)
                if len(rows) != 2262:
                    raise ValueError("incomplete calendar")
                results[fee_name][name] = {
                    **stats(rows, 9),
                    "annual": {y: stats([r for r in rows if r["day"].year == y], 1)
                               for y in range(2017, 2026)},
                }
                account = serialize({"scenario": fee_name, "name": name, "daily": rows})
                hashes[fee_name][name] = hashlib.sha256(account).hexdigest()
                stream.write(account)
                full_digest.update(account)
    baseline = results["25c_10s"]
    best = max(BENCHMARKS, key=lambda name: baseline[name]["end_nav"])
    breakeven = {fee: values["prototype"]["end_nav"]-values[best]["end_nav"] for fee,values in results.items()}
    for fee_name, values in results.items():
        print(fee_name, "prototype", round(values["prototype"]["cagr"]*100, 2),
              "vs", best, round(values[best]["cagr"]*100, 2), "USD gap", round(breakeven[fee_name],2))
    metrics = serialize({"accounts": results, "cost_scenarios": SCENARIOS, "best_control": best,
                         "paired_terminal_delta": breakeven, "target_nav": CAPITAL*D("1.5")**9})
    (output/"METRICS.json").write_bytes(metrics)
    (output/"RECEIPT.json").write_bytes(serialize({
        "data": frozen, "candidates": candidates, "stock_groups": stock_group, "last_order": end,
        "first_signal_asof": sessions[context[next(iter(context))]["i"]-1], "first_day": next(iter(context)), "last_day": sessions[-1],
        "local_ledgers_sha256": full_digest.hexdigest(), "metrics_sha256": hashlib.sha256(metrics).hexdigest(),
        "account_sha256": hashes,
    }))


def audit_saved(output):
    receipt = json.loads((output/"RECEIPT.json").read_bytes())
    metrics_bytes = (output/"METRICS.json").read_bytes()
    if hashlib.sha256(metrics_bytes).hexdigest() != receipt["metrics_sha256"]:
        raise ValueError("saved metric digest mismatch")
    metrics = json.loads(metrics_bytes)["accounts"]
    complete, max_tickets, full_digest, diagnostics = 0, 0, hashlib.sha256(), {}
    seen = set()
    with (output/"LEDGERS.jsonl").open("rb") as stream:
        for line in stream:
            full_digest.update(line)
            account = json.loads(line)
            fee, name, rows = account["scenario"], account["name"], account["daily"]
            if (fee, name) in seen or len(rows) != 2262 or (
                    hashlib.sha256(line).hexdigest() != receipt["account_sha256"][fee][name]):
                raise ValueError("saved account identity mismatch")
            seen.add((fee, name))
            prior_nav, prior_day = CAPITAL, None
            totals = dict.fromkeys(("commission","section31","slippage"),ZERO)
            full_exits, last_exit, quick_reentry = 0, {}, []
            stock_positions = set()
            previous = {}
            orders = Counter()
            for i,r in enumerate(rows):
                if (r["previous_day"] != prior_day or (prior_day and prior_day != r["asof"])
                        or r["asof"] >= r["day"] or D(r["prior_nav"]) != prior_nav
                        or D(r["opening_buying_power"]) < ZERO or D(r["buying_power"]) < ZERO):
                    raise ValueError("saved account continuity mismatch")
                tickets, executions = r["tickets"], r["executions"]
                max_tickets = max(max_tickets, len(tickets))
                if (len(tickets) > TICKET_LIMIT or len({t["symbol"] for t in tickets}) != len(tickets)
                        or sum(D(t["reserve"]) for t in tickets) > D(r["opening_buying_power"])):
                    raise ValueError("saved batch invariant failed")
                for t,f in zip(tickets,executions,strict=True):
                    q = f["shares"]
                    orders[f["status"]] += 1
                    if (t["id"] != f["id"] or t["symbol"] != f["symbol"] or t["expiry"] != "OPEN_ONLY"
                            or q*t["shares"] < 0 or abs(q) > min(abs(t["shares"]), r["planned_capacity"][t["symbol"]])
                            or t["shares"] != q + f["remainder"]):
                        raise ValueError("saved execution violated frozen order")
                    if not q:
                        continue
                    price = D(f["price"])
                    if (q > 0 and (price > D(t["limit"]) or q*price+D(f["fee"]) > D(t["reserve"]))) or (
                            q < 0 and price < D(t["limit"])):
                        raise ValueError("saved execution crossed its price or cash limit")
                    for k in totals:
                        totals[k] += D(f[k])
                for symbol in previous:
                    if previous[symbol] > 0 and not r["positions"].get(symbol,0):
                        full_exits += 1
                        last_exit[symbol] = i
                for symbol,q in r["positions"].items():
                    if q > 0 and symbol in receipt["stock_groups"]:
                        stock_positions.add(symbol)
                    if q > 0 and not previous.get(symbol,0) and symbol in last_exit:
                        elapsed = i-last_exit.pop(symbol)
                        if elapsed <= 20:
                            quick_reentry.append(elapsed)
                previous = r["positions"]
                prior_day, prior_nav = r["day"], D(r["nav"])
            stats = metrics[fee][name]
            if (prior_nav != D(stats["end_nav"]) or any(totals[k] != D(stats[k]) for k in totals)
                    or dict(orders) != stats["execution_status"]):
                raise ValueError("saved trade totals failed")
            if fee == "25c_10s" and name == "prototype":
                diagnostics = {
                    "liquidation_events":full_exits,
                    "same_symbol_reentries_within_20_sessions":len(quick_reentry),
                    "quick_reentry_mean_sessions":mean(quick_reentry),
                    "stocks_actually_held":sorted(stock_positions),
                    "g_half_target_days":sum(D(r["g_cap"]) == D(".5") for r in rows),
                    "nonzero_stock_days":sum(any(q and s in receipt["stock_groups"]
                                                 for s,q in r["positions"].items()) for r in rows),
                    "prototype_cutoff_rejections":stats["rejected_orders"].get("SETTLEMENT_CUTOFF",0),
                }
            complete += 1
    if complete != len(SCENARIOS)*(len(BENCHMARKS)+1) or full_digest.hexdigest() != receipt["local_ledgers_sha256"]:
        raise ValueError("saved full ledger hash or account coverage failed")
    evidence = {"accounts":complete,"account_days":complete*2262,"max_tickets":max_tickets,
                "prototype_diagnostics":diagnostics,"status":"PASS"}
    (output/"AUDIT.json").write_bytes(serialize(evidence))
    print(json.dumps(evidence,sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=LOCAL/TASK)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    if args.audit:
        audit_saved(args.output)
    else:
        run(args.output)
