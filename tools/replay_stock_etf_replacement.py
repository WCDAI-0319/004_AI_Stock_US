"""Replay one-stock substitutions using ETF weights fixed before each open."""
import argparse
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from decimal import Decimal as D
from gzip import GzipFile, open as gzip_open
from io import TextIOWrapper
from math import hypot, log, sqrt
from statistics import covariance, mean
import json

from tools.governance import fields
from tools.native_research_routing import verify_dispatch
from tools.replay_approved_long_history import early_curve, estimated_risk, prepare_market, year_span
from tools.replay_approved_reduce_reentry import audit_daily
from tools.replay_core_etf_risk_parity import market_covariance, scaled_policy, summarize
from tools.replay_etf_core_stock_sleeve import STOCKS, CORE, LOCAL as PRIOR_LOCAL, OUT as PRIOR_OUT
from tools.replay_fixed_approved import (
    ARCHIVE, ARCHIVE_SHA256, BENCHMARKS, BROKER, COSTS, HISTORICAL, ROOT,
    bank_calendar, digest, fixed_calendar, last_execution_day,
)
from tools.replay_idle_cash_carry import expected_cash_rows, overlay
from tools.replay_portfolio_prototype import SCENARIOS, replay, serialize, stats
from tools.replay_portfolio_risk_cycle import checked_json

TASK = "us-approved-stock-etf-replacement-20261120"
OUT = ROOT / "RESULTS" / TASK
LOCAL = ROOT / "DATA" / "local" / TASK
SCOPES = ("unscaled", "matched")
WINDOWS = ("long", "all_seven", "restart")
PERIODS = ("2017-2021", "2022-2023", "2024-2025")
CONTROLS = ("FIXED", "ETF_HALF", *BENCHMARKS)
REPLACEMENTS = {f"{stock}_{kind}": (stock, kind) for stock in STOCKS for kind in ("EQ", "FIT")}
ZERO, ONE, HALF = D(0), D(1), D(".5")
TOLERANCE, MIN_MATCH = 0.20, 0.80


def factor_loadings(names, matrix):
    spy = names.index("SPY")
    smh = names.index("SMH")
    var = matrix[spy][spy]
    if var <= 0:
        raise ValueError("SPY factor variance must be positive")
    beta = matrix[spy][smh] / var
    residual = matrix[smh][smh] - beta * matrix[spy][smh]
    if residual <= 0:
        raise ValueError("SMH residual factor variance must be positive")
    scale = sqrt(var * residual)
    return {name: (row[spy] / var, (row[smh] - beta * row[spy]) / scale)
            for name, row in zip(names, matrix)}


def fit_mix(qqq, smh, stock):
    change = tuple(b - a for a, b in zip(qqq, smh))
    length2 = sum(x*x for x in change)
    projected = sum((s - a)*d for s, a, d in zip(stock, qqq, change)) / length2 if length2 else 0.5
    weight = min(1.0, max(0.0, projected))
    gaps = tuple(a + weight*d - s for a, d, s in zip(qqq, change, stock))
    equal = tuple((a+b)/2-s for a,b,s in zip(qqq, smh, stock))
    return {"smh_weight": weight, "unbounded_smh_weight": projected,
            "boundary": weight in (0.0, 1.0), "market_gap": gaps[0], "semi_gap": gaps[1],
            "distance": hypot(*gaps), "equal_distance": hypot(*equal)}


def replace_slot(original, stock, smh_weight):
    if not ZERO <= smh_weight <= ONE:
        raise ValueError("replacement weight must be long-only")
    work = original.copy()
    slot = work.pop(stock, ZERO)
    work["SMH"] += slot * smh_weight
    work["QQQ"] += slot * (ONE - smh_weight)
    return work


