"""Local replay of the pre-registered cross-sector event sample."""

import argparse
import csv
from bisect import bisect_right
from datetime import date, datetime
from decimal import Decimal as D
import json
from pathlib import Path

from CODE.cash_ledger import CashLedger
from CODE.gim_scenario_probe import allocation
from tools.evaluate_watchlist_timing import Bar, CAPITAL, LOCAL, build_panel, load_prices
from tools.replay_gim_events import MODULES, digest, rebalance

ZERO, ONE = D(0), D(1)
WEIGHTS = {"SPY": D(".70"), "NVDA": D(".15"), "CEG": D(".15")}
ARMS = (*MODULES, "G+OVERREACT")
EVENTS = Path(__file__).resolve().parents[1] / "RESULTS/us-gim-cross-sector-blind-audit-20261108/EVIDENCE.json"


def selected_filings(rows):
    candidates = sorted((r for r in rows if r["form"] == "8-K"
                         and "2024-01-01" <= r["filingDate"] <= "2025-09-30"),
                        key=lambda r: (r["filingDate"], r["accessionNumber"]))
    substantial = {"1.01", "1.02", "8.01"}
    event = next(r for r in candidates if r["items"] & substantial and "2.02" not in r["items"])
    controls = [r for r in candidates if "7.01" in r["items"] and not r["items"] & (substantial | {"2.02"})]
    control = (next((r for r in controls if r["filingDate"] > event["filingDate"]), None)
               or next((r for r in reversed(controls) if r["filingDate"] < event["filingDate"]), None)
               or next(r for r in candidates if r["filingDate"] > event["filingDate"]
                       and "2.02" in r["items"] and not r["items"] & substantial))
    return event["accessionNumber"], control["accessionNumber"]


def filings(path):
    columns = json.loads(path.read_text(encoding="utf-8"))["filings"]["recent"]
    for values in zip(*columns.values(), strict=True):
        row = dict(zip(columns, values, strict=True))
        row["items"] = set(row["items"].split(","))
        yield row


def monitored_state(event, updates, day, *, source_available=True):
    """Resolve the verified chain as of a next-session decision date."""
    if day <= date.fromisoformat(event["published"]):
        return "NOT_YET_KNOWN"
    current = event
    known = {}
    for update in updates:
        if update["event"] != event["id"] or date.fromisoformat(update["published"]) >= day:
            continue
        if known.setdefault(update["id"], update) != update:
            return "CONFLICT"
    for update in sorted(known.values(), key=lambda u: (u["published"], u["id"])):
        if update["supersedes"] != current["id"]:
            return "CONFLICT"
        current = update
    if current["state"] == "closed":
        return "CLOSED"
    if not source_available:
        return "SOURCE_UNAVAILABLE"
    if day > date.fromisoformat(current["review_by"]):
        return "STALE"
    return current["state"].upper()


def issuer_gate(event, state):
    if state == "CONFIRMED":
        return "confirmed"
    if state == "CONFLICT" or (event["state"] == "confirmed" and state in {"STALE", "SOURCE_UNAVAILABLE"}):
        return "unknown"
    return None


def issuer_rollup(events, updates, issuer, day):
    gates = {issuer_gate(e, monitored_state(e, updates, day))
             for e in events if e["issuer"] == issuer}
    if "unknown" in gates:
        return "REVIEW_BEFORE_ADDITIONS"
    return "KEEP_ISSUER_CAP" if "confirmed" in gates else "NO_ACTIVE_ISSUER_CAP"


def fund_weight(snapshot, issuer, day):
    if date.fromisoformat(snapshot["published"]) >= day or issuer not in snapshot["holdings"]:
        return "UNKNOWN", None
    if (day - date.fromisoformat(snapshot["as_of"])).days > 180:
        return "STALE", None
    value = snapshot["holdings"][issuer][1]
    return ("KNOWN_WEIGHT" if value else "KNOWN_ZERO"), D(value) / D(snapshot["assets"])


def quality_cap(financial):
    revenue, cfo, capex, _ = financial["current"]
    prior, prior_cfo, prior_capex, _ = financial["prior"]
    current_margin = D(cfo - capex) / D(revenue)
    prior_margin = D(prior_cfo - prior_capex) / D(prior)
    return D(".06") if revenue <= prior and current_margin < prior_margin else None


