"""Quarterly filing and portfolio materiality audit for the frozen 2020 cohort."""
import argparse
from bisect import bisect_left, bisect_right
import hashlib
from collections import defaultdict
from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path

from CODE.gim_satellite_inputs import CAPEX, _value, financial_records, same_period, top_quality
from tools.replay_second_pit import (
    ASOF, CAPITAL, END, HISTORICAL_END, LOCAL, MIGRATION, PRIOR, ROOT, SECTORS, SLEEVE, START,
    digest, make_weights, prepare, summarize,
)
from tools.replay_fubon_buying_power import BrokerExecution
from tools.replay_gim_satellite import metrics, replay
from tools.replay_gim_timing import restore
from tools.replay_v3_batch import encode

OLD = "us-c1-second-pit-satellite-pool-m-crosscohort-20261109"
ADDITIONAL_REVENUE = "RevenueFromContractWithCustomerIncludingAssessedTax"
CFO = "NetCashProvidedByUsedInOperatingActivities"
CONTINUING = CFO + "ContinuingOperations"
ZERO = D(0)
ONE = D(1)


def stock_fraction(observed, total):
    if not 0 <= observed <= total:
        raise ValueError("Observed count outside active universe")
    return D(observed) / total if total else ZERO


def terminal_stress(nav, events, cap, severity):
    if events < 0 or not ZERO <= cap <= ONE or not ZERO <= severity <= ONE:
        raise ValueError("Invalid stress")
    return nav * (ONE - cap * severity) ** events


def candidate(gap, record, day):
    if not gap or gap["status"] != "MISSING_COMPARABLE" or not record:
        return None
    filed, _, facts = record
    current = date.fromisoformat(str(gap["start"])), date.fromisoformat(str(gap["period"]))
    if not current[0] < current[1] < filed < day or str(filed) != str(gap["filed"]):
        return None
    comparable = {
        (start, end) for tag, start, end in facts if tag == CFO and start is not None
        and same_period(current[1], current[0], end, start)
    }
    if len(comparable) != 1:
        return None
    periods = (current, comparable.pop())
    def values(tag):
        return [_value(facts, (tag,), *period) for period in periods]
    rev, cfo = values(ADDITIONAL_REVENUE), values(CFO)
    if any(x is None for x in (*rev, *cfo)) or min(rev) <= ZERO:
        return None
    if any(facts.get((CONTINUING, *period)) not in (None, {value})
           for period, value in zip(periods, cfo, strict=True)):
        return None
    for tag in CAPEX:
        capex = values(tag)
        if all(x is not None and x >= ZERO for x in capex):
            break
    else:
        return None
    fcf = cfo[0] - capex[0]
    return {**gap, "status": "ELIGIBLE" if fcf > ZERO else "NONPOSITIVE_FCF",
            "growth": rev[0] / rev[1] - ONE, "margin": fcf / rev[0], "fcf_usd": fcf,
            "periods": periods, "capex_tag": tag, "form": record[1],
            "values": {"revenue": rev, "cfo": cfo, "capex": capex}}


def issuer_records(path):
    records = financial_records(path)
    facts = json.loads(path.read_bytes())
    tagged = facts["facts"]["us-gaap"].get(ADDITIONAL_REVENUE, {}).get("units", {}).get("USD", ())
    for row in tagged:
        filing = records.get(row["accn"])
        if filing and "start" in row and row["filed"] == str(filing[0]) and row["form"] == filing[1]:
            key = ADDITIONAL_REVENUE, date.fromisoformat(row["start"]), date.fromisoformat(row["end"])
            filing[2][key].add(D(str(row["val"])))
    return records


def find_candidates(data):
    _, _, _, pool, _, _, quarters, fingerprints, _ = data
    holdings = json.loads((LOCAL / MIGRATION / "migration.json").read_bytes())["dates"][str(ASOF)]
    candidates = defaultdict(list)
    for fund in SECTORS:
        rows = {r["identity"]["ticker"]: r["identity"] for r in holdings[fund]["dynamic"]["rows"]}
        for ticker in pool[fund]:
            gaps = [(day, panel[ticker]) for day, panel in quarters.items()
                    if panel.get(ticker) and panel[ticker]["status"] == "MISSING_COMPARABLE"]
            if not gaps or ticker not in fingerprints:
                continue
            cik = rows[ticker]["cik"]
            file = LOCAL / MIGRATION / f"CIK{cik}.json"
            if not file.is_file():
                file = PRIOR / file.name
            if digest(file) != fingerprints[ticker]:
                raise ValueError(f"Frozen SEC facts changed for {ticker}")
            records = issuer_records(file)
            for day, gap in gaps:
                result = candidate(gap, records.get(gap["accession"]), ASOF if day == START else day)
                if result:
                    key = result["accession"]
                    candidates[key].append({**result, "ticker": ticker, "cik": cik,
                                            "decision_day": day, "fund": fund})
    return dict(candidates)


