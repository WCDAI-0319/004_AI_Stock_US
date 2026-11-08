"""Reproduce the fixed Jacobs continuing-operations scope decision."""
import hashlib
import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILE = ROOT / "RESULTS/us-2025-j-continuing-ops-fcf-scope-20261109/SOURCES.json"
CUTOFF = datetime.fromisoformat("2025-11-28T14:30:00Z")
CIK = "0000052988"
PERIODS = {
    "2024": ["2023-09-30", "2024-09-27"],
    "2025": ["2024-09-28", "2025-09-26"],
}


def validate_source(source):
    if (
        source["cik"] != CIK
        or source["currency"] != "USD"
        or datetime.fromisoformat(source["available_at_or_before_utc"]) >= CUTOFF
    ):
        raise ValueError("Source identity, currency or availability is outside scope")


def audit(sources, root):
    sec = sources["sec_10k"]
    bridge = sources["fy2024_issuer_bridge"]
    validate_source(sec)
    validate_source(bridge)
    if bridge["period"] != PERIODS["2024"]:
        raise ValueError("Issuer bridge does not cover FY2024")

    years = {}
    for year, period in PERIODS.items():
        row = sec["years"][year]
        if row["period"] != period:
            raise ValueError(f"Unexpected fiscal period for {year}")
        capex = row["consolidated_capex"] - row["discontinued_capex"]
        years[year] = {
            "period": period,
            "consolidated_cfo_usd_thousands": row["consolidated_cfo"],
            "consolidated_capex_usd_thousands": row["consolidated_capex"],
            "consolidated_fcf_usd_thousands": row["consolidated_cfo"] - row["consolidated_capex"],
            "continuing_revenue_usd_thousands": row["continuing_revenue"],
            "continuing_capex_usd_thousands": capex,
            "continuing_cfo_usd_thousands": None,
            "continuing_fcf_usd_thousands": None,
            "continuing_fcf_margin": None,
        }

    prior, current = years["2024"], years["2025"]
    prior_cfo = bridge["continuing_cfo"]
    prior_capex = prior["continuing_capex_usd_thousands"]
    prior_fcf = prior_cfo - prior_capex
    if bridge["continuing_capex"] != prior_capex or bridge["continuing_fcf"] != prior_fcf:
        raise ValueError("FY2024 issuer cash flow bridge does not reconcile")
    prior.update({
        "continuing_cfo_usd_thousands": prior_cfo,
        "continuing_fcf_usd_thousands": prior_fcf,
        "continuing_fcf_margin": str(Decimal(prior_fcf) / prior["continuing_revenue_usd_thousands"]),
        "implied_discontinued_cfo_usd_thousands": prior["consolidated_cfo_usd_thousands"] - prior_cfo,
    })

    # Bounds of a rounded difference, conditional on the same continuing scope.
    # Even if the consolidated total lies inside the interval, it is not an exact bridge.
    midpoint = prior_cfo - sec["fy2025_continuing_cfo_decline_rounded"]
    half_step = sec["decline_rounding_increment"] // 2
    cfo_bounds = [midpoint - half_step, midpoint + half_step]
    fcf_bounds = [bound - current["continuing_capex_usd_thousands"] for bound in cfo_bounds]

    published = {}
    for year, item in sources["baseline"].items():
        raw = (root / item["path"]).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != item["sha256"]:
            raise ValueError(f"Published {year} baseline changed")
        published[year] = json.loads(raw)

    old, new = published["2020"], published["2025"]
    ranking = new["after"]["ranking"]
    return {
        "status": "DECISION_READY_LIMITED",
        "gate": "J_CONTINUING_FCF_SCOPE_DECISION_READY",
        "cik": CIK,
        "cutoff_utc": CUTOFF.isoformat(),
        "current_cfo_status": "CONTINUING_CFO_UNKNOWN",
        "current_margin_status": "FCF_MARGIN_UNKNOWN",
        "years": years,
        "fy2025_sensitivity_only": {
            "cfo_usd_thousands_bounds": cfo_bounds,
            "fcf_usd_thousands_bounds": fcf_bounds,
            "margin_bounds": [
                str(Decimal(bound) / current["continuing_revenue_usd_thousands"])
                for bound in fcf_bounds
            ],
        },
        "published_baseline_parity": {
            "2020": {
                "sha256": sources["baseline"]["2020"]["sha256"],
                "coverage": [old["after_coverage"], old["universe"]],
                "j_fcf_usd": int(Decimal(old["six_repairs"]["J"]["fcf_usd"])),
            },
            "2025": {
                "sha256": sources["baseline"]["2025"]["sha256"],
                "coverage": [new["after_coverage"], new["universe"]],
                "j_ranked": "J" in ranking,
                "leader": new["after"]["winner"],
                "top_five": ranking[:5],
            },
        },
    }


if __name__ == "__main__":
    sources = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
    result = audit(sources, ROOT)
    print(json.dumps(result, indent=2, sort_keys=True))
