# region imports
from AlgorithmImports import *
# endregion
"""
Test 1, step 0: can QuantConnect's free plan run the stock picker over the whole US market?

Paste this whole file into a new Python project's main.py on quantconnect.com and press Backtest.
It trades nothing. For one year (2008) it does, once a month, what the real test will do:

  1. Takes every US stock QuantConnect had that day (point in time, so delisted ones are included).
  2. Builds the tradable list: price $3+, 20-day average dollar volume $5M+, 20-day ADR 3.5%+.
  3. Ranks the tradable list by 1, 3 and 6-month gain (21, 63, 126 trading days) and finds the top 2%.

It writes one short log line per month and a summary at the end:
  - how many stocks were in the data, how many were tradable, how many made the top 2%
  - how long each month's work took, and the whole run
  - whether Lehman Brothers (LEH, collapsed Sept 2008) is in the data before its collapse

2008 is used because it has a famous bankruptcy to check for and a market crash to stress the scan.
Only data up to each month's first-day selection is used (the selection sees the previous close).
"""
import time

import numpy as np
import pandas as pd

MIN_PRICE = 3.0
MIN_DOLLAR_VOLUME = 5_000_000      # 20-day average
PREFILTER_DOLLAR_VOLUME = 1_000_000  # one-day value, only to keep the history request small
MIN_ADR_PCT = 3.5                  # 20-day average daily range, in %
WINDOWS = (21, 63, 126)            # about 1, 3 and 6 months of trading days
TOP_PCT = 0.02                     # top 2%
HISTORY_BARS = 130
WATCH_TICKER = "LEH"


def scan(history: pd.DataFrame):
    """Turn a daily history frame (multi-index symbol, time) into the month's numbers.

    Returns (tradable, qualified): two DataFrames indexed by symbol.
    Kept free of QuantConnect objects so it can be checked offline.
    """
    closes = history["close"].unstack(level=0)
    highs = history["high"].unstack(level=0)
    lows = history["low"].unstack(level=0)
    volumes = history["volume"].unstack(level=0)

    enough = closes.count() >= max(WINDOWS) + 1
    last20 = slice(-20, None)
    adr_pct = ((highs.iloc[last20] / lows.iloc[last20]) - 1.0).mean() * 100.0
    adv = (closes.iloc[last20] * volumes.iloc[last20]).mean()
    last_close = closes.ffill().iloc[-1]

    stats = pd.DataFrame({"price": last_close, "adv": adv, "adr": adr_pct})
    for w in WINDOWS:
        stats[f"r{w}"] = closes.ffill().iloc[-1] / closes.ffill().iloc[-1 - w] - 1.0

    tradable = stats[
        enough
        & (stats["price"] >= MIN_PRICE)
        & (stats["adv"] >= MIN_DOLLAR_VOLUME)
        & (stats["adr"] >= MIN_ADR_PCT)
    ].dropna()

    score = pd.Series(0, index=tradable.index)
    for w in WINDOWS:
        pct = tradable[f"r{w}"].rank(pct=True)
        score += (pct > 1.0 - TOP_PCT).astype(int)
    tradable = tradable.assign(score=score)
    qualified = tradable[tradable["score"] > 0].sort_values(["score", "r63"], ascending=False)
    return tradable, qualified


class PickerStep0(QCAlgorithm):

    def initialize(self):
        self.set_start_date(2008, 1, 1)
        self.set_end_date(2008, 12, 31)
        self.set_cash(100_000)
        self.universe_settings.resolution = Resolution.DAILY
        self.add_universe(self.select)
        self._month = -1
        self._t0 = time.time()
        self._months_run = 0
        self._work_secs = 0.0
        self._watch_months = []
        self._qualified_counts = []

    def select(self, fundamentals):
        if self.time.month == self._month:
            return Universe.UNCHANGED
        self._month = self.time.month
        t = time.time()

        all_count = 0
        candidates = []
        for f in fundamentals:
            all_count += 1
            if f.symbol.value == WATCH_TICKER:
                self._watch_months.append(self.time.strftime("%b"))
            if not f.has_fundamental_data:   # drops ETFs and funds
                continue
            if f.price >= MIN_PRICE and f.dollar_volume >= PREFILTER_DOLLAR_VOLUME:
                candidates.append(f.symbol)

        tradable_n = qualified_n = 0
        top = ""
        if candidates:
            history = self.history(candidates, HISTORY_BARS, Resolution.DAILY)
            if not history.empty:
                tradable, qualified = scan(history)
                tradable_n, qualified_n = len(tradable), len(qualified)
                top = " ".join(s.value for s in qualified.index[:5])

        secs = time.time() - t
        self._work_secs += secs
        self._months_run += 1
        self._qualified_counts.append(qualified_n)
        self.log(
            f"{self.time:%Y-%m} all={all_count} pre={len(candidates)} "
            f"tradable={tradable_n} top2%={qualified_n} secs={secs:.1f} top5={top}"
        )
        return []   # step 0 holds nothing

    def on_end_of_algorithm(self):
        total = time.time() - self._t0
        months = ", ".join(self._watch_months) or "never"
        self.log(
            f"SUMMARY months={self._months_run} scan_secs={self._work_secs:.0f} "
            f"total_secs={total:.0f} avg_top2%={np.mean(self._qualified_counts or [0]):.0f} "
            f"{WATCH_TICKER}_seen={months}"
        )
