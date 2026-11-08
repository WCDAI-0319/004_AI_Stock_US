"""Replay two new 70/30 mechanisms on a fixed historical proxy panel."""
import argparse
from datetime import date
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path

from tools.replay_fubon_buying_power import BrokerExecution, bank_calendar, plain
from tools.replay_gim_satellite import CAPITAL, ONE, ZERO, exposure_path, metrics, replay
from tools.replay_gim_timing import BROKER, HOLD, inputs, phases, restore


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "RESULTS/us-v3-goal-driven-batch-research-20261109"


def validate_sessions(sessions):
    if (len(sessions) != 2514 or sessions[0] != date(2016, 1, 4)
            or sessions[-1] != date(2025, 12, 31)
            or list(sessions) != sorted(set(sessions))
            or sum(day.year >= 2017 for day in sessions) != 2262):
        raise ValueError("Invalid 2016 warm-up or 2017–2025 research clock")


def diversified(_variant, pool, rows):
    weights = {"SPY": D(".70")}
    budget = D(".10")
    for sector, names in pool.items():
        selected = [name for name in names if (rows.get(name) or {}).get("status") == "ELIGIBLE"] or [sector]
        share = budget / len(selected)
        weights.update(dict.fromkeys(selected, share))
        weights[selected[-1]] = budget - share * (len(selected) - 1)
    return weights


def shallow_path(sessions, bars, risks):
    cap = ONE
    path = {}
    for i, day in enumerate(sessions):
        if day not in risks:
            continue
        if i < 63:
            raise ValueError("Shallow G requires 63 completed sessions")
        completed = [bar.close for bar in bars[i - 63:i]]
        loss = ONE - completed[-1] / max(completed)
        _, below, above, _, _ = risks[day]
        if loss >= D(".10") and below >= 6:
            cap = D(".75")
        elif loss >= D(".06") and below >= 5:
            cap = min(cap, D(".875"))
        elif loss < D(".06") and above >= 6:
            cap = ONE
        elif above >= 5:
            cap = max(cap, D(".875"))
        path[day] = cap, False
    return path


def rebound_windows(daily, control):
    windows = []
    for start, recovered in phases(daily):
        end = recovered if recovered is not None else len(daily) - 1
        base = start - 1
        start_nav = daily[base]["nav"] if base >= 0 else CAPITAL
        control_nav = control[base]["nav"] if base >= 0 else CAPITAL
        trough = min(range(start, end + 1), key=lambda i: control[i]["nav"])
        defense_loss = daily[trough]["nav"] / start_nav - ONE
        control_loss = control[trough]["nav"] / control_nav - ONE
        own_bounce = daily[end]["nav"] / daily[trough]["nav"] - ONE
        control_bounce = control[end]["nav"] / control[trough]["nav"] - ONE
        windows.append({
            "first_reduction": daily[start]["day"],
            "control_trough": control[trough]["day"],
            "full_cap_restored": daily[end]["day"] if recovered is not None else None,
            "last_measured": daily[end]["day"],
            "defense_pnl_to_trough_usd": daily[trough]["nav"] - start_nav,
            "control_pnl_to_trough_usd": control[trough]["nav"] - control_nav,
            "loss_avoided_return": defense_loss - control_loss,
            "defense_rebound_usd": daily[end]["nav"] - daily[trough]["nav"],
            "control_rebound_usd": control[end]["nav"] - control[trough]["nav"],
            "missed_rebound_return": control_bounce - own_bounce,
        })
    return windows


def summary(case, reference, control, panel, index):
    daily = case["daily"]
    if [row["day"] for row in daily] != [row["day"] for row in reference] or len(daily) != 2262:
        raise ValueError("Strategy and reference calendars differ")
    if any(row["available"] < ZERO or any(q < 0 for q in row["positions"].values()) for row in daily):
        raise ValueError("Negative available cash or short position")
    year_end = {row["day"].year: row["nav"] for row in daily}
    annual = {}
    prior_nav = CAPITAL
    for year, nav in year_end.items():
        annual[year] = {"nav": nav, "return": nav / prior_nav - ONE}
        prior_nav = nav
    gross = sum((abs(fill["units"]) * panel[fill["ticker"]][index[order["day"]]].opening
                 for order in case["orders"] for fill in order["fills"]), ZERO)
    mean_nav = sum(row["nav"] for row in daily) / len(daily)
    exposure = sum(row["exposure"] for row in daily) / len(daily)
    return {
        "annual": annual, "final_nav": daily[-1]["nav"],
        "full": metrics(daily, reference, 2017, 2025),
        "2017_2021": metrics(daily, reference, 2017, 2021),
        "2022_2025": metrics(daily, reference, 2022, 2025),
        "average_exposure": exposure, "average_uninvested_nav_share": ONE - exposure,
        "average_settled_cash": sum(row["cash"] for row in daily) / len(daily),
        "average_available_cash": sum(row["available"] for row in daily) / len(daily),
        "max_direct_stock_weight": max(row["largest_stock"] for row in daily),
        "annual_gross_turnover_to_mean_nav": gross / mean_nav / 9,
        "modeled_cost": {key: case[key] for key in ("fees", "commission", "section31", "slippage")},
        "tickets": case["tickets"], "funding_shortage_days": case["pending_buy"],
        "defense_windows": rebound_windows(daily, control),
    }


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, default=str) + "\n").encode()