RESULT = ROOT / "RESULTS/us-c1-m-materiality-resolve-matched-batch-20261109"
WORK = LOCAL / RESULT.name


def verified_bytes(path, sha):
    if digest(path) != sha:
        raise ValueError(f"Frozen input changed: {path.name}")
    return json.loads(path.read_bytes())


def apply_verified(quotes, candidates, evidence):
    result = {day: rows.copy() for day, rows in quotes.items()}
    admitted = []
    for accession, filing in evidence["filings"].items():
        available = candidates[accession]
        if len(available) != 1:
            raise ValueError(f"Ambiguous approved accession: {accession}")
        row = available[0]
        day = row["decision_day"]
        name = f"CIK{row['cik']}.submissions.json"
        doc = verified_bytes(WORK / name, evidence["submissions_snapshots"][name]["sha256"])
        sub = doc["filings"]["recent"]
        i = sub["accessionNumber"].index(accession)
        accepted = sub["acceptanceDateTime"][i]
        if (doc["cik"] != row["cik"] or filing["cik"] != row["cik"]
                or filing["ticker"] != row["ticker"] or filing["decision_day"] != str(day)
                or filing["periods"] != [[str(x) for x in period] for period in row["periods"]]
                or filing["values_usd"] != {k: [str(x) for x in v] for k, v in row["values"].items()}
                or filing["accepted_utc"] != accepted or accepted[:10] >= str(day)
                or filing["scope"] != "CONSOLIDATED_STATEMENT_VALUES_CONFIRMED"
                or sub["filingDate"][i] != str(row["filed"]) or filing["filing_date"] != str(row["filed"])
                or sub["reportDate"][i] != str(row["period"]) or sub["form"][i] != row["form"]
                or sub["primaryDocument"][i] != filing["primary"]):
            raise ValueError(f"Approved filing failed source checks: {accession}")
        result[day][row["ticker"]] = row
        admitted.append(row)
    return result, admitted


def known(row):
    return bool(row and row["status"] in {"ELIGIBLE", "NONPOSITIVE_FCF"})


def live_missing(names, day):
    return [name for name in names if day < HISTORICAL_END[name]]


def known_rank_margin(names, facts):
    scores = {}
    active = [name for name in names if (facts.get(name) or {}).get("status") == "ELIGIBLE"]
    for name in active:
        scores[name] = sum(1 + sum(facts[other][key] < facts[name][key] for other in active)
                           for key in ("growth", "margin"))
    ordered = sorted(scores.values(), reverse=True)
    return ordered[0] - ordered[1] if len(ordered) >= 2 else None


def matrix(quarters, repaired, pool, unavailable, archived_days, index):
    rows = []
    for day, prior in quarters.items():
        resolved = repaired[day]
        i = index[day]
        nav = archived_days[i-1]["nav"] if i else CAPITAL
        for fund, names in pool.items():
            missing = live_missing(unavailable[fund], day)
            old = sum(known(prior.get(t)) for t in names)
            new = sum(known(resolved.get(t)) for t in names)
            winner_before = top_quality({s: prior.get(s) for s in names}, False)
            winner_after = top_quality({s: resolved.get(s) for s in names}, False)
            shadow = top_quality({s: resolved.get(s) for s in (*names, *missing)}, False)
            unpriced_unknown = sum(not known(resolved.get(s)) for s in missing)
            remaining_unknown = len(names) - new + unpriced_unknown
            margin = known_rank_margin(names, resolved)
            fraction = stock_fraction(new, len(names) + len(missing)) if winner_after else ZERO
            rows.append({
                "day": day, "fund": fund, "observed_price_count": len(names),
                "active_unpriced_count": len(missing), "unknown_financial_before": len(names)-old,
                "unknown_financial_after": len(names)-new, "unknown_financial_among_unpriced": unpriced_unknown,
                "winner_before": winner_before, "winner_after": winner_after, "shadow_winner": shadow,
                "known_rank_margin": margin,
                "known_order_robust_to_inserting_unknowns": margin > 2 * remaining_unknown if margin is not None else None,
                "target_sleeve_usd": nav * SLEEVE,
                "reserved_for_etf_usd": nav * SLEEVE * (ONE-fraction),
                "portfolio_target_stock_weight": SLEEVE * fraction,
                "classification": "MATERIAL_DECISION_FLIP" if winner_before != winner_after else (
                    "UNKNOWN_MATERIAL" if remaining_unknown or missing else "NON_MATERIAL"),
            })
    return rows


