"""Cloud-only data entitlement and dated universe probe. It places no orders."""

from AlgorithmImports import DataNormalizationMode, QCAlgorithm, Resolution


WINDOWS = {
    "2017": ((2017, 9, 27), (2017, 10, 2), {"AAPL", "BABA", "BIDU", "QQQ", "ROKU", "SPY"}),
    "2020": ((2020, 10, 12), (2020, 10, 16), {"AAPL", "BABA", "QQQ", "QQQM", "SPY"}),
    "2023": ((2023, 3, 8), (2023, 3, 15), {"BABA", "QQQ", "SBNY", "SIVB", "SPY"}),
    "2025": ((2025, 11, 10), (2025, 11, 14), {"BABA", "FI", "FISV", "QQQM", "SPY"}),
}


class USResearchUniverseProbe(QCAlgorithm):
    def initialize(self):
        year = self.get_parameter("audit-year") or "2023"
        if year not in WINDOWS:
            raise ValueError("audit-year must be 2017, 2020, 2023, or 2025")
        start, end, self._watch = WINDOWS[year]
        self.set_start_date(*start)
        self.set_end_date(*end)
        self.set_cash(100_000)
        self.universe_settings.asynchronous = False
        self._spy = self.add_equity(
            "SPY", Resolution.DAILY, fill_forward=False,
            data_normalization_mode=DataNormalizationMode.RAW,
        ).symbol
        self._universe_days = 0
        self._spy_bars = 0
        self.add_universe(self._observe_universe)

    def _observe_universe(self, rows):
        ids = set()
        positive_rows = 0
        total_rows = 0
        future_rows = 0
        observed_dates = set()
        seen_watch = set()
        for row in rows:
            symbol = row.symbol
            security_id = str(symbol.id)
            ids.add(security_id)
            total_rows += 1
            future_rows += row.end_time > self.time
            observed_dates.add(str(row.time.date()))
            if row.price > 0 and row.volume > 0:
                positive_rows += 1
            ticker = symbol.value
            if ticker in self._watch:
                seen_watch.add(f"{ticker}:{security_id}")
        self._universe_days += 1
        self.log(
            f"UNIVERSE decision={self.time} rows={total_rows} unique_ids={len(ids)} "
            f"positive={positive_rows} future_rows={future_rows} "
            f"source_dates={','.join(sorted(observed_dates))} "
            f"watch={','.join(sorted(seen_watch))}"
        )
        return []

    def on_data(self, data):
        if data.bars.contains_key(self._spy):
            bar = data.bars[self._spy]
            if 0 < bar.low <= min(bar.open, bar.close) <= max(bar.open, bar.close) <= bar.high and bar.volume > 0:
                self._spy_bars += 1

    def on_end_of_algorithm(self):
        self.log(f"DATA_PROBE universe_batches={self._universe_days} raw_spy_bars={self._spy_bars}")
