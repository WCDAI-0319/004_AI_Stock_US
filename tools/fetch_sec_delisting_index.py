"""Collect dated SEC Form 25-NSE search metadata for local verification."""

import argparse
from calendar import monthrange
from datetime import datetime, timezone
from hashlib import sha256
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from tools.build_market_evidence import WORK


SEARCH = "https://efts.sec.gov/LATEST/search-index"
OUTPUT = WORK / "official-events" / "form25-nse-index"
MONTHS = tuple(f"{year:04d}{month:02d}" for year in range(2016, 2026) for month in range(1, 13))


def month_dates(month):
    if month not in MONTHS:
        raise ValueError("month is outside the 2016–2025 window")
    year, number = int(month[:4]), int(month[4:])
    return f"{year:04d}-{number:02d}-01", f"{year:04d}-{number:02d}-{monthrange(year, number)[1]}"


def fetch_page(start, end, offset):
    query = urlencode({"forms": "25-NSE", "startdt": start, "enddt": end,
                       "dateRange": "custom", "from": offset})
    url = f"{SEARCH}?{query}"
    request = Request(url, headers={"User-Agent": "004 historical market data research/1.0",
                                    "Accept": "application/json"})
    with urlopen(request, timeout=22) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("SEC response exceeded the size limit")
    return raw, url


def collect_month(month, output):
    start, end = month_dates(month)
    directory = output / month
    directory.mkdir(parents=True, exist_ok=True)
    receipt_file = directory / "receipt.json"
    if receipt_file.exists():
        receipt = json.loads(receipt_file.read_bytes())
        pages = receipt["pages"]
        if (receipt["month"] == month and pages
                and sum(page["rows"] for page in pages) == receipt["unique_hits"]
                and all(sha256((directory / page["file"]).read_bytes()).hexdigest() == page["sha256"]
                        for page in pages)):
            return receipt["unique_hits"]
        raise ValueError("stored receipt or page hash differs")
    seen, pages = set(), []
    count = None
    while count is None or len(seen) < count:
        offset = len(seen)
        raw, url = fetch_page(start, end, offset)
        payload = json.loads(raw)["hits"]
        total = payload["total"]
        if total["relation"] != "eq" or (count is not None and count != total["value"]):
            raise ValueError("SEC result count is not exact or changed while paging")
        count = total["value"]
        rows = payload["hits"]
        if not rows and offset < count:
            raise ValueError("SEC pagination ended before the declared total")
        for row in rows:
            source = row["_source"]
            if (row["_id"] in seen or source["form"] not in {"25-NSE", "25-NSE/A"}
                    or not start <= source["file_date"] <= end):
                raise ValueError("duplicate or out-of-scope SEC result")
            seen.add(row["_id"])
        filename = f"page-{offset:04d}.json"
        (directory / filename).write_bytes(raw)
        pages.append({"file": filename, "url": url, "rows": len(rows),
                      "sha256": sha256(raw).hexdigest(),
                      "retrieved_at_utc": datetime.now(timezone.utc).isoformat()})
        time.sleep(0.5)
    if len(seen) != count:
        raise ValueError("SEC pages did not match their exact hit count")
    pending = directory / "receipt.tmp"
    pending.write_text(json.dumps({"month": month, "unique_hits": count, "pages": pages},
                                  indent=2) + "\n", encoding="utf-8")
    pending.replace(receipt_file)
    return count


def index_filings(output):
    """Build a local accession index only after all months have verified receipts."""
    accession_index = {}
    monthly_hits = {}
    for month in MONTHS:
        directory = output / month
        receipt = json.loads((directory / "receipt.json").read_bytes())
        monthly_hits[month] = receipt["unique_hits"]
        for page in receipt["pages"]:
            raw = (directory / page["file"]).read_bytes()
            if sha256(raw).hexdigest() != page["sha256"]:
                raise ValueError(f"SEC {month} stored page hash differs")
            for document in json.loads(raw)["hits"]["hits"]:
                source = document["_source"]
                accession = source["adsh"]
                filing = {"filing_date": source["file_date"], "form": source["form"],
                          "registrant_ciks": source["ciks"]}
                if accession in accession_index and accession_index[accession] != filing:
                    raise ValueError(f"conflicting SEC metadata for {accession}")
                accession_index[accession] = filing
    payload = {"monthly_document_hits": monthly_hits, "filings": accession_index}
    pending = output / "filing-index.tmp"
    pending.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    pending.replace(output / "filing-index.json")
    return len(accession_index)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", choices=MONTHS, action="append")
    args = parser.parse_args()
    for month in args.month or MONTHS:
        try:
            print(f"{month} {collect_month(month, OUTPUT)}", flush=True)
        except HTTPError as error:
            parser.exit(2, f"SEC {month} returned HTTP {error.code}.\n")
        except (URLError, TimeoutError, ValueError, KeyError) as error:
            parser.exit(2, f"SEC {month} could not be verified: {error}\n")
    if not args.month:
        print(f"{index_filings(OUTPUT)} unique filings", flush=True)


if __name__ == "__main__":
    main()
