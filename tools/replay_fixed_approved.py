"""Explore position sizing for the user-approved 004 research universe."""
from datetime import date, datetime
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from statistics import stdev
from sys import argv
import json
import math

from tools.evaluate_watchlist_timing import ROOT, load_prices
from tools.replay_forward_pool import last_execution_day
from tools.replay_fubon_buying_power import bank_calendar
from tools.replay_gim_timing import ARCHIVE, BROKER
from tools.replay_portfolio_discovery import fixed_calendar
from tools.replay_portfolio_prototype import SCENARIOS, replay, serialize, stats

APPROVED = ("QQQ", "SMH", "SPCX", "LLY", "ETN", "VRT", "BNTX", "AMGN")
# The approved SpaceX security has no eligible observations in 2022-2025.
HISTORICAL = tuple(symbol for symbol in APPROVED if symbol != "SPCX")
BENCHMARKS = ("SPY", "QQQ", "SMH")
START = date(2022, 1, 1)
END = date(2025, 12, 31)
COSTS = ("25c_10s", "50c_10s")
ARCHIVE_SHA256 = "cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8"
ARMS = {
    "EQUAL_MONTHLY": (False, False),
    "VOL_SIZING": (True, False),
    "TREND_TIMING": (False, True),
    "VOL_AND_TREND": (True, True),
}


def digest(path):
    with path.open("rb") as stream:
        digest_value = sha256()
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest_value.update(block)
        return digest_value.hexdigest()


def prices_and_context():
    starts = dict.fromkeys(sorted(set(HISTORICAL) | set(BENCHMARKS)), "20210101")
    raw = load_prices(ARCHIVE, starts)
    days = sorted(raw["SPY"])
    if days[0] != "20210104" or days[-1] != "20251231":
        raise ValueError("Unexpected coverage in the verified historical window")
    if any(sorted(bars) != days for bars in raw.values()):
        raise ValueError("Price series are missing common historical sessions")
    sessions = tuple(datetime.strptime(day, "%Y%m%d").date() for day in days)
    panel = {s: [bars[day] for day in days] for s, bars in raw.items()}
    context = {}
    for i, day in enumerate(sessions):
        if not START <= day <= END:
            continue
        elapsed = {s: bars[i-200:i] for s, bars in panel.items()}
        if any(len(bars) != 200 for bars in elapsed.values()):
            raise ValueError("Missing completed sessions before a portfolio decision")
        marks = {s: bars[-1].close for s, bars in elapsed.items()}
        adv = {s: sum((b.volume for b in bars[-20:]), D(0)) / 20 for s, bars in elapsed.items()}
        trends = {s: marks[s] >= sum((b.close for b in bars), D(0))/200
                  for s, bars in elapsed.items() if s in HISTORICAL}
        inverse_vol = {}
        for s in HISTORICAL:
            recent = elapsed[s][-64:]
            vol = stdev(math.log(float(b.close/a.close)) for a, b in zip(recent, recent[1:]))
            inverse_vol[s] = D(1) / D(str(vol))
        context[day] = dict(i=i, marks=marks, adv=adv, trends=trends, inverse_vol=inverse_vol,
                            cap=D(1), rank={}, drawdowns={}, rejected={}, filings={})
    return sessions, panel, context


def make_policy(vol_sizing, trend_timing):
    # No competitive ranks or replacement candidates. An exited allocation stays in cash.
    weights = {}
    def policy(day, info, previous, positions, review):
        nonlocal weights
        if review:
            budgets = info["inverse_vol"] if vol_sizing else dict.fromkeys(HISTORICAL, D(1))
            total = sum(budgets.values(), D(0))
            weights = {s: budgets[s] / total for s in HISTORICAL
                       if not trend_timing or info["trends"][s]}
        return tuple(weights), {}, weights, {}
    return policy


def run():
    if digest(ARCHIVE) != ARCHIVE_SHA256:
        raise ValueError("Historical archive hash mismatch")
    receipt = json.loads((ROOT / "RESULTS" / BROKER.name / "SOURCES.json").read_bytes())
    hashes = {}
    for year in range(2017, 2026):
        name = f"tw-{year}.csv"
        hashes[name] = digest(BROKER / name)
        if hashes[name] != receipt["broker_inputs"][name]["sha256"]:
            raise ValueError(f"Bank calendar hash mismatch: {name}")
    sessions, panel, context = prices_and_context()
    bank = bank_calendar(BROKER)
    initial_facts = {min(context): {}}
    args = (sessions, panel, bank, {}, initial_facts, HISTORICAL, context, {},
            last_execution_day(sessions, bank))
    calendar = fixed_calendar(tuple(context), "month")
    result = {
        "approved_universe": APPROVED, "historical_symbols": HISTORICAL,
        "first_session": min(context), "last_session": max(context),
        "price_archive_sha256": ARCHIVE_SHA256, "bank_calendar_sha256": hashes,
        "universe_chosen_retrospectively": True, "spcx_historical_status": "NOT_ELIGIBLE",
        "holdout_2026_opened": False, "accounts": {},
    }
    for cost in COSTS:
        rows_by_name = {name: replay("prototype", SCENARIOS[cost], *args,
                                     policy=make_policy(*arm), rebalance_calendar=calendar)
                        for name, arm in ARMS.items()}
        rows_by_name.update({name: replay(name, SCENARIOS[cost], *args) for name in BENCHMARKS})
        account_stats = {}
        for name, rows in rows_by_name.items():
            allowed = (name,) if name in BENCHMARKS else HISTORICAL
            if len(rows) != len(context) or any(
                row["asof"] >= row["day"] or set(row["positions"]).difference(allowed)
                or set(row["targets"]).difference(allowed) or sum(row["targets"].values()) > D("1.000000000000000001")
                for row in rows
            ):
                raise ValueError(f"Position, timing or cash allocation violated for {name}")
            full = stats(rows, 4)
            annual = {str(y): stats([r for r in rows if r["day"].year == y], 1)["net_return"]
                      for y in range(2022, 2026)}
            metrics = {key: full[key] for key in ("cagr", "mdd", "end_nav", "cash_ratio",
                                                   "yearly_two_way_turnover", "orders",
                                                   "commission", "section31", "slippage")}
            metrics["annual_returns"] = annual
            account_stats[name] = metrics
            print(f"{cost} {name}: CAGR {full['cagr']:.4%}, MDD {full['mdd']:.4%}", flush=True)
        result["accounts"][cost] = account_stats
    return result


if __name__ == "__main__":
    destination = Path(argv[1])
    result = run()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(serialize(result))
