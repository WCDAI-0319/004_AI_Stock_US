"""IPO warm-up checks using dated issuer identity, historical filings, and the pre-existing price archive."""
from collections import Counter, defaultdict
from decimal import Decimal
import json
from pathlib import Path

from tools.database_audit import window
from tools.database_selection import load_csv
from tools.fundamental_metrics import normalize_filings, operating_snapshot
from tools.historical_research_db import ARCHIVE, digest, price_members


def read_archive(cases):
    starts = {r["ticker"]: r["first_trade"] for r in cases}
    prices = {ticker: {} for ticker in starts}
    symbols = set(starts)
    for _, day, raw in price_members(ARCHIVE, symbols, symbols):
        ticker = raw["ticker"]
        if day is None or day < starts[ticker]:
            continue
        o, h, low, close, vol = tuple(Decimal(raw[k]) for k in ("o", "h", "l", "c", "v"))
        if 0 < low <= min(o, close) <= max(o, close) <= h and vol > 0:
            prices[ticker][day] = o, h, low, close, vol
    return prices


def finance(cases, local):
    from tools.fundamental_sources import WORK as OLD_WORK
    import time

    source = OLD_WORK / "frozen-companyfacts-receipts.json"
    receipts = json.loads(source.read_bytes())
    clocks = json.loads((OLD_WORK / "inventory.json").read_bytes())["accepted"]
    own = local / "ipo-companyfacts-receipts.json"
    cached = json.loads(own.read_bytes()) if own.exists() else {}
    # The existing SEC client writes downloaded public facts to its previous cache location,
    # so use this job's workspace with the same direct endpoint.
    from urllib.error import HTTPError
    from urllib.request import Request, urlopen
    blocked = any(v["status"] in ("HTTP_403", "HTTP_429") for v in cached.values())
    for case in cases:
        cik = case["cik"]
        if cik in receipts or cik in cached or blocked:
            continue
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        file = local / f"CIK{cik}.json"
        try:
            with urlopen(Request(url, headers={"User-Agent": "004 Historical Research/1.0", "Accept": "application/json"}), timeout=12) as stream:
                raw = stream.read()
            if str(json.loads(raw)["cik"]).zfill(10) != cik:
                raise ValueError("SEC CIK differs from IPO identity")
            file.write_bytes(raw)
            cached[cik] = {"status": "HTTP_200", "url": url, "path": str(file), "sha256": digest(file)}
        except HTTPError as error:
            cached[cik] = {"status": f"HTTP_{error.code}", "url": url}
            blocked = error.code in (403, 429)
        except (OSError, ValueError) as error:
            cached[cik] = {"status": "SOURCE_UNAVAILABLE", "url": url, "error": str(error)}
        time.sleep(0.5)
    own.write_text(json.dumps(cached, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    financial, publication = {}, {}
    for case in cases:
        cik = case["cik"]
        row = receipts.get(cik, cached.get(cik, {"status": "UNKNOWN"}))
        if "path" in row:
            p = Path(row["path"])
            if digest(p) != row["sha256"]:
                raise ValueError("IPO financial source hash differs from receipt")
            parsed = json.loads(p.read_bytes())
            assert str(parsed["cik"]).zfill(10) == cik
            financial[cik] = normalize_filings(parsed, clocks, filed_start="20160101")
        publication[cik] = {k: v for k, v in row.items() if k not in ("path", "error")}
    return financial, publication


def input_check(calendar, quotes, long_history_stock, sources):
    from tools.quarterly_mixed_research import (OUT, WORK, PERIODS, HISTORY, write, save, record_returns, pairwise, top10)

    cases = load_csv(OUT / "IPO_IDENTITIES.csv")
    assert all("20170101" <= r["first_trade"] <= "20251231" for r in cases)
    pinned = json.loads((HISTORY / "SOURCES.json").read_bytes())
    archive_sha = digest(ARCHIVE)
    assert any(row[1] == archive_sha and row[2] == "price" for row in pinned["database_sources"])
    prices = read_archive(cases)
    reporting, cash_receipts = finance(cases, WORK)
    sources.update(ipo_archive_sha256=archive_sha, ipo_identity_manifest_sha256=digest(OUT / "IPO_IDENTITIES.csv"),
                   ipo_financial_receipts=cash_receipts)
    marks = defaultdict(list)
    audit_rows = []
    for case in cases:
        ticker, cik, listed = [case[k] for k in ("ticker", "cik", "first_trade")]
        b = prices[ticker]
        for y in range(int(listed[:4]), 2026):
            for q in range(1, 5):
                period = f"{y}Q{q}"
                entry, _, _, _ = window(period, calendar)
                cutoff = calendar[calendar.index(entry)-1]
                # Check first four eligible decision snapshots after listing.
                if cutoff < listed or int(cutoff[:4])-int(listed[:4]) > 1:
                    continue
                days = [d for d in calendar if listed <= d <= cutoff]
                if len(days) > 190:
                    continue
                covered = sum(d in b for d in days)
                history = len(days) >= 64 and all(d in b for d in days[-64:]) and listed in b
                adv = sum(b[d][3]*b[d][4] for d in days[-20:])/20 if history else None
                liquidity = history and b[cutoff][3] >= 5 and adv >= 10000000
                ret = b[cutoff][3]/b[days[-64]][3]-1 if history else None
                spy = quotes("SPY")
                rel = ret - (spy[cutoff][3] / spy[days[-64]][3] - 1) if history else None
                report = operating_snapshot(reporting.get(cik, []), cutoff)
                market = ret is not None and ret > 0 and rel > 0
                added = history and 64 <= len(days) <= 126 and liquidity and market and report.get("improves") is True
                if listed not in b:
                    reason = "FIRST_TRADE_OR_UNIQUE_ARCHIVE_UNVERIFIED"
                elif len(days) >= 127:
                    reason = "USE_REGULAR_PATH"
                elif not history:
                    reason = "WARMUP_OR_PRICE_GAP"
                elif not liquidity:
                    reason = "PRICE_OR_LIQUIDITY_GATE"
                elif not market:
                    reason = "MARKET_GATE"
                elif not report.get("improves"):
                    reason = "OPERATING_NOT_OBSERVABLE_OR_GATE_FAILED"
                else:
                    reason = "NEW_LISTING_63_RETURN_PATH"
                fields = {"period": period, "cutoff": cutoff, "ticker": ticker, "issuer": cik, "kind": "STOCK",
                          "coarse_group": "IPO_UNKNOWN_EXPOSURE", "scheduled_sessions": len(days),
                          "valid_sessions": covered, "regular_127_days": len(days) >= 127 and all(d in b for d in days[-127:]),
                          "has_63_returns": history, "adv20_adjusted_proxy": adv, "relative63": rel, "return63": ret,
                          "eligible_increment": added, "reason": reason, "operating_status": report["status"],
                          "filed": report.get("filed"), "accession": report.get("accession"), "clock": report.get("clock")}
                audit_rows.append(fields)
                if added and period in PERIODS and ticker not in {r["ticker"] for r in long_history_stock[period]}:
                    marks[period].append(fields)
    signals, effects = [], []
    for period in PERIODS:
        entry, close, exit_day, days = window(period, calendar)
        common = calendar[calendar.index(entry)-64:calendar.index(entry)]
        baseline = []
        for row in long_history_stock[period]:
            b, spy = quotes(row["ticker"]), quotes("SPY")
            excess = b[common[-1]][3]/b[common[0]][3] - spy[common[-1]][3]/spy[common[0]][3]
            baseline.append({**row, "relative63": excess})
        for method, pool in (("STOCK_63_FIXED", baseline), ("STOCK_63_WITH_IPO", baseline + marks[period])):
            unique = {}
            for row in sorted(pool, key=lambda r: (-r["relative63"], r["ticker"])):
                unique.setdefault(row["issuer"], row)
            selected = top10(list(unique.values()))
            signals.extend({"period": period, "method": method, "rank": i, "ticker": r["ticker"],
                            "ipo_increment": r.get("eligible_increment", False)} for i, r in enumerate(selected, 1))
            new_names = {r["ticker"] for r in selected if r.get("eligible_increment")}
            rows, _, _ = record_returns(method, period, selected, lambda t: prices[t] if t in new_names else quotes(t),
                                        entry, close, exit_day, days, None)
            effects.extend(rows)
    write("IPO_FUNNEL.csv", audit_rows)
    write("IPO_SELECTIONS.csv", signals)
    write("IPO_EFFECTS.csv", effects)
    write("IPO_CONTRAST.csv", pairwise(effects, [("STOCK_63_WITH_IPO", "STOCK_63_FIXED")]))
    scope = {"identity_examples": len(cases), "raw_listing_date_matched": sum(r["first_trade"] in prices[r["ticker"]] for r in cases),
             "admitted_historical_case_quarters": sum(r["eligible_increment"] for r in audit_rows),
             "admitted_main_case_quarters": sum(map(len, marks.values())),
             "selected_main_ipo_rows": sum(r["ipo_increment"] for r in signals),
             "status_counts": dict(Counter(r["reason"] for r in audit_rows)),
             "scope": "Disclosed historical convenience sample verified by issuer, exchange, and archive; not an exhaustive historical IPO universe."}
    save("IPO_SUMMARY.json", scope)
    return scope