def run():
    sessions, panel, quarters, pool, risks, _, original, broker = inputs()
    validate_sessions(sessions)
    index = {day: i for i, day in enumerate(sessions)}
    bank = bank_calendar(BROKER)
    paths = {"hold": exposure_path(risks, "hold"), "shallow": shallow_path(sessions, panel["SPY"], risks)}
    reference = restore(original["cases"]["SPY/hold/10"]["daily"])
    stats, ledger = {}, {}
    for pool_name, names, slippage_levels in (
        ("nine", pool, (0, 10, 25)),
        ("without_ge_exc", {k: [s for s in v if s not in {"GE", "EXC"}] for k, v in pool.items()}, (10,)),
    ):
        for bps in slippage_levels:
            for m, builder in (("quality", None), ("diversified", diversified)):
                for g, path in paths.items():
                    key = f"{pool_name}/{bps}/{m}/{g}"
                    execution = BrokerExecution(sessions, bank, "B_PHASE")
                    case = replay(sessions, panel, quarters, names, path, "quality", bps, False,
                                  execution=execution, weight_builder=builder)
                    if key == "nine/10/quality/hold":
                        old = broker["modes"]["B_PHASE"][HOLD]
                        if plain(case) != {field: old[field] for field in case}:
                            raise ValueError("Original 70/30 M hold ledger parity failed")
                    ledger[key] = case
                    control = ledger[f"{pool_name}/{bps}/{m}/hold"]["daily"]
                    stats[key] = summary(case, reference, control, panel, index)

    for variant in ("SPY", "QQQ", "sector"):
        key = f"benchmark/10/{variant}"
        case = replay(sessions, panel, quarters, pool, paths["hold"], variant, 10, False,
                      execution=BrokerExecution(sessions, bank, "B_PHASE"))
        if variant in {"SPY", "QQQ"}:
            old = original["cases"][f"{variant}/hold/10"]
            comparable = plain(case)
            for order in comparable["orders"]:
                for fill in order["fills"]:
                    fill.pop("price")  # The old CashLedger receipt omitted fill price.
            if comparable != {field: old[field] for field in case}:
                raise ValueError(f"{variant} archived ledger parity failed")
        ledger[key] = case
        stats[key] = summary(case, reference, case["daily"], panel, index)
    effects = {}
    for prefix in ("nine/0", "nine/10", "nine/25", "without_ge_exc/10"):
        qh, qg, mh, mg = (stats[f"{prefix}/{key}"]["final_nav"] for key in
                          ("quality/hold", "quality/shallow", "diversified/hold", "diversified/shallow"))
        effects[prefix] = {
            "diversification_on_hold_usd": mh - qh,
            "shallow_on_quality_usd": qg - qh,
            "shallow_on_diversified_usd": mg - mh,
            "interaction_log_wealth": (mg * qh / (mh * qg)).ln(),
        }
    result = {
        "evidence_class": "EXPLORATORY_PROXY", "formal_sip_gate": "NOT_PASSED", "holdout": "2026_SEALED",
        "capital_usd": CAPITAL, "sessions": len(reference), "pool": pool,
        "archive_input_sha256": original["input_sha256"],
        "matched_cases": stats, "effects": effects,
        "full_ledgers_sha256": hashlib.sha256(encode(ledger)).hexdigest(),
    }
    return result, ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="ignored local directory for ledger and metrics")
    args = parser.parse_args()
    local_root = (ROOT / "DATA/local").resolve()
    output = args.output.resolve()
    if not output.is_relative_to(local_root) or output == local_root:
        parser.error("output must be a task directory under DATA/local")
    result, ledger = run()
    output.mkdir(parents=True, exist_ok=True)
    (output / "METRICS.json").write_bytes(encode(result))
    (output / "LEDGERS.json").write_bytes(encode(ledger))
    print(f"{len(result['matched_cases'])} accounts × {result['sessions']} sessions")


if __name__ == "__main__":
    main()