def make_plan(source, calendar, estimates):
    details = {}
    plans = {scope: {} for scope in SCOPES}
    for day in calendar:
        key = day.isoformat()
        row = source["monthly_signals"][key]
        risk = source["monthly_risk"][key]
        est = estimates[day]
        if not risk["asof"] == row["asof"] == est["asof"].isoformat() < key:
            raise ValueError("replacement must use the same preceding completed close")
        base = {s: D(w) for s, w in row["desired_weights"]["FIXED"].items()}
        beta = factor_loadings(est["symbols"], est["cov"])
        fits = {s: fit_mix(beta["QQQ"], beta["SMH"], beta[s]) for s in STOCKS if s in base}
        raw, scaled, targets = {}, {}, {}
        for name, (stock, kind) in REPLACEMENTS.items():
            mix = D(str(fits[stock]["smh_weight"])) if stock in fits and kind == "FIT" else HALF
            weights = replace_slot(base, stock, mix)
            if abs(sum(weights.values()) - ONE) > D("1e-24"):
                raise ValueError("replacement changed target gross exposure")
            sigma = estimated_risk(weights, est["cov"], est["symbols"]) * sqrt(252)
            budget = D(risk["risk_target"])
            scale = min(ONE, budget / D(str(sigma)))
            raw[name] = weights
            scaled[name] = {s: w * scale for s, w in weights.items()}
            targets[name] = {"stock_fraction": scale, "ann_vol_gap": float(scale)*sigma-float(budget)}
        for scope, weights in zip(SCOPES, (raw, scaled)):
            expected = {s: D(w) for s,w in
                        (row if scope == "unscaled" else risk)["desired_weights"]["FIXED_EX_LLY"].items()}
            actual = weights["LLY_EQ"]
            if expected.keys() != actual.keys() or any(abs(v-actual[s]) > D("1e-24") for s,v in expected.items()):
                raise ValueError("LLY equal-weight source account is not equivalent")
            plans[scope][day] = {"asof": est["asof"], "desired_weights": weights}
        details[key] = {"asof": row["asof"], "factor_loadings": beta, "stock_fits": fits,
                        "risk_targets": targets,
                        "weights": {scope: plans[scope][day]["desired_weights"] for scope in SCOPES}}
    return details, plans


def prior_accounts(source, context):
    meta = source["nav"]
    path = PRIOR_LOCAL / meta["file"]
    if digest(path) != meta["sha256"] or digest(PRIOR_LOCAL/source["new_ledger"]["file"]) != source["new_ledger"]["sha256"]:
        raise ValueError("predecessor NAV or ledger hash differs")
    aliases = {n:n for n in CONTROLS} | {"FIXED_EX_LLY":"LLY_EQ"}
    nav = defaultdict(lambda: {"zero": {}, "net": {}})
    with gzip_open(path, "rt", encoding="utf-8", newline="") as stream:
        for row in DictReader(stream):
            old = row["account"]
            if old not in aliases:
                continue
            day = date.fromisoformat(row["valuation_date_us"])
            group = nav[row["scope"], aliases[old]]
            for mode in ("zero", "net"):
                group[mode][day] = D(row[f"nav_{mode}_usd"])
    accounts = {}
    identities = {}
    for scope in SCOPES:
        for old, new in aliases.items():
            key = (scope, new)
            paths = nav[key]
            original = source["accounts"][scope][old]
            if any(tuple(values) != tuple(context) or list(values.values())[-1] !=
                   D(original["modes"][mode]["periods"]["full"]["end_nav"])
                   for mode, values in paths.items()):
                raise ValueError("predecessor account identity mismatch")
            accounts[key] = original
            identities[key] = {"source_account": old, "file": path.name, "sha256": meta["sha256"]}
    return dict(nav), accounts, identities


def realized_factors(nav, market, parts):
    previous = D(100000)
    book, spy, smh = [], [], []
    for day, value in nav.items():
        if parts is None or parts[0] <= day.year <= parts[-1]:
            book.append(log(float(value / previous)))
            spy.append(market[day][0])
            smh.append(market[day][1])
        previous = value
    series = (spy, smh, book)
    matrix = [[covariance(x, y) for y in series] for x in series]
    return factor_loadings(("SPY", "SMH", "ACCOUNT"), matrix)["ACCOUNT"]


