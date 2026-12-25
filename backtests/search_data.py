"""Download prices for strategy search round 1 (plan: results/plans/2026-12-25_Search_Round1_plan.md). 2026 is never downloaded.

Plain English: hourly prices for indices, currencies, metals, energy and farm goods (Oanda, free on Hugging Face), hourly prices for coins
(Binance's public archive) and daily prices for US stocks (Alpaca, free plan). Two sets are written to different folders: practice (up to the end
of 2022) and sealed (2023 to 2025), so the search script can't read the sealed years by accident.

Usage:  pip install numpy pandas pyarrow requests
        python backtests/search_data.py --out /tmp/s1 --part cfd|coins|stocks
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import re
import sys
import tarfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coin_data as CD  # noqa: E402
import transfer_data as TD  # noqa: E402

YEARS = {str(y) for y in range(2004, 2026)}
CUT, END = pd.Timestamp("2023-01-01"), pd.Timestamp("2026-01-01")
NEED = """UK100GBP FR40EUR EU50EUR CH20CHF NL25EUR ESPIXEUR JP225USD HK33HKD AU200AUD CN50USD SG30SGD CHINAHHKD US2000USD EURUSD GBPUSD USDCHF AUDUSD NZDUSD
USDCAD EURGBP EURCHF AUDNZD XAGUSD XPTUSD XPDUSD XCUUSD NATGASUSD CORNUSD WHEATUSD SOYBNUSD SUGARUSD""".split()
COINS = "ETH XRP TRX ADA ETC NEO BNB LTC QTUM IOTA XLM ICX ONT VET LINK".split()
H4 = "/mnt/project-files/transfer-h4/h4_bars_209_markets.tar"


def save(out, name, meta, d):
    """d: frame with t (UTC timestamps, bar start), o h l c."""
    d = d[d.t < END].drop_duplicates("t").sort_values("t")
    for part, x in (("practice", d[d.t < CUT]), ("sealed", d)):
        (out / part).mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out / part / f"{name}.npz", meta=meta, t=x.t.to_numpy().astype("datetime64[s]").astype(np.int64), **{k: x[k].to_numpy(float) for k in "ohlc"})
    print(name, meta, len(d), d.t.iloc[0], d.t.iloc[-1], flush=True)


def cfd(out, pool):
    for group, names in TD.GROUPS.items():
        for name in names.split():
            short = name.split("_")[0]
            if short not in NEED or (out / "sealed" / f"{short}.npz").exists():
                continue
            url, files = f"{TD.HF}/api/datasets/bunqi/OANDA_{name}/tree/main/60?limit=1000", []
            while url:
                r = TD.get(url)
                files += [x["path"] for x in r.json()]
                url = r.links.get("next", {}).get("url")
            files = [f for f in files if f.endswith(".parquet") and re.search(r"_(\d{4})-\d\d-\d\d_to", f)[1] in YEARS]
            d = pd.concat(pool.map(lambda f: pd.read_parquet(io.BytesIO(TD.get(f"{TD.HF}/datasets/bunqi/OANDA_{name}/resolve/main/{f}").content)), files))
            save(out, short, group, pd.DataFrame(dict(t=pd.to_datetime(d.time.to_numpy(), unit="s"), o=d.open.to_numpy(), h=d.high.to_numpy(), l=d.low.to_numpy(), c=d.close.to_numpy())))


def coins(out, pool, names=None):
    for coin in names or COINS + [Path(n).stem for n in tarfile.open(H4).getnames() if "coin" in n and n.endswith(".npz")]:
        if (out / "sealed" / f"{coin}.npz").exists() or coin == "BTC":
            continue
        x = CD.get(f"{CD.BASE}?prefix=data/spot/monthly/klines/{coin}USDT/1h/").decode()
        ms = [m for m in sorted(re.findall(r"1h-(\d{4}-\d\d)\.zip</Key>", x)) if m <= CD.LAST]

        def month(ym):
            z = zipfile.ZipFile(io.BytesIO(CD.get(f"{CD.BASE}/data/spot/monthly/klines/{coin}USDT/1h/{coin}USDT-1h-{ym}.zip")))
            return pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4]).to_numpy(float)
        a = np.concatenate(list(pool.map(month, ms)))
        sec = np.where(a[:, 0] > 1e14, a[:, 0] / 1e6, a[:, 0] / 1e3).astype(np.int64)
        save(out, coin, "Coins", pd.DataFrame(dict(t=pd.to_datetime(sec, unit="s"), o=a[:, 1], h=a[:, 2], l=a[:, 3], c=a[:, 4])))


def stocks(out, pool):
    names = sorted(Path(n).stem for n in tarfile.open(H4).getnames() if "stk" in n and n.endswith(".npz"))
    names = [n for n in names if n not in ("AA", "DD", "DOW", "UTX")]
    for k in range(0, len(names), 20):
        bars, q = {}, dict(symbols=",".join(names[k:k + 20]), timeframe="1Day", start="2016-01-01", end="2025-12-31", limit=10000, adjustment="all", feed="sip", asof="2016-07-01")
        while True:
            j = TD.get(TD.ALPACA, params=q, headers=TD.KEYS).json()
            for s, b in (j.get("bars") or {}).items():
                bars.setdefault(s, []).extend(b)
            if not j.get("next_page_token"):
                break
            q["page_token"] = j["next_page_token"]
        for s, b in bars.items():
            d = pd.DataFrame(b)
            d["t"] = pd.to_datetime(d.t).dt.tz_localize(None).dt.normalize()
            save(out, s, "Stocks", d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--part", required=True, choices=["cfd", "coins", "stocks"])
    a = ap.parse_args()
    with cf.ThreadPoolExecutor(12) as pool:
        dict(cfd=cfd, coins=coins, stocks=stocks)[a.part](a.out, pool)


if __name__ == "__main__":
    main()
