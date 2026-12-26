"""Search round 42: own Bitcoin or stay out, going by money and mood in the wider world. Plan: results/plans/2026-12-26_Search_Round42_plan.md

Plain English: when the American central bank creates money, the dollar gets cheaper, interest falls and people are calm, more money may flow into Bitcoin. None of these signals looks at
Bitcoin's own price, so they shouldn't simply copy the Bitcoin bot. Book-keeping, judging and the luck test come from round 29.

Sources (Kaggle copies of the FRED series of the St. Louis Fed): madhur321/trend-fred-walcl, -dtwexbgs, -dgs10, -vixcls, as SERIES.zip in --chain. Bitcoin: mczielinski/bitcoin-historical-data (Bitstamp minutes).
Usage:  python backtests/money_round42.py --chain /tmp/econ --bitstamp /tmp/chain/bs.zip --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import zipfile

import pandas as pd

import chain_round29 as C

C.FOUND, C.CHECKED = C.RESULTS / "2026-12-26_Search_Round42_practice.json", C.RESULTS / "2026-12-26_Search_Round42_check.json"
C.PLAYERS = dict(printing=("own while the American central bank's possessions are larger than n days ago", (90, 45, 180)), dollar=("own while the dollar is below its average of the past n days", (90, 45, 180)),
                 rates=("own while ten-year interest is lower than n days ago", (90, 45, 180)), calm=("own while the fear index of the past 10 days is below its average of the past n days", (365, 180, 730)))
SERIES = dict(printing=("walcl", 1), dollar=("dtwexbgs", 7), rates=("dgs10", 1), calm=("vixcls", 0))      # name of the file; days until the figure is public


def load(folder, bitstamp, end):
    """Bitcoin's daily closes (midnight UTC) and the outside figures on the day they became public, nothing after `end`."""
    end = pd.Timestamp(end)
    with zipfile.ZipFile(bitstamp) as z, z.open("btcusd_1-min_data.csv") as f:
        m = pd.read_csv(f, usecols=["Timestamp", "Close"])
    m = m[m.Timestamp < (end + pd.Timedelta(days=1)).timestamp()].dropna()
    price = m.groupby((m.Timestamp // 86400).astype(int)).Close.last()
    price.index = pd.to_datetime(price.index, unit="D")
    D = {}
    for p, (f, wait) in SERIES.items():
        s = pd.read_csv(zipfile.ZipFile(folder / f"{f}.zip").open("series.csv"), parse_dates=["date"]).set_index("date").value.dropna()
        s.index += pd.Timedelta(days=wait)
        D[p] = s[:end]
    return price.asfreq("D").ffill(), pd.DataFrame(D).reindex(pd.date_range("2009-01-01", end)).ffill()


def signal(D, player, n):
    x = D[player]
    if player == "dollar":
        return (x < x.rolling(n, min_periods=int(n * .7)).mean()).astype(float)
    if player == "calm":
        return (x.rolling(10).mean() < x.rolling(n, min_periods=int(n * .7)).mean()).astype(float)
    return ((x > x.shift(n)) if player == "printing" else (x < x.shift(n))).astype(float)


C.load, C.signal = load, signal

if __name__ == "__main__":
    C.main()
    for f in (C.FOUND, C.CHECKED):                                     # round 29 writes its own plan and date
        if f.exists():
            f.write_text(f.read_text().replace("2026-12-25_Search_Round29_plan.md", "2026-12-26_Search_Round42_plan.md").replace('"opened": "2026-12-25"', '"opened": "2026-12-26"'))
