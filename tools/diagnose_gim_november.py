"""Read only the separately authorized November 2026 market diagnostic."""
import argparse
from csv import DictReader
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal as D
from io import StringIO
import json
from pathlib import Path
from subprocess import run
from urllib.request import urlopen
from zipfile import ZipFile

from tools.replay_gim_early_warning import (
    ARCHIVE, ARCHIVE_SHA256, LOCAL, OUT, LOW, ONE, SYMBOLS, digest, features, policies, serialize, warning,
)

HISTORICAL = "3da76336ede3a4209efedb61b9f2edfe9b672a21"
START, END, FINAL_NEXT = date(2026, 11, 2), date(2026, 11, 20), date(2026, 11, 23)
WARMUP_FIRST = date(2025, 10, 1)
SEED = date(2026, 10, 26)
VIX_URL = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"
DIAG = LOCAL / "november_diagnostic"


def require_frozen():
    run(["git", "merge-base", "--is-ancestor", HISTORICAL, "HEAD"], check=True)
    for name in ("PROTOCOL.md", "CALIBRATION.json", "METRICS.json"):
        result = run(["git", "diff", "--quiet", HISTORICAL, "--", (OUT / name).relative_to(OUT.parent.parent)],
                     check=False)
        if result.returncode:
            raise ValueError(f"frozen historical output changed: {name}")


def close_window(path):
    prices = {}
    with ZipFile(path) as source:
        for symbol in SYMBOLS:
            members = [n for n in source.namelist() if Path(n).name.lower() == f"{symbol.lower()}.us.txt"]
            if len(members) != 1:
                raise ValueError(f"ambiguous archive series: {symbol}")
            bars = {}
            with source.open(members[0]) as reader:
                if not reader.readline().startswith(b"<TICKER>,<PER>,<DATE>"):
                    raise ValueError("invalid Stooq daily artifact")
                for line in reader:
                    ticker, unit, field, rest = line.split(b",", 3)
                    if not WARMUP_FIRST.strftime("%Y%m%d").encode() <= field <= b"20261120":
                        continue
                    day = date.fromisoformat(field.decode())
                    opening, high, low, close = map(D, map(bytes.decode, rest.split(b",")[1:5]))
                    if (ticker != f"{symbol}.US".encode() or unit != b"D" or day in bars
                            or not 0 < low <= min(opening, close) <= max(opening, close) <= high):
                        raise ValueError(f"invalid bar: {symbol} {day}")
                    bars[day] = (opening, close)
            prices[symbol] = bars
    return prices


def get_vix(refresh):
    cache = DIAG / "CBOE_VIX_DIAGNOSTIC.json"
    if refresh:
        with urlopen(VIX_URL, timeout=20) as response:
            data = response.read(5_000_000)
        rows = {d.isoformat(): row["CLOSE"] for row in DictReader(StringIO(data.decode("utf-8-sig")))
                if SEED <= (d := datetime.strptime(row["DATE"], "%m/%d/%Y").date()) <= END}
        cache.write_bytes(serialize({"observed_at_utc": datetime.now(timezone.utc).isoformat(),
                                    "source": VIX_URL, "rows": rows}))
    data = json.loads(cache.read_bytes())
    result = {date.fromisoformat(d): D(x) for d, x in data["rows"].items()}
    if set(result) != set(sessions(SEED, END)):
        raise ValueError("Cboe observation calendar mismatch in the November window")
    return result, digest(cache), data["observed_at_utc"]


def sessions(start, end):
    return tuple(start + timedelta(days=i) for i in range((end - start).days + 1)
                 if (start + timedelta(days=i)).weekday() < 5)


