"""Bound the material historical cash events and verify the unopened seal identity."""
from csv import DictReader
from datetime import date
from decimal import Decimal as D
from gzip import open as gzip_open
import json
from math import sqrt
from statistics import stdev

from tools.audit_longrun_sources import SOURCE, get_bars
from tools.replay_approved_long_history import prepare_market
from tools.replay_fixed_approved import ARCHIVE, ROOT, digest
from tools.replay_portfolio_prototype import CAPITAL, serialize
from tools.replay_portfolio_risk_cycle import checked_json
from tools.replay_roadmap_risk_feasibility import ETF_LOCAL, LOCAL, PRIOR
from tools.replay_approved_etf_frontier import verified

ZERO = D(0)
TAX_SCENARIO = D(".30")
BNTX_GROSS_BOUND_USD = D("2.20")


def fixed_tape_adjustment(positions, symbol, prices, distributions, ratio):
    changes, by_day = [], {}
    last_date, last_quantity, last_nav = None, 0, CAPITAL
    previous_nav = CAPITAL
    values = []
    for row in positions:
        day = date.fromisoformat(row["day"])
        current_nav = D(row["nav_net"])
        daily_return = current_nav / previous_nav - 1
        correction = ZERO
        if day in distributions and last_quantity:
            proxy_close, raw_close = prices[last_date]
            # Quantity on the raw-dollar scale, without double-posting a dividend.
            correction = last_quantity * (proxy_close / raw_close) * distributions[day] * ratio / last_nav
            by_day[day] = correction
        changes.append(correction)
        values.append(daily_return)
        last_date, last_quantity, last_nav = day, row["positions"].get(symbol, 0), D(row["nav"])
        previous_nav = current_nav
    old_vol = stdev(map(float, values)) * sqrt(252)
    new_vol = stdev(float(value - shock) for value, shock in zip(values, changes)) * sqrt(252)
    bound = sqrt(252 / (len(values) - 1) * sum(float(v) ** 2 for v in changes))
    return {
        "days": len(values), "cash_events_while_held": len(by_day),
        "largest_daily_return_deduction": max(by_day.values(), default=ZERO),
        "realized_vol_before": old_vol, "realized_vol_after": new_vol,
        "realized_vol_change": new_vol - old_vol, "max_absolute_vol_impact_fixed_positions": bound,
    }


def positioned_rows(file, account):
    with gzip_open(file, "rt", encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream]
    return [row for row in rows if row["account"] == account]


def audit():
    diagnosis, diag_id = checked_json(LOCAL / "DIAGNOSIS.json")
    source, evaluation_id = checked_json(PRIOR / "SOURCE_EVALUATION.json")
    issuer, issuer_id = checked_json(ROOT / "DATA/SOURCE_MANIFEST.json")
    seal, prior_seal_id = checked_json(PRIOR / "SEAL_INVENTORY.json")
    if digest(ARCHIVE) != seal["archive"]["identity_sha256"] or seal["formal_status"] != "NOT_SEALED":
        raise ValueError("the existing 2026 inventory identifies a different snapshot or authorizes different access")
    issue_events = {}
    for dataset in issuer["datasets"]:
        path = ROOT / dataset["local_path"]
        name = dataset["symbol"]
        if digest(path) != dataset["sha256"]:
            raise ValueError("issuer distribution provenance mismatch")
        amounts = ("cash_dividend", "short_gain", "long_gain") if name == "SPY" else ("gross_distribution",)
        with path.open(encoding="utf-8-sig", newline="") as stream:
            distributions = {
                date.fromisoformat(row["ex_date"]): sum(D(row[n] or "0") for n in amounts)
                for row in DictReader(stream)
            }
        if len(distributions) != dataset["rows"] or max(distributions).year > 2025:
            raise ValueError("issuer distribution table contains different events")
        issue_events[name] = (dataset["sha256"], distributions)
    _, _, _, bases, _ = prepare_market()
    tape_prices = {}
    for symbol in ("SPY", "BNTX"):
        path = SOURCE / f"{symbol}_raw.csv"
        if digest(path) != source["symbols"][symbol]["regular_price_source"]["raw"]["sha256"]:
            raise ValueError("anonymous evaluation raw series changed")
        raw = get_bars(path)
        tape_prices[symbol] = {day: (bar.close, raw[day][1]) for day, bar in bases[symbol].items()}
    legacy, _ = checked_json(LOCAL / "PRIMARY_WEEKLY.json")
    completed, _ = checked_json(ROOT / "RESULTS/us-simple-etf-core-risk-matched-20261122/METRICS.json")
    spy_inputs = issue_events["SPY"][1]
    report = {
        "diagnosis_sha256_lf": diag_id, "primary_evaluation_sha256_lf": evaluation_id,
        "issuer_manifest_sha256_lf": issuer_id,
        "gross_distribution_path_hashes": {name: {"sha256": s, "events": len(events)} for name, (s, events) in issue_events.items()},
        "bntx": {
            "test_cash_per_raw_share_usd": BNTX_GROSS_BOUND_USD, "ex_date": date(2022, 6, 2),
            "issuer_record_date": date(2022, 6, 3), "issuer_ads_payment_date": date(2022, 6, 17),
            "analytical_effect_fixed_positions_only": {},
        },
        "spy": {
            "hypothetical_deduction_fraction": TAX_SCENARIO,
            "prior_annual": fixed_tape_adjustment(
                positioned_rows(verified(ETF_LOCAL, completed["cases"]["25c_10s"]["ledger"]), "SPY_MATCH"),
                "SPY", tape_prices["SPY"], spy_inputs, TAX_SCENARIO,
            ),
            "weekly_guard": fixed_tape_adjustment(
                positioned_rows(verified(LOCAL, legacy["ledger"]), "SPY"),
                "SPY", tape_prices["SPY"], spy_inputs, TAX_SCENARIO,
            ),
        },
        "seal": {
            "formal_status": "NOT_SEALED", "prior_inventory_sha256_lf": prior_seal_id,
            "archive_sha256": seal["archive"]["identity_sha256"], "archive_provider": seal["archive"]["provider"],
            "scope": seal["archive"]["symbol_scope"], "previously_exposed": seal["known_exposures"],
            "previous_event_receipt_sha256_lf": seal["previous_event_snapshot"]["receipt_sha256_lf"],
            "previous_event_window": [seal["previous_event_snapshot"]["first"], seal["previous_event_snapshot"]["last"]],
            "read_prices_from_2026": False, "holdout_2026_opened": False,
        },
    }
    for arm in diagnosis["arms"]:
        old, _ = checked_json(PRIOR / f"{arm}_METRICS.json")
        file = verified(ROOT / "DATA/local" / PRIOR.name, old["ledger"])
        for label, source_file, account in (
            ("ANNUAL", file, old["risk_account"]), ("WEEKLY", verified(LOCAL, legacy["ledger"]), arm)
        ):
            report["bntx"]["analytical_effect_fixed_positions_only"][f"{arm}_{label}"] = fixed_tape_adjustment(
                positioned_rows(source_file, account), "BNTX", tape_prices["BNTX"],
                {date(2022, 6, 2): BNTX_GROSS_BOUND_USD}, D(1),
            )
    (LOCAL / "SOURCE_IDENTITY.json").write_bytes(serialize(report))
    print("Verified issuer files, bounded fixed-position cash effects and matched the existing 2026 fingerprint")


if __name__ == "__main__":
    audit()
