"""Long daily price histories for search round 8: US stocks sorted by growth, strength and industry since 1926, Fed meeting days, and early fund prices.

Plain English: groups of stocks as they were known at the time, so companies that later died are still in them. Nothing from 2026 is kept.

Usage:  python backtests/long_data.py --out /tmp/long        (after team_data.py, whose folder gives the fund prices from 2016 on)
"""
import argparse
import io
import subprocess
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

KAGGLE = "https://www.kaggle.com/api/v1/datasets/download/"
SETS = dict(french="nikitamanaenkov/famafrench-factors-and-portfolios", fomc="johnsonhincken/fomc-decisions-and-market-reactions-1994-2026", funds="borismarjanovic/price-volume-data-for-all-us-stocks-etfs")
UNI = "data/US/Portfolios/Univariate/Portfolios_Formed_on_"
FRENCH = dict(market="data/US/Factors/F-F_Research_Data_Factors_daily.csv", industries="data/Industry/49_Industry_Portfolios_Daily.csv", strength="data/Other/6_Portfolios_ME_Prior_12_2_Daily.csv",
              growing=UNI + "INV_Daily.csv", profit=UNI + "OP_Daily.csv", value=UNI + "BE-ME_Daily.csv")


def table(z, path):
    """First table of a file: returns weighted by company size, as fractions. Holes stay holes."""
    L = z.read(path).decode("latin1").splitlines()
    i = next(k for k, l in enumerate(L) if l.startswith(",") and "," in l[1:])
    j = next(k for k in range(i + 1, len(L)) if not L[k].strip()[:8].isdigit())
    d = pd.read_csv(io.StringIO("\n".join(["day" + L[i]] + L[i + 1:j])))
    d.index = pd.to_datetime(d.pop("day").astype(str))
    d.columns = [c.strip() for c in d]
    return d.where(d > -99) / 100


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    out = ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    zips = {}
    for k, s in SETS.items():
        f = out / f"{k}.zip"
        if not f.exists():
            subprocess.run(["curl", "-sfL", "-o", str(f), KAGGLE + s], check=True)
        zips[k] = zipfile.ZipFile(f)
    for k, p in FRENCH.items():
        d = table(zips["french"], p)
        d[:"2025-12-31"].to_pickle(out / f"{k}.pkl")
        print(k, d.shape, d.index[0].date(), d.index[-1].date())
    d = pd.read_csv(zips["fomc"].open("output/fomc_market_reactions.csv"), parse_dates=["market_date"])
    d = d[(d.meeting_type == "scheduled") & (d.market_date < "2026-01-01")].market_date
    np.save(out / "fed_days.npy", d.to_numpy())
    for s in ("tlt", "gld", "qqq"):
        d = pd.read_csv(zips["funds"].open(f"ETFs/{s}.us.txt"), parse_dates=["Date"], index_col=0).Close
        d.to_pickle(out / f"{s}.pkl")
        print(s, len(d), d.index[0].date(), d.index[-1].date())
