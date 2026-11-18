"""Compare quarterly ETF and stock selection after the verified original Desktop dispatch."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
import json
from pathlib import Path
from statistics import median

from tools.database_audit import independent_return, window
from tools.database_selection import bars, load_csv, universe
from tools.fundamental_leadership import returns
from tools.fundamental_metrics import available
from tools.historical_research_db import LOCAL, ROOT, connect, digest
from tools.native_research_routing import verify_dispatch
from tools.quality_first import evaluate

TASK = "us-native-routing62-quarterly-mixed-selection-20261119"
OUT = ROOT / "RESULTS" / TASK
WORK = LOCAL / TASK
PREVIOUS_TASK = "us-routing-fundamental-leadership-screen-20261118"
PREVIOUS = ROOT / "RESULTS" / PREVIOUS_TASK
HISTORY = ROOT / "RESULTS/us-historical-database-leadership-selection-longrun-20261117"
LIMIT = 231
BENCHMARKS = ("SPY", "QQQ", "SMH")
PRIMARY = "MIXED_EVIDENCE"
METHODS = ("STOCK_ORIGINAL", "MIXED_ORIGINAL", "STOCK_EVIDENCE", PRIMARY,
           "MIXED_COMPANY_ONLY", "MIXED_CAP3", "MIXED_CLASS_NORMALIZED", "MIXED_COST_REPAIR")
PERIODS = [f"{year}Q{quarter}" for year in (2024, 2025) for quarter in (1, 2, 3, 4)]


def write(name, rows, directory=OUT):
    import csv
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with (directory / name).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        writer.writerows(rows)


def save(name, value, directory=OUT):
    (directory / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def percent(value, sample):
    if len(sample) < 2:
        return 0.5
    low, high = bisect_left(sample, value), bisect_right(sample, value)
    mid = (low + high - 1) / 2
    return min(1.0, max(0.0, mid / (len(sample) - 1)))


def features_panel():
    path = LOCAL / PREVIOUS_TASK / "PANEL.csv"
    prior_manifest = json.loads((PREVIOUS / "HASHES.json").read_bytes())
    pinned = {}
    for name in ("TOP10.csv", "COVERAGE.csv", "SEGMENT_EVIDENCE.csv"):
        p = PREVIOUS / name
        actual = digest(p)
        assert actual == prior_manifest[p.relative_to(ROOT).as_posix()], name
        pinned[name] = actual
    original = defaultdict(list)
    for row in load_csv(PREVIOUS / "TOP10.csv"):
        original[row["period"]].append(row["ticker"])
    rows = defaultdict(list)
    for row in load_csv(path):
        assert row["period"] in PERIODS and row["cutoff"] <= "20251231"
        if row["observed"] == "True":
            assert available(row["filed"], row, row["cutoff"])[0]
            row["growth"] = float(row["revenue_yoy"])
            row["margin_delta"] = float(row["margin_change"])
        rows[row["period"]].append(row)
    for item in load_csv(PREVIOUS / "COVERAGE.csv"):
        period = item["period"]
        members = rows[period]
        assert len(members) == int(item["price_qualified_stock"])
        assert sum(r["observed"] == "True" for r in members) == int(item["comparable_operating"])
        assert sum(r["passed"] == "True" for r in members) == int(item["both_pass"])
    segments = defaultdict(list)
    all_segments = defaultdict(list)
    for evidence in load_csv(PREVIOUS / "SEGMENT_EVIDENCE.csv"):
        period = evidence["period_label"]
        assert period in PERIODS
        assert available(evidence["filed"], evidence, evidence["decision_cutoff"])[0]
        key = (period, evidence["cik"])
        all_segments[key].append(evidence)
        if evidence["margin_change"]:
            segments[key].append(evidence)
    return rows, original, segments, all_segments, {"local_panel_sha256": digest(path), **pinned}


def scored_stock(rows, segments, period):
    peers, compatible = defaultdict(list), defaultdict(list)
    for row in rows:
        if row["observed"] != "True":
            continue
        key = row["period_kind"], row["margin_tag"]
        peers[row["industry"], *key].append(row)
        compatible[key].append(row)
    stock = []
    for row in rows:
        if row["passed"] != "True":
            continue
        key = row["period_kind"], row["margin_tag"]
        ref = peers[row["industry"], *key]
        source = "HISTORICAL_INDUSTRY_SAME_PERIOD_AND_MARGIN"
        if len({r["issuer"] for r in ref}) < 5:
            ref = compatible[key]
            source = "ALL_STOCK_SAME_PERIOD_AND_MARGIN"
        unique_peers = {r["issuer"]: r for r in ref}
        company = sum(percent(row[field], sorted(r[field] for r in unique_peers.values()))
                      for field in ("growth", "margin_delta")) / 2
        evidence = segments.get((period, row["cik"]), [])
        segment = (sum(float(d["revenue_yoy"]) > 0 and float(d["margin_change"]) > 0 for d in evidence) / len(evidence)
                   if evidence else None)
        business = company if segment is None else 0.75 * company + 0.25 * segment
        stock.append({**row, "relative126": float(row["relative126"]), "evidence_score": business,
                      "company_score": company, "segment_improved_fraction": segment,
                      "segment_comparable_count": len(evidence), "peer_count": len(unique_peers),
                      "evidence_basis": source, "candidate_channel": "STOCK_OPERATING_GATE"})
    return stock


def etf_scores(rows):
    categories = defaultdict(list)
    for row in rows:
        categories[row["review_theme"]].append(row)
    for row in rows:
        ref = categories[row["review_theme"]]
        source = "HISTORICAL_EXPOSURE_PEERS"
        if len(ref) < 5 or row["review_theme"] in ("UNKNOWN", "OTHER_UNKNOWN"):
            ref = rows
            source = "BROAD_ELIGIBLE_EQUITY_FUND_PEERS"
        relative = percent(row["relative126"], sorted(r["relative126"] for r in ref))
        volatility = percent(-row["annual_vol126"], sorted(-r["annual_vol126"] for r in ref))
        row.update(evidence_score=(relative + volatility) / 2, peer_count=len(ref), evidence_basis=source)
    return rows


def rank_pool(rows, revised, segment=True, separate_classes=False):
    distributions = defaultdict(list)
    for row in rows:
        distributions[row["kind"] if separate_classes else "ALL"].append(row["relative126"])
    for group in distributions.values():
        group.sort()
    enriched = []
    for row in rows:
        evidence = row["company_score"] if row["kind"] == "STOCK" and not segment else row["evidence_score"]
        distribution = distributions[row["kind"] if separate_classes else "ALL"]
        score = 0.60 * percent(row["relative126"], distribution) + 0.40 * evidence if revised else row["relative126"]
        enriched.append({**row, "score": score})
    unique_issuers = {}
    for row in sorted(enriched, key=lambda r: (-r["score"], r["ticker"])):
        unique_issuers.setdefault(row["issuer"], row)
    return list(unique_issuers.values())


def top10(ranked, cap=None):
    counts = Counter()
    chosen = []
    for row in ranked[:20]:
        group = row["coarse_group"]
        if cap and counts[group] >= cap:
            continue
        counts[group] += 1
        chosen.append(row)
        if len(chosen) == 10:
            break
    return chosen


def record_returns(method, period, picks, quotes, entry, mark, end, days, previous):
    lookup = [quotes(r["ticker"]) for r in picks]
    inputs = [{"entry_open": b[entry][0] if entry in b else None,
               "mark_close": b[mark][3] if mark in b else None,
               "exit_open": b[end][0] if end in b else None} for b in lookup]
    effects = []
    for cost in (25, 50):
        for row in evaluate(method, period, inputs, {"entry": entry, "mark": mark, "exit": end}, cost):
            if row["net_proxy"] is not None:
                field, day = ("mark_close", mark) if row["label"] == "MARK_CLOSE" else ("exit_open", end)
                independent = sum(independent_return(r["entry_open"], r[field], day, cost) for r in inputs) / len(inputs)
                assert abs(independent - row["net_proxy"]) < Decimal("1e-24")
            effects.append(row)
    drawdown = None
    if lookup and all(all(d in bars_ for d in days) for bars_ in lookup):
        peak, drawdown = Decimal(1), Decimal(0)
        for day in days:
            nav = sum((b[day][3] / b[entry][0] for b in lookup)) / len(lookup)
            peak = max(peak, nav)
            drawdown = min(drawdown, nav / peak - 1)
    current = {r["ticker"] for r in picks}
    turnover = (sum(abs((1/len(previous) if t in previous else 0) - (1/len(current) if t in current else 0))
                    for t in previous | current) / 2) if previous and current else None
    exposure = Counter(r["coarse_group"] for r in picks)
    etfs = [r for r in picks if r["kind"] == "ETF"]
    stocks = [r for r in picks if r["kind"] == "STOCK"]
    overlaps = sum(a["coarse_group"] == b["coarse_group"] and a["coarse_group"] not in ("UNKNOWN", "OTHER_UNKNOWN")
                   for a in etfs for b in stocks)
    risk = {"period": period, "method": method, "positions": len(picks), "etfs": len(etfs),
            "max_named_exposure_count": max(exposure.values(), default=0),
            "quarter_close_proxy_mdd": drawdown, "target_equal_weight_turnover": turnover,
            "etf_stock_same_group_pairs": overlaps, "exact_etf_holdings_overlap": "UNKNOWN"}
    return effects, risk, current


def pairwise(effects, pairs, periods=PERIODS):
    lookup = {(r["method"], r["period"], r["label"], r["commission_bps"]): r["net_proxy"] for r in effects}
    results = []
    for left, right in pairs:
        for label in ("MARK_CLOSE", "NEXT_OPEN_EXIT"):
            for cost in (25, 50):
                diff = []
                for period in periods:
                    a, b = [lookup.get((m, period, label, cost)) for m in (left, right)]
                    if a is not None and b is not None:
                        diff.append(a-b)
                results.append({"left": left, "right": right, "label": label, "commission_bps": cost,
                                "paired_quarters": len(diff), "wins": sum(d > 0 for d in diff),
                                "ties": sum(d == 0 for d in diff), "median_difference": median(diff) if diff else None,
                                "mean_difference": sum(diff) / len(diff) if diff else None})
    return results


def main(gate):
    initial = json.loads((OUT / "ROUTING_RECEIPT.json").read_bytes())
    assert initial["input_blob"] == gate["input_blob"] and initial["observed"]["turn_id"] == gate["observed"]["turn_id"]
    assert initial["observed"]["effort"] == gate["observed"]["effort"] == "high"
    WORK.mkdir(exist_ok=True)
    stock_panel, original, segments, all_segments, source_info = features_panel()
    from tools.quarterly_cost_repair import repair
    cost_panel, cost_rows, repair_summary = repair(stock_panel)
    member = defaultdict(list)
    for row in load_csv(HISTORY / "SELECTION_FUNNEL.csv"):
        if row["period"] in PERIODS and row["kind"] == "ETF":
            member[row["period"]].append(row["ticker"])
    catalog = {r["ticker"] for r in load_csv(ROOT / "RESULTS/us-four-halfyear-ranking-extract-20261113/RANKINGS.csv") if r["type"] == "ETF"}
    effects, risk, selections, top20, recommended, class20, coverage, funnel, repair20 = [], [], [], [], [], [], [], [], []
    previous = {}
    stock_base = {}
    with connect() as db:
        max_day = db.execute("SELECT max(observed_day) FROM observations WHERE kind='price' AND source_id<=?", (LIMIT,)).fetchone()[0]
        assert max_day == "20251231"
        @lru_cache(maxsize=2740)
        def quote(ticker):
            return bars(db, ticker, LIMIT)
        cal = sorted(quote("SPY"))
        masters = {d: universe(db, d, catalog, LIMIT)[0] for d in ("20220927", "20240328", "20241203")}
        for period in PERIODS:
            start, mark, end, days = window(period, cal)
            i = cal.index(start)
            trail = cal[i-127:i]
            cut = trail[-1]
            spy, _ = returns(quote("SPY"), trail)
            dt = max(d for d in masters if d <= cut)
            stock = scored_stock(stock_panel[period], segments, period)
            etfs = []
            for ticker in sorted(member[period]):
                etf = masters[dt][ticker]
                b = quote(ticker)
                momentum, volatility = returns(b, trail)
                adv = sum(b[d][3] * b[d][4] for d in trail[-20:]) / 20
                assert etf["kind"] == "ETF" and b[cut][3] >= 5 and adv >= 10000000
                etfs.append({**etf, "issuer": "ETF:" + etf["source_security_id"], "period": period,
                             "cutoff": cut, "return126": momentum, "relative126": momentum-spy, "annual_vol126": volatility,
                             "adv20_adjusted_proxy": adv, "candidate_channel": "HISTORICAL_STOCK_ETF",
                             "evidence": "DATED_MASTER_EXPOSURE_PRICE_PROXY"})
            etf_scores(etfs)
            mix = stock + etfs
            stock_base[period] = stock
            arms = [rank_pool(stock, False), rank_pool(mix, False), rank_pool(stock, True), rank_pool(mix, True),
                    rank_pool(mix, True, segment=False), rank_pool(mix, True), rank_pool(mix, True, separate_classes=True),
                    rank_pool(scored_stock(cost_panel[period], segments, period) + etfs, True)]
            selected = {method: top10(ranked, 3 if method == "MIXED_CAP3" else None) for method, ranked in zip(METHODS, arms)}
            assert [r["ticker"] for r in selected["STOCK_ORIGINAL"]] == original[period], period
            ranked = arms[3]
            ranks = {r["ticker"]: i for i, r in enumerate(ranked, 1)}
            chosen = {r["ticker"] for r in selected[PRIMARY]}
            # Rank output includes every selected security's contemporaneous evidence and the reason.
            for r in ranked[:20]:
                row = {**r, "rank": ranks[r["ticker"]], "selection_status": "RESEARCH_TOP10" if r["ticker"] in chosen else "TOP20_ONLY"}
                top20.append(row)
                if r["ticker"] in chosen:
                    recommended.append(row)
            class_ranks = {r["ticker"]: i for i, r in enumerate(arms[-2], 1)}
            for r in arms[-2][:20]:
                rank = class_ranks[r["ticker"]]
                class20.append({**r, "rank": rank, "selection_status": "SENSITIVITY_TOP10" if rank <= 10 else "TOP20_ONLY"})
            cost_ranks = {r["ticker"]: i for i, r in enumerate(arms[-1], 1)}
            for r in arms[-1][:20]:
                rank = cost_ranks[r["ticker"]]
                repair20.append({**r, "rank": rank, "selection_status": "SENSITIVITY_TOP10" if rank <= 10 else "TOP20_ONLY"})
            coverage.append({"period": period, "cutoff": cut, "price_qualified_stocks": len(stock_panel[period]),
                             "stock_candidates": len(stock), "etf_candidates": len(etfs),
                             "stock_candidates_with_segment_revenue_and_margin": sum(bool(r["segment_comparable_count"]) for r in stock),
                             "top10_stocks": sum(r["kind"] == "STOCK" for r in selected[PRIMARY]),
                             "top10_etfs": sum(r["kind"] == "ETF" for r in selected[PRIMARY])})
            for row in [*stock_panel[period], *etfs]:
                rank = ranks.get(row["ticker"])
                r = ranked[rank-1] if rank else row
                funnel.append({"period": period, "ticker": row["ticker"], "kind": row["kind"], "cik": row.get("cik"),
                               "issuer_name": row["name"], "industry": row["industry"], "theme": row["review_theme"],
                               "tags": row["tags"], "filed": row.get("filed"), "status": row.get("status"),
                               "segment_revenue_observations": len(all_segments.get((period, row.get("cik")), [])),
                               "segment_revenue_margin_matches": len(segments.get((period, row.get("cik")), [])),
                               "score": r.get("score"), "rank": rank, "class_normalized_rank": class_ranks.get(row["ticker"]),
                               "cost_repair_rank": cost_ranks.get(row["ticker"]),
                               "stage": "TOP10" if rank and rank <= 10 else "TOP20" if rank and rank <= 20
                               else "RANKED_BELOW_TOP20" if rank else row.get("reason", "DUPLICATE_ISSUER")})
            for benchmark in BENCHMARKS:
                selected[benchmark] = [{"ticker": benchmark, "kind": "ETF", "coarse_group": "BENCHMARK"}]
            for method, picks in selected.items():
                selections.extend({"period": period, "method": method, "rank": n, "ticker": row["ticker"], "kind": row["kind"]}
                                  for n, row in enumerate(picks, 1))
                out, diagnostics, previous[method] = record_returns(method, period, picks, quote, start, mark, end, days, previous.get(method))
                effects.extend(out)
                risk.append(diagnostics)
            print(period, "stock candidates", len(stock), "ETF candidates", len(etfs), "ETF in Top10", coverage[-1]["top10_etfs"], flush=True)
        from tools.quarterly_ipo import input_check
        ipo_out = input_check(cal, quote, stock_base, source_info)
    assert all(r["net_proxy"] is None for r in effects if r["period"] == "2025Q4" and r["label"] == "NEXT_OPEN_EXIT")
    prior = {(r["method"], r["period"], r["label"], r["commission_bps"]): r["net_proxy"] for r in load_csv(PREVIOUS / "EFFECTS.csv")}
    parity = 0
    for row in effects:
        if row["method"] in ("STOCK_ORIGINAL", *BENCHMARKS):
            m = "OPERATING_AND_MARKET" if row["method"] == "STOCK_ORIGINAL" else row["method"]
            value = row["net_proxy"]
            key = (m, row["period"], row["label"], str(row["commission_bps"]))
            assert (str(value) if value is not None else "") == prior[key], key
            parity += 1
    pairs = [(PRIMARY, right) for right in (*METHODS, *BENCHMARKS) if right != PRIMARY]
    pairs += [("MIXED_ORIGINAL", "STOCK_ORIGINAL"), ("STOCK_EVIDENCE", "STOCK_ORIGINAL")]
    pairs += [("MIXED_CLASS_NORMALIZED", right) for right in (*BENCHMARKS, "STOCK_ORIGINAL", PRIMARY)]
    pairs += [("MIXED_COST_REPAIR", right) for right in (*BENCHMARKS, PRIMARY)]
    for name, rows in (("COVERAGE.csv", coverage), ("TOP20.csv", top20), ("TOP10.csv", recommended),
                       ("CLASS_NORMALIZED_TOP20.csv", class20), ("COST_REPAIR_TOP20.csv", repair20), ("MARGIN_REPAIR.csv", cost_rows),
                       ("SELECTIONS.csv", selections), ("EFFECTS.csv", effects), ("RISK.csv", risk),
                       ("CONTRASTS.csv", pairwise(effects, pairs)), ("USER_CHOICES.csv", [{"period": p, "final_choices": ""} for p in PERIODS])):
        write(name, rows)
    write("FULL_FUNNEL.csv", funnel, WORK)
    save("SOURCES.json", {**source_info, "latest_observed_price_day": max_day, "database_version": LIMIT,
                          "historical_etf_funnel_sha256": digest(HISTORY / "SELECTION_FUNNEL.csv"),
                          "protocol_sha256": digest(OUT / "PROTOCOL.md"), "full_funnel_sha256": digest(WORK / "FULL_FUNNEL.csv")})
    summary = {"periods": len(PERIODS), "top20": len(top20), "research_top10": len(recommended),
               "stock_original_and_benchmark_parity": parity, "independently_reconciled_effects": sum(r["net_proxy"] is not None for r in effects),
               "unknown_effects": sum(r["net_proxy"] is None for r in effects), "max_price_day": max_day,
               "native_research_before": gate, "native_research_after": verify_dispatch(OUT / "STATE.md", gate["observed"]["turn_id"]),
               "research_agents": [], "research_writer": "C_AIStock_11", "ipo_check": ipo_out,
               "cost_repair": repair_summary}
    save("AUDIT.json", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-id", required=True)
    args = parser.parse_args()
    native = verify_dispatch(OUT / "STATE.md", args.turn_id)
    print(json.dumps(main(native), indent=2))