def replay(event, evidence, sessions, panel, *, stress, arm, bps, dividends=None):
    first = bisect_right(sessions, date.fromisoformat(event["published"]))
    book = CashLedger(CAPITAL, sessions)
    issuer = event["issuer"]
    snapshot = evidence["snapshots"][event["snapshot"]]
    financial = evidence["financials"][event["financial"]]
    fees = [ZERO, ZERO]
    daily = []
    previous = {}
    dividends = dividends or {}
    retry_on = None
    for i in range(first - 3, first + 10):
        day = sessions[i]
        book.advance(day)
        for symbol, cash, pay_date in dividends.get(day, ()):
            book.dividend(f"{symbol}-{day}", symbol, cash, pay_date)
        eligible = i >= first
        g_cap = D(".50") if stress and first <= i < first + 3 else ONE
        i_state = monitored_state(event, evidence["updates"], day)
        fund_status, fraction = fund_weight(snapshot, issuer, day)
        m_cap = quality_cap(financial) if eligible and "M" in arm else None
        rule = None
        if eligible and arm in {"G+I", "G+I+M", "G+OVERREACT"}:
            gate = "confirmed" if arm == "G+OVERREACT" else issuer_gate(event, i_state)
            if gate:
                rule = (issuer, gate, D(".08") if gate == "confirmed" else None, {"SPY": fraction})
        weights, blocked, _ = allocation(g_cap, WEIGHTS, {"SPY"}, "proportional", rule,
                                         {issuer: m_cap} if m_cap is not None else None)
        marks = {s: panel[s][i].opening for s in WEIGHTS}
        closes = {s: panel[s][i].close for s in WEIGHTS}
        before = book.available
        changes = {s: w for s, w in weights.items() if previous.get(s) != w}
        if retry_on is not None and day >= retry_on:
            changes = weights
            retry_on = None
        orders, skipped = rebalance(book, changes, blocked, marks, fees, slippage_bps=bps) if changes else ([], {})
        if any(v == "INSUFFICIENT_SETTLED_CASH" for v in skipped.values()):
            sale_dates = [due for due, delta in book.unsettled if delta > ZERO]
            retry_on = min(sale_dates) if sale_dates else None
        previous = weights
        nav = book.nav(closes)
        actual = {s: closes[s] * book.positions.get(s, 0) / nav for s in WEIGHTS}
        daily.append({"date": day, "g_cap": g_cap, "i": i_state, "m_cap": m_cap,
                      "fund_status": fund_status, "target": weights, "actual": actual,
                      "issuer_exposure": None if fraction is None else actual[issuer] + actual["SPY"] * fraction,
                      "shares": book.positions.copy(), "available_before": before,
                      "available": book.available, "unsettled": book.unsettled,
                      "nav": nav, "fills": orders, "skipped": skipped,
                      "reason": "REBALANCE" if orders else ("ORDER_REJECTED" if skipped else "NO_TARGET_CHANGE")})
    baseline = daily[2]["nav"]
    peak, mdd = baseline, ZERO
    for row in daily[3:]:
        peak = max(peak, row["nav"])
        mdd = min(mdd, row["nav"] / peak - ONE)
    return {"id": event["id"], "arm": arm, "stress": stress, "slippage_bps": bps,
            "gain": daily[-1]["nav"] / baseline - ONE, "mdd": mdd,
            "gain_5": daily[7]["nav"] / baseline - ONE,
            "gain_9": daily[11]["nav"] / baseline - ONE,
            "fee": fees[0], "slippage": fees[1], "daily": daily}


def passive(sessions, panel, symbol):
    book = CashLedger(CAPITAL, sessions)
    navs = []
    for i, day in enumerate(sessions):
        if day.year < 2017:
            continue
        book.advance(day)
        if not navs:
            rebalance(book, {symbol: ONE}, set(), {symbol: panel[symbol][i].opening}, [ZERO, ZERO])
        navs.append(book.nav({symbol: panel[symbol][i].close}))
    peak, mdd = CAPITAL, ZERO
    for nav in navs:
        peak = max(peak, nav)
        mdd = min(mdd, nav / peak - ONE)
    return {"symbol": symbol, "end": navs[-1], "cagr": (navs[-1] / CAPITAL) ** (ONE / 9) - ONE, "mdd": mdd}