def rows_for(prices, vix, thresholds):
    warmup = sorted(d for d in prices["SPY"] if d < SEED)
    calendar = (*warmup, *sessions(SEED, END))
    find = {day: i for i, day in enumerate(calendar)}
    series = {s: [prices[s].get(d, (None, None))[1] for d in calendar] for s in SYMBOLS}
    observed, trend, alerts, averages = {}, {}, {}, {}
    scale, streak, early_known, clear = None, 0, False, 0
    for close_day, open_day in zip(sessions(SEED, END), (*sessions(SEED, END)[1:], FINAL_NEXT), strict=True):
        i = find[close_day] + 1
        current = features(series, i, vix.get(close_day))
        observed[open_day] = current
        alert = warning(current, D(thresholds["credit"]), D(thresholds["vix"]))
        alerts[open_day] = alert
        clear = clear + 1 if alert is False else 0
        early_known = early_known or alert is True or clear >= 2
        recent = series["SPY"][i - 200:i]
        avg = sum(recent) / 200 if len(recent) == 200 and None not in recent else None
        averages[close_day] = avg
        if avg is None:
            scale, streak = None, 0
        elif recent[-1] < avg:
            scale, streak = LOW, 0
        else:
            streak += 1
            if streak >= 5:
                scale = ONE
        trend[open_day] = {"scale": scale, "streak": streak, "early_known": early_known}
    decisions = policies(observed, trend, alerts)
    anchor = {"asof": date(2026, 10, 30), "open": START, "alert": alerts[START],
              "original": trend[START]["scale"],
              "factors": {arm: p[START] for arm, p in decisions.items()},
              "spy_open_observed": prices["SPY"].get(START, (None, None))[0]}
    rows = []
    for d, following in zip(sessions(START, END), (*sessions(START, END)[1:], FINAL_NEXT), strict=True):
        inputs = observed[following]
        original = trend[following]
        price = prices["SPY"].get(d, (None, None))[1]
        result = {arm: p[following] for arm, p in decisions.items()}
        for arm in ("EARLY", "BOTH"):
            if original["scale"] != LOW and (not original["early_known"] or alerts[following] is None):
                result[arm] = None
        if original["scale"] == LOW and original["streak"] >= 2 and inputs["below"] is None:
            result["STAGED"] = result["BOTH"] = None
        rows.append({"signal_date": d, "earliest_open": following, "credit": inputs["credit"],
            "sectors_below_ma100": inputs["below"], "vix": inputs["vix"], "spy_close": price,
            "spy_prev_average200": averages[d], "spy_below_ma50": inputs["weak"], "alert": alerts[following],
            "confirmation_streak": original["streak"] if original["scale"] is not None else None,
            "original": original["scale"], "factors": result,
            "spy_next_open_observed": prices["SPY"].get(following, (None, None))[0]})
    return rows, anchor


def market_marks(rows, prices):
    anchor = prices["SPY"].get(date(2026, 10, 30), (None, None))[1]
    if anchor is None:
        raise ValueError("missing Oct 30 signal or mark anchor")
    available = {r["signal_date"]: r["spy_close"] for r in rows if r["spy_close"] is not None}
    low = min(available, key=available.__getitem__) if available else None
    post = {d: p for d, p in available.items() if low is not None and d > low}
    rebound = max(post, key=post.__getitem__) if post else None
    tail = [p for d, p in available.items() if rebound is not None and d > rebound]
    return {"price_sessions": len(available), "latest_available_mark": next(reversed(available), None),
            "observed_low": low, "change_from_oct30_to_low": available[low] / anchor - ONE if low else None,
            "observed_post_low_high": rebound,
            "change_from_low_to_post_low_high": available[rebound] / available[low] - ONE if rebound else None,
            "change_from_rebound_to_later_low": min(tail) / available[rebound] - ONE if tail else None,
            "end_spy_mark_available": END in available}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-cboe", action="store_true")
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    opt = parser.parse_args()
    require_frozen()
    raw_sha = digest(opt.archive)
    if opt.archive == ARCHIVE and raw_sha != ARCHIVE_SHA256:
        raise ValueError("archived snapshot changed")
    DIAG.mkdir(parents=True, exist_ok=True)
    vix, vix_sha, acquired = get_vix(opt.refresh_cboe)
    prices = close_window(opt.archive)
    thresholds = json.loads((OUT / "CALIBRATION.json").read_bytes())["signals"]
    rows, anchor = rows_for(prices, vix, thresholds)
    complete_signals = sum(row["alert"] is not None for row in rows)
    result = {"historical_freeze_commit": HISTORICAL, "vix_local_sha256": vix_sha,
              "price_archive_sha256": raw_sha, "cboe_read_at_utc": acquired,
              "market": market_marks(rows, prices), "days": rows, "complete_signal_days": complete_signals,
              "initial_session": anchor,
              "portfolio_nov20_nav": "UNKNOWN", "actual_fills": "UNKNOWN"}
    (DIAG / "DIAGNOSTIC_DETAIL.json").write_bytes(serialize(result))
    print(serialize({k: v for k, v in result.items() if k != "days"}).decode().strip())


if __name__ == "__main__":
    main()