def risk_and_pairs(accounts, nav, market):
    output = {}
    for (scope, name), summary in accounts.items():
        if name not in REPLACEMENTS and name != "FIXED":
            continue
        baseline = accounts[scope, "FIXED"]
        recent = summary["modes"]["net"]["periods"]
        paired = {}
        for label, candidate in recent.items():
            orig = baseline["modes"]["net"]["periods"][label]
            parts = None if label=="full" else tuple(map(int,label.split("-")))
            a = realized_factors(nav[scope, "FIXED"]["net"], market, parts)
            b = realized_factors(nav[scope, name]["net"], market, parts)
            comparisons = {}
            for ref in BENCHMARKS:
                control = accounts[scope, ref]["modes"]["net"]["periods"][label]
                comparisons[ref] = {"cagr_gap": D(candidate["cagr"])-D(control["cagr"]),
                                    "vol_gap": candidate["volatility"]-control["volatility"]}
            paired[label] = {
                "retention_cagr_gap": D(orig["cagr"])-D(candidate["cagr"]),
                "retention_mdd_gap": D(orig["mdd"])-D(candidate["mdd"]),
                "retention_end_nav_gap": D(orig["end_nav"])-D(candidate["end_nav"]),
                "retention_market_gap": a[0]-b[0], "retention_semi_gap": a[1]-b[1],
                "comparisons": comparisons,
            }
        full = paired["full"]["comparisons"]
        win = all(x["cagr_gap"] > 0 for x in full.values())
        p = recent["full"]
        output.setdefault(scope, {})[name] = {"periods": paired,
            "mean_total_exposure_gap": D(baseline["turnover_and_cash"]["avg_exposure"]) -
                                       D(summary["turnover_and_cash"]["avg_exposure"]),
            "absolute_pass": scope=="unscaled" and win and p["volatility"]<=0.25 and D(p["mdd"])>=D("-.30"),
            "risk_pass": scope=="matched" and win and all(abs(x["vol_gap"])<=0.01 for x in full.values())}
    return output


def play_window(cost, window, source, dates, panel, context, estimates, bank, curve):
    calendar = fixed_calendar(tuple(context), "month")
    details, plans = make_plan(source, calendar, estimates)
    nav, accounts, source_id = prior_accounts(source, context)
    audits = {scope: {} for scope in SCOPES}
    args = (dates, panel, bank, {}, {min(context):{}}, HISTORICAL, context, {}, last_execution_day(dates,bank))
    label = f"{window.upper()}_{cost}"
    ledger, nav_file = LOCAL/f"LEDGER_{label}.jsonl.gz", LOCAL/f"NAV_{label}.csv.gz"
    rows_count, fills_count = 0, 0
    with ledger.open("wb") as disk, GzipFile(filename="", mode="wb", fileobj=disk, mtime=0) as stream:
        for scope in SCOPES:
            for name, (stock, _) in REPLACEMENTS.items():
                if (scope, name) in accounts:
                    continue
                rows = replay("prototype", SCENARIOS[cost], *args,
                              policy=scaled_policy(name, plans[scope]), rebalance_calendar=calendar)
                allowed = tuple(s for s in HISTORICAL if s != stock)
                verified = audit_daily(rows, panel, context, allowed)
                fills = sum(f["shares"]!=0 for row in rows for f in row["executions"])
                stat = stats(rows, year_span(min(context), max(context).year))
                stat["filled_orders"] = fills
                loaded = [json.loads(serialize(row)) for row in rows]
                balances,cash = expected_cash_rows(loaded, stat, start=min(context), market_days=len(context), symbols=allowed)
                values,interest = overlay(balances, curve, lambda _:None)
                paths = {m: {r["day"]:r["nav"] for r in series} for m,series in values.items()}
                for row in rows:
                    day = row["day"]
                    if day in plans[scope]:
                        expected = plans[scope][day]
                        if row["asof"] != expected["asof"] or row["targets"] != expected["desired_weights"][name]:
                            raise ValueError("unexpected or forward-looking target")
                    stream.write(serialize({"scope":scope, "account":name, "nav_net":paths["net"][day], **row}))
                nav[scope,name] = paths
                account = summarize(paths, stat)
                for mode in account["modes"].values():
                    for roll in mode["rolling"].values():
                        del roll["returns"]
                accounts[scope,name] = account
                audits[scope][name] = {"position_reconciliation":verified, "cash_bridge":cash,
                                       "annual_net_interest":{y:x["net_interest"] for y,x in interest.items()}}
                rows_count += len(rows)
                fills_count += fills
    market = {day: tuple(log(float(panel[s][r["i"]].close / panel[s][r["i"]-1].close))
                         for s in ("SPY","SMH")) for day,r in context.items()}
    effects = risk_and_pairs(accounts, nav, market)
    with nav_file.open("wb") as disk, GzipFile(filename="",mode="wb",fileobj=disk,mtime=0) as packed, \
         TextIOWrapper(packed,encoding="utf-8",newline="") as stream:
        csv = writer(stream, lineterminator="\n")
        csv.writerow(("scope","account","valuation_date_us","nav_zero_usd","nav_net_usd"))
        for (scope, name), paths in nav.items():
            csv.writerows((scope,name,d,paths["zero"][d],paths["net"][d]) for d in context)
    profiles = {}
    for stock in STOCKS:
        fits = [item["stock_fits"][stock] for item in details.values() if stock in item["stock_fits"]]
        profiles[stock] = {"eligible_months":len(fits), "match_share":mean(x["distance"]<=TOLERANCE for x in fits),
            "at_boundary_share":mean(x["boundary"] for x in fits), "mean_fit_distance":mean(x["distance"] for x in fits),
            "mean_equal_distance":mean(x["equal_distance"] for x in fits)}
    print(cost,window,len(accounts),"accounts",rows_count,"ledger rows",flush=True)
    return {"first":min(context), "last":max(context), "days":len(context), "plans":details, "fits":profiles,
        "source_slot_pnl":{scope:source["reconciliations"][scope]["FIXED"]["pnl"]["total"] for scope in SCOPES},
        "accounts":{s:{n:v for (sc,n),v in accounts.items() if sc==s} for s in SCOPES},
        "reused":{s:{n:v for (sc,n),v in source_id.items() if sc==s} for s in SCOPES},
        "reconciliations":audits, "effects":effects,
        "nav":{"file":nav_file.name,"sha256":digest(nav_file),"rows":len(accounts)*len(context)},
        "ledger":{"file":ledger.name,"sha256":digest(ledger),"rows":rows_count,"fills":fills_count}}


