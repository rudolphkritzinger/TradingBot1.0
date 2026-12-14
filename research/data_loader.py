"""Load and clean an MT5 M1 export (tab-separated) for US500 research.

Plain English: MT5 saves price bars in "broker time". This file reads the
export, throws out broken rows, and adds a New York clock column so every
day's 9:30 open can be found no matter what daylight saving is doing.

Usage:
    from research.data_loader import load_mt5_m1, split_is_oos
    df = load_mt5_m1("data/US500m_M1_202312140000_202612141141.csv")
    is_df, oos_df = split_is_oos(df)

Command line (prints a quality report):
    python research/data_loader.py data/US500m_M1_....csv

Broker time: Exness MT5 servers run on UTC+0 all year (no DST). This was
checked against the data: the busiest minute of the day lands at 13:30 server
in US summer time and 14:30 in US winter time, which is exactly 9:30 New York.
The bot (MQL5) must apply the US DST rule itself; TimeCurrent() is UTC.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

SERVER_TZ = "UTC"            # Exness server time = UTC+0, no DST
NY_TZ = "America/New_York"
POINT = 0.01                  # US500m: 2 decimals, so 1 point = 0.01 index points

# Hidden out-of-sample period. Do NOT look at it until a strategy is frozen.
OOS_START = pd.Timestamp("2026-01-01", tz=NY_TZ)


def load_mt5_m1(path: str | Path) -> pd.DataFrame:
    """Read an MT5 M1 export and return a clean DataFrame.

    Index: bar open time in UTC (tz-aware).
    Columns: open, high, low, close, tickvol, spread_pts, spread (index points),
             ny_time (New York wall clock), ny_date, ny_minute (minutes after midnight NY).
    """
    df = pd.read_csv(path, sep="\t")
    df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
    df = df.drop(columns=["date", "time", "vol"]).rename(columns={"spread": "spread_pts"})
    df.index = ts.dt.tz_localize(SERVER_TZ)
    df.index.name = "time_utc"

    # Clean: drop exact duplicate timestamps (keep first) and broken bars
    df = df[~df.index.duplicated(keep="first")].sort_index()
    bad = (
        (df["high"] < df[["open", "close"]].max(axis=1))
        | (df["low"] > df[["open", "close"]].min(axis=1))
        | (df[["open", "high", "low", "close"]] <= 0).any(axis=1)
    )
    df = df[~bad]

    df["spread"] = df["spread_pts"] * POINT
    ny = df.index.tz_convert(NY_TZ)
    df["ny_time"] = ny
    df["ny_date"] = ny.date
    df["ny_minute"] = ny.hour * 60 + ny.minute
    return df


def cash_session(df: pd.DataFrame, start="09:30", end="16:00") -> pd.DataFrame:
    """Only weekday bars inside the US cash session (New York clock), end exclusive.

    Note: on US holidays the CFD still trades until 13:00 NY (futures hours),
    so use `trading_days()` to drop holidays and half days.
    """
    df = df[df.index.dayofweek < 5]
    h1, m1 = map(int, start.split(":"))
    h2, m2 = map(int, end.split(":"))
    return df[(df["ny_minute"] >= h1 * 60 + m1) & (df["ny_minute"] < h2 * 60 + m2)]


def trading_days(df: pd.DataFrame, min_bars: int = 385) -> list:
    """NY dates with a (nearly) complete 9:30-16:00 session.

    Drops US holidays (CFD trades till 13:00), half days (13:15 close) and the
    few days with big data holes. 385 of 390 bars allows the odd missing minute.
    """
    n = cash_session(df).groupby("ny_date").size()
    return list(n[n >= min_bars].index)


def split_is_oos(df: pd.DataFrame, oos_start: pd.Timestamp = OOS_START):
    """In-sample (research) and hidden out-of-sample (final check only)."""
    return df[df["ny_time"] < oos_start], df[df["ny_time"] >= oos_start]


def quality_report(path: str | Path) -> None:
    raw = pd.read_csv(path, sep="\t")
    df = load_mt5_m1(path)
    print(f"rows raw {len(raw):,}  clean {len(df):,}  removed {len(raw) - len(df):,}")
    print(f"from {df.index[0]}  to {df.index[-1]} (UTC)")
    print(f"zero-range bars {(df.high == df.low).sum():,} (normal in quiet hours)")
    cash = cash_session(df)
    print(f"cash-session bars {len(cash):,}, zero-range {(cash.high == cash.low).sum():,}")
    per_day = cash.groupby("ny_date").size()
    print(f"cash-session days {len(per_day)}, full (390 bars) {(per_day == 390).sum()}")
    print("days with < 380 cash bars:")
    print(per_day[per_day < 380].to_string())
    print("spread (points) in cash session:")
    print(cash["spread_pts"].describe().to_string())
    is_df, oos_df = split_is_oos(df)
    good = set(trading_days(df))
    print(f"usable full trading days {len(good)}")
    print(f"in-sample days {len(set(is_df['ny_date']) & good)}, out-of-sample days {len(set(oos_df['ny_date']) & good)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    quality_report(sys.argv[1])
