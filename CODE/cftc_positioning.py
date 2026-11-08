"""Validated CFTC TFF institutional-position signal and publication clock."""
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal as D
from io import TextIOWrapper
from zipfile import ZipFile


CODES = ("13874A", "209742")
ARCHIVE_KEYS = ("CFTC_Contract_Market_Code", "Report_Date_as_YYYY-MM-DD", "Open_Interest_All",
                "Asset_Mgr_Positions_Long_All", "Asset_Mgr_Positions_Short_All",
                "Lev_Money_Positions_Long_All", "Lev_Money_Positions_Short_All")
API_KEYS = ("cftc_contract_market_code", "report_date_as_yyyy_mm_dd", "open_interest_all",
            "asset_mgr_positions_long", "asset_mgr_positions_short",
            "lev_money_positions_long", "lev_money_positions_short")
SPECIAL = {date.fromisoformat(x): date.fromisoformat(y) for x,y in (
    ("2017-03-28", "2017-04-04"), ("2019-03-26", "2019-04-03"),
    ("2020-12-21", "2020-12-28"), ("2021-06-15", "2021-06-21"),
    ("2023-01-31", "2023-02-24"), ("2023-02-07", "2023-03-03"),
    ("2023-02-14", "2023-03-08"), ("2023-02-21", "2023-03-10"),
    ("2023-02-28", "2023-03-14"), ("2023-03-07", "2023-03-16"),
    ("2023-03-14", "2023-03-21"), ("2025-01-07", "2025-01-13"),
    ("2025-09-30", "2025-11-19"), ("2025-10-07", "2025-11-21"),
    ("2025-10-14", "2025-11-25"), ("2025-10-21", "2025-12-02"),
    ("2025-10-28", "2025-12-05"), ("2025-11-04", "2025-12-09"),
    ("2025-11-10", "2025-12-10"), ("2025-11-18", "2025-12-12"),
    ("2025-11-25", "2025-12-15"), ("2025-12-02", "2025-12-17"),
    ("2025-12-09", "2025-12-19"), ("2025-12-16", "2025-12-23"),
    ("2025-12-23", "2025-12-29"),
)}


@dataclass(frozen=True)
class Signal:
    observed: date
    anchor: date
    cutoff: date
    asset_changes: tuple
    leveraged_changes: tuple


def parse(rows, fields):
    code_key, date_key, *values = fields
    result = {}
    for row in rows:
        code = row[code_key].strip()
        if code not in CODES:
            continue
        day = date.fromisoformat(row[date_key].strip()[:10])
        figures = tuple(int(row[k]) for k in values)
        if not date(2016,1,1) <= day <= date(2025,12,31) or (day, code) in result:
            raise ValueError("out-of-range or duplicate COT position")
        if figures[0] <= 0 or any(not 0 <= n <= figures[0] for n in figures[1:]):
            raise ValueError("invalid position or open interest")
        result[day, code] = figures
    return result


def load(directory):
    with (directory/"cot.csv").open(encoding="utf-8-sig",newline="") as f:
        api = parse(csv.DictReader(f), API_KEYS)
    annual = {}
    for year in range(2016,2026):
        with ZipFile(directory/f"tff-{year}.zip") as z:
            with z.open("FinFutYY.txt") as raw:
                current = parse(csv.DictReader(TextIOWrapper(raw,encoding="latin-1",newline="")), ARCHIVE_KEYS)
                if any(day.year != year for day, _ in current):
                    raise ValueError("annual archive out of year")
                annual.update(current)
    weeks = sorted({day for day, _ in api})
    if api != annual or any((d,c) not in api for d in weeks for c in CODES) or len(weeks) != 522:
        raise ValueError("official annual/PRE COT parity or coverage failed")
    if any(not 5 <= (b-a).days <= 9 for a,b in zip(weeks,weeks[1:])):
        raise ValueError("unexpected weekly gaps")
    return weeks, api


def cutoff(day):
    if date(2018,12,24) <= day <= date(2019,2,26):
        return None
    return max(day+timedelta(days=8), SPECIAL.get(day, day))


def signals(weeks, positions):
    result = []
    for earlier, current in zip(weeks, weeks[4:]):
        earlier_cutoff, current_cutoff = cutoff(earlier), cutoff(current)
        if earlier_cutoff is None or current_cutoff is None or not 24 <= (current-earlier).days <= 32:
            continue
        def changes(long_index, short_index):
            def normalized(day, code):
                values = positions[day, code]
                return D(values[long_index]-values[short_index])/values[0]
            return tuple(normalized(current, c)-normalized(earlier, c) for c in CODES)
        result.append(Signal(current, earlier, max(earlier_cutoff,current_cutoff),
                             changes(1,2), changes(3,4)))
    return result


def available(sessions, released, lag=0):
    """Select the latest known observation at each open. Never use expired data."""
    queue = iter(sorted(released,key=lambda s:(s.cutoff,s.observed)))
    upcoming = next(queue,None)
    latest = None
    output = {}
    for i, day in enumerate(sessions):
        if i < lag:
            output[day] = None
            continue
        while upcoming is not None and upcoming.cutoff < sessions[i-lag]:
            if latest is None or upcoming.observed > latest.observed:
                latest = upcoming
            upcoming = next(queue,None)
        output[day] = latest if latest is not None and (day-latest.observed).days <= 14 else None
    return output