def capped_weights(style, pool, missing, day, facts, repaired):
    full, _ = make_weights(style, pool, {f: [] for f in SECTORS}, facts)
    for fund, names in pool.items():
        count = sum(known(repaired.get(t)) for t in names)
        eligible = any((repaired.get(t) or {}).get("status") == "ELIGIBLE" for t in names)
        fraction = stock_fraction(count, len(names) + len(live_missing(missing[fund], day))) if eligible else ZERO
        for name in names:
            if name in full:
                full[name] *= fraction
        full[fund] = SLEEVE - sum(full.get(name, ZERO) for name in names)
    return full


def phase_returns(daily, reference):
    result = {}
    for first, last in ((2020, 2022), (2023, 2025)):
        stats = metrics(daily, reference, first, last)
        begin = next(i for i, r in enumerate(daily) if r["day"].year == first)
        end = max(i for i, r in enumerate(daily) if r["day"].year == last)
        before = daily[begin-1] if begin else {"day": START, "nav": CAPITAL}
        span = D((daily[end]["day"] - before["day"]).days) / D("365.2425")
        stats["cagr"] = (daily[end]["nav"] / before["nav"]) ** (ONE/span) - ONE
        result[f"{first}-{last}"] = stats
    return result


def exit_audit(evidence, quarter_matrix, archived_days, old_fixed, panel, sessions, endings):
    by_day = {(row["day"], row["fund"]): row for row in quarter_matrix}
    quarter_days = sorted({row["day"] for row in quarter_matrix})
    rows, impacted = [], set()
    for ticker, event in evidence["actions"].items():
        day = date.fromisoformat(event["date"])
        if day != HISTORICAL_END[ticker]:
            raise ValueError(f"Historical cutoff changed for {ticker}")
        quarter = quarter_days[bisect_right(quarter_days, day)-1]
        sleeve = by_day[quarter, event["fund"]]
        before = bisect_left(sessions, day)-1
        position = archived_days[before]["positions"].get(ticker, 0)
        if position:
            raise ValueError("Excluded ticker found in prior portfolio")
        is_shadow_winner = sleeve["shadow_winner"] == ticker
        if is_shadow_winner:
            impacted.add((day, event["fund"]))
        rows.append({**event, "ticker": ticker, "last_observed_quarter": quarter,
                     "prior_actual_proxy_shares": position,
                     "same_quarter_shadow_winner": is_shadow_winner,
                     "max_10pct_target_usd_at_event": archived_days[before]["nav"] * SLEEVE,
                     "broker_credit_usd": None, "full_cohort_classification": "UNKNOWN_MATERIAL"})
    spins = []
    for event in evidence["spin_offs"]:
        day = date.fromisoformat(event["effective_session"])
        i = bisect_left(sessions, day)-1
        ticker = event["ticker"]
        books = {}
        for key, book in (("original_nine", old_fixed), ("conditional_2020", archived_days)):
            shares = book[i]["positions"].get(ticker, 0)
            marked = shares * panel[ticker][i].close
            books[key] = {"proxy_units": shares, "marked_nav_share": marked / book[i]["nav"]}
        spins.append({**event, "prior_session": sessions[i], "proxy_books": books, "broker_credit_usd": None})
    groups = len({(row["date"], row["fund"]) for row in rows})
    baseline, repaired, liquidity = endings
    shocks = []
    for cap in map(D, (".025", ".05", ".10")):
        for severity in map(D, (".25", ".50", "1")):
            stressed = terminal_stress(repaired, groups, cap, severity)
            shocked_targeted = terminal_stress(repaired, len(impacted), cap, severity)
            shocks.append({"portfolio_cap": cap, "severity": severity, "stressed_terminal_usd": stressed,
                           "delta_to_liquidity_usd": stressed-liquidity, "shadow_trigger_only_usd": shocked_targeted})
    def breakpoint(nav):
        return ONE - (liquidity/nav) ** (ONE / groups)
    return {"events": rows, "spins": spins, "event_groups": groups, "known_shadow_event_groups": len(impacted),
            "stresses": shocks, "required_equal_loss_per_event_original": breakpoint(baseline),
            "required_equal_loss_per_event_repaired": breakpoint(repaired)}