def local_unadjusted(directory, sessions, evidence):
    """Validate a second price source for private evaluation only."""
    core = LOCAL / "us-free-ohlcv-proxy-and-universe-20261107" / "kibot-SPY.csv"
    paths = {"SPY": core, **{s: directory / f"kibot-{s}.csv" for s in ("NVDA", "CEG")}}
    panel = {}
    for symbol, path in paths.items():
        prices = {}
        with path.open(newline="", encoding="utf-8-sig") as stream:
            for stamp, op, high, low, close, volume in csv.reader(stream):
                day = datetime.strptime(stamp, "%m/%d/%Y").date()
                o, h, l, c, v = map(D, (op, high, low, close, volume))
                if day > date(2025, 12, 31) or day in prices or not ZERO < l <= min(o, c) <= max(o, c) <= h or v <= ZERO:
                    raise ValueError(f"invalid unadjusted bar: {symbol} {day}")
                prices[day] = Bar(o, c, v)
        panel[symbol] = [prices.get(day) for day in sessions]
    dividends = {
        date(2024, 8, 12): [("CEG", D(".3525"), date(2024, 9, 6))],
        date(2025, 3, 7): [("CEG", D(".3878"), date(2025, 3, 18))],
        date(2025, 3, 12): [("NVDA", D(".01"), date(2025, 4, 2))],
    }
    valuations, rows = {}, []
    for event in evidence["events"]:
        first = bisect_right(sessions, date.fromisoformat(event["published"]))
        for symbol, bars in panel.items():
            if any(b is None for b in bars[first - 3:first + 10]):
                raise ValueError(f"incomplete unadjusted window: {event['id']} {symbol}")
        issuer = event["issuer"]
        financial = evidence["financials"][event["financial"]]
        ttm_eps = D(financial["prior_year_eps"]) + D(str(financial["current"][3])) - D(str(financial["prior"][3]))
        valuations[event["id"]] = {"basis_day": sessions[first - 1], "ttm_eps": ttm_eps,
                                    "price_to_earnings": panel[issuer][first - 1].close / ttm_eps}
        rows.extend(replay(event, evidence, sessions, panel, stress=False, arm=arm, bps=10, dividends=dividends)
                    for arm in ARMS)
    return {"valuations": valuations, "cases": rows, "raw_sha256": {s: digest(p) for s, p in paths.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("local", type=Path)
    parser.add_argument("--private-unadjusted", action="store_true")
    args = parser.parse_args()
    if any(not p.resolve().is_relative_to(LOCAL.resolve()) for p in (args.archive, args.local)):
        parser.error("use ignored DATA/local paths")
    evidence = json.loads(EVENTS.read_text(encoding="utf-8"))
    for stamp, snapshot in evidence["snapshots"].items():
        snapshot["as_of"] = stamp
    for issuer, cik in (("NVDA", "0001045810"), ("CEG", "0001868275")):
        path = args.local / f"CIK{cik}.json"
        actual = selected_filings(filings(path))
        expected = tuple(e["accession"] for e in evidence["events"] if e["issuer"] == issuer)
        if actual != expected:
            raise ValueError(f"selection mismatch for {issuer}: {actual} != {expected}")
    starts = {"SPY": "20160104", "QQQ": "20160104", "NVDA": "20160104", "CEG": "20220202"}
    days, panel = build_panel(load_prices(args.archive, starts), starts)
    sessions = tuple(date(int(d[:4]), int(d[4:6]), int(d[6:])) for d in days)
    rows = [replay(event, evidence, sessions, panel, stress=stress, arm=arm, bps=bps)
            for event in evidence["events"] for stress in (False, True) for arm in ARMS for bps in (0, 10, 25)]
    result = {"archive_sha256": digest(args.archive), "evidence_sha256": digest(EVENTS),
              "lifecycle": {
                  "2025-05-14_NVDA": issuer_rollup(evidence["events"] + evidence["supplemental_events"],
                                                 evidence["updates"], "NVDA", date(2025, 5, 14)),
                  "2025-01-28_CEG": issuer_rollup(evidence["events"], evidence["updates"], "CEG", date(2025, 1, 28)),
              },
              "cases": rows, "passive": [passive(sessions, panel, s) for s in ("SPY", "QQQ")]}
    if args.private_unadjusted:
        private = local_unadjusted(args.local, sessions, evidence)
        (args.local / "unadjusted.private.json").write_text(json.dumps(private, indent=2, default=str), encoding="utf-8")
    (args.local / "replay.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