def classifications(costs):
    result = {}
    for symbol in STOCKS:
        signs, fit_shares = [], []
        for windows in costs.values():
            for window, run in windows.items():
                fit_shares.append(run["fits"][symbol]["match_share"])
                labels = ("full", *PERIODS) if window=="long" else ("full",)
                for scope in SCOPES:
                    for kind in ("EQ", "FIT"):
                        rows = run["effects"][scope][f"{symbol}_{kind}"]["periods"]
                        signs.extend(rows[k]["retention_cagr_gap"] for k in labels)
        direction = "KEEP" if min(signs)>0 else "REPLACE" if max(signs)<0 else "MIXED"
        result[symbol] = {"direction":direction,"smallest_gap":min(signs),"largest_gap":max(signs),
                          "min_match_share":min(fit_shares),
                          "label":direction if min(fit_shares)>=MIN_MATCH and direction!="MIXED" else "INSUFFICIENT"}
    result["SPCX"] = {"label":"INSUFFICIENT","reason":"NO_ELIGIBLE_ISSUER_HISTORY"}
    return result


def run():
    prior, prior_sha = checked_json(PRIOR_OUT/"METRICS.json")
    if prior["holdout_2026_opened"] or digest(ARCHIVE)!=prior["price_archive_sha256"] or digest(ARCHIVE)!=ARCHIVE_SHA256:
        raise ValueError("prior price identity mismatch")
    curve,curve_sha = early_curve()
    bank_shas = {p:digest(BROKER/p) for p in prior["bank_calendar_sha256"]}
    if curve_sha!=prior["interest_sha256"] or bank_shas!=prior["bank_calendar_sha256"]:
        raise ValueError("prior rate or settlement identity mismatch")
    bank = bank_calendar(BROKER)
    dates,panel,full,_,_ = prepare_market()
    if max(full).year != 2025:
        raise ValueError("research exceeds or misses limit")
    estimates = market_covariance(dates,panel,full,fixed_calendar(tuple(full),"month"))
    LOCAL.mkdir(parents=True,exist_ok=True)
    costs = {}
    for cost in COSTS:
        costs[cost] = {}
        for window in WINDOWS:
            source = prior["costs"][cost][window]
            first = date.fromisoformat(source["first"])
            context = {d:info for d,info in full.items() if d>=first}
            costs[cost][window] = play_window(cost, window, source, dates, panel, context, estimates, bank, curve)
    output = {"holdout_2026_opened":False,"price_archive_sha256":ARCHIVE_SHA256,
              "prior_sha256_lf":prior_sha,"interest_sha256":curve_sha,"bank_calendar_sha256":bank_shas,
              "costs":costs,"classifications":classifications(costs)}
    (LOCAL/"METRICS.json").write_bytes(serialize(output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--turn-id")
    mode.add_argument("--reproduce-closed", action="store_true")
    launch = parser.parse_args()
    if launch.turn_id:
        (OUT/"NATIVE_START.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",launch.turn_id)))
    elif not str(fields(OUT/"STATE.md")["status"]).startswith("COMPLETE_"):
        parser.error("closed task required for reproduction")
    run()
    if launch.turn_id:
        (OUT/"NATIVE_READBACK.json").write_bytes(serialize(verify_dispatch(OUT/"STATE.md",launch.turn_id)))