def batch():
    evidence = json.loads((RESULT / "SOURCES.json").read_bytes())
    prior = verified_bytes(ROOT / "RESULTS" / OLD / "METRICS.json", evidence["prior_metrics_sha256"])
    old_ledgers = verified_bytes(LOCAL / OLD / "final17/LEDGERS.json", evidence["prior_local_ledgers_sha256"])
    data = prepare()
    sessions, panel, old_pool, pool, _, unavailable, quarters, _, bank = data
    if len(sessions) != 1488 or prior["proxy_cohorts"]["conditional_2020"] != pool:
        raise ValueError("Matched 2020 sample changed")
    index = {day: i for i, day in enumerate(sessions)}
    existing = prior["accounts"]
    raw_base = old_ledgers["conditional_2020/10/quality"]["daily"]
    base = restore(raw_base)
    reference = restore(old_ledgers["benchmark/10/SPY"]["daily"])
    if [row["day"] for row in base] != list(sessions) or base[-1]["nav"] != D(existing["conditional_2020/10/quality"]["final_nav"]):
        raise ValueError("Archived 2020 baseline does not reconcile")
    candidates = find_candidates(data)
    repaired, admitted = apply_verified(quarters, candidates, evidence)
    mat = matrix(quarters, repaired, pool, unavailable, base, index)
    path = dict.fromkeys(sessions, (ONE, False))
    observations = {id(rows): day for day, rows in repaired.items()}
    cases, ledgers = {}, {}

    def new_case(label, names, bps, style, mode):
        def weights(_, pool_names, patched):
            day = observations[id(patched)]
            if mode == "full":
                return make_weights(style, pool_names, unavailable, patched)[0]
            chosen = quarters[day] if mode == "unrepaired" else patched
            return capped_weights(style, pool_names, unavailable, day, chosen, patched)
        case = replay(sessions, panel, repaired, names, path, "quality", bps, False,
                      execution=BrokerExecution(sessions, bank, "B_PHASE"), weight_builder=weights)
        result = summarize(case, reference, panel, index)
        result["segments"] = phase_returns(case["daily"], reference)
        cases[label] = result
        ledgers[label] = case

    modes = (("repaired_full", "quality", "full"), ("matched_M", "quality", "capped"),
             ("matched_equal", "equal", "capped"), ("matched_liquidity", "liquidity", "capped"),
             ("matched_M_unrepaired", "quality", "unrepaired"))
    for bps in (0, 10, 25):
        for label, style, mode in modes:
            new_case(f"{bps}/{label}", pool, bps, style, mode)
    trimmed = {f: [s for s in pool[f] if s not in {"GE", "EXC"}] for f in SECTORS}
    for label, style, mode in modes[:4]:
        new_case(f"10/{label}_without_ge_exc", trimmed, 10, style, mode)
    prior_keys = ("conditional_2020/10/quality", "conditional_2020/10/equal", "conditional_2020/10/liquidity",
                  "fixed_2016/10/quality", "benchmark/10/sector", "benchmark/10/SPY", "benchmark/10/QQQ")
    benchmarks = {k: {**existing[k], "segments": phase_returns(restore(old_ledgers[k]["daily"]), reference)}
                  for k in prior_keys}
    repaired_nav = cases["10/repaired_full"]["final_nav"]
    old_liquidity = D(benchmarks["conditional_2020/10/liquidity"]["final_nav"])
    old_fixed = restore(old_ledgers["fixed_2016/10/quality"]["daily"])
    events = exit_audit(evidence, mat, base, old_fixed, panel, sessions, (base[-1]["nav"], repaired_nav, old_liquidity))
    result = {"classification": "RETROSPECTIVE_CONDITIONAL", "full_cohort_identification": "UNIDENTIFIABLE",
              "sessions": len(sessions), "start": START, "end": END, "cohort_sizes": [101, 111],
              "matrix": mat, "filing_candidates": sum(len(v) for v in candidates.values()),
              "admitted": admitted, "new_accounts": cases, "archived_benchmarks": benchmarks,
              "exit_audit": events}
    return result, ledgers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--candidates", action="store_true")
    mode.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.candidates:
        print(encode(find_candidates(prepare())).decode(), end="")
        return
    output = args.output.resolve()
    if output == WORK.resolve() or not output.is_relative_to(WORK.resolve()):
        parser.error("output must be a subdirectory of this task's ignored DATA/local directory")
    result, ledgers = batch()
    raw = encode(ledgers)
    result["local_ledger_sha256"] = hashlib.sha256(raw).hexdigest()
    output.mkdir(parents=True, exist_ok=True)
    (output / "LEDGERS.json").write_bytes(raw)
    (output / "METRICS.json").write_bytes(encode(result))
    print(f"{len(result['new_accounts'])} new accounts, {result['sessions']} sessions, {len(result['admitted'])} admitted filings")


if __name__ == "__main__":
    main()
