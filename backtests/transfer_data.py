"""Download prices for the transfer test (plan: results/plans/2026-12-25_Transfer_v1_plan.md). 2026 is never downloaded.

Plain English: fetches hourly prices for metals, energy, farm goods, indices, currencies and bonds (Oanda, free on Hugging Face), 30-minute
prices for the 15 most traded S&P 500 members of July 2016 in each sector (Alpaca), and 1-minute prices for newer coins (Binance), and stores them all as 4-hour bars.

Usage:  pip install numpy pandas pyarrow requests
        python backtests/transfer_data.py --out /tmp/tr --part cfd|stocks|coins
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import json
import re
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coin_data as CD  # noqa: E402

GROUPS = {
    "Metals": "XAGUSD_Silver XPTUSD_Platinum XPDUSD_Palladium XCUUSD_Copper",
    "Energy": "WTICOUSD_West-Texas-Oil BCOUSD_Brent-Crude-Oil NATGASUSD_Natural-Gas",
    "Farm goods": "CORNUSD_Corn WHEATUSD_Wheat SOYBNUSD_Soybeans SUGARUSD_Sugar",
    "US indices": "SPX500USD_US-SPX-500 NAS100USD_US-Nas-100 US30USD_US-Wall-St-30 US2000USD_US-Russ-2000",
    "Europe indices": "DE30EUR_Germany-30 UK100GBP_UK-100 FR40EUR_France-40 EU50EUR_Europe-50 CH20CHF_Switzerland-20 NL25EUR_Netherlands-25 ESPIXEUR_Spain-35",
    "Asia-Pacific indices": "JP225USD_Japan-225 HK33HKD_Hong-Kong-33 AU200AUD_Australia-200 CN50USD_China-A50 SG30SGD_Singapore-30 CHINAHHKD_China-H-Shares",
    "Main currencies": "EURUSD_EURUSD GBPUSD_GBPUSD USDJPY_USDJPY USDCHF_USDCHF AUDUSD_AUDUSD NZDUSD_NZDUSD USDCAD_USDCAD",
    "Currency crosses": "EURJPY_EURJPY GBPJPY_GBPJPY AUDJPY_AUDJPY EURGBP_EURGBP EURCHF_EURCHF EURAUD_EURAUD GBPCHF_GBPCHF AUDNZD_AUDNZD",
    "Smaller currencies": "USDMXN_USDMXN USDZAR_USDZAR USDTRY_USDTRY USDNOK_USDNOK USDSEK_USDSEK USDPLN_USDPLN USDHUF_USDHUF USDSGD_USDSGD USDCNH_USDCNH",
    "Government bonds": "USB02YUSD_US-2Y-T-Note USB05YUSD_US-5Y-T-Note USB10YUSD_US-10Y-T-Note USB30YUSD_US-T-Bond UK10YBGBP_UK-10Y-Gilt DE10YBEUR_Bund",
    "Gold (known)": "XAUUSD_Gold",
}
HF = "https://huggingface.co"
SP500 = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/763d9fe/data/constituents.csv"
ALPACA = "https://data.alpaca.markets/v2/stocks/bars"
KEYS = {"APCA-API-KEY-ID": "set-by-proxy", "APCA-API-SECRET-KEY": "set-by-proxy"}    # put your own free key here
OLD_COINS = set("BTC ETH EOS XRP TRX ADA ETC NEO BNB LTC QTUM IOTA XLM ICX ONT VET LINK".split())
NOT_COINS = set("USDC TUSD PAX BUSD USDS SUSD EUR GBP AUD UST DAI PAXG USDP WBTC BTCST".split())
LOCK = threading.Lock()
S = requests.Session()
S.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=32))


def get(url, tries=8, **kw):
    for k in range(tries):
        try:
            r = S.get(url, timeout=60, **kw)
            if r.status_code == 200:
                return r
            if r.status_code not in (429, 500, 502, 503, 504):
                r.raise_for_status()
        except (requests.ConnectionError, requests.Timeout):
            pass
        time.sleep(min(60, 2 ** k))
    raise RuntimeError(f"gave up on {url}")


def h4(t, o, h, l, c):
    """Minutes since 1970 (bar start) and prices to 4-hour UTC blocks; same grouping as niche_ideas_v1.h4_bars."""
    b = np.asarray(t, np.int64) // 240
    s = np.flatnonzero(np.r_[True, b[1:] != b[:-1]])
    e = np.r_[s[1:], len(b)]
    return dict(T=b[s] * 240, O=o[s], H=np.maximum.reduceat(h, s), L=np.minimum.reduceat(l, s), C=c[e - 1], n=e - s)


def save(path, meta, t, o, h, l, c):
    np.savez_compressed(path, meta=json.dumps(meta), **h4(t, o, h, l, c))


def cfd(out, pool):
    for group, names in GROUPS.items():
        for name in names.split():
            path = out / "cfd" / f"{name.split('_')[0]}.npz"
            if path.exists():
                continue
            url, files = f"{HF}/api/datasets/bunqi/OANDA_{name}/tree/main/60?limit=1000", []
            while url:
                r = get(url)
                files += [x["path"] for x in r.json()]
                url = r.links.get("next", {}).get("url")
            files = [f for f in files if f.endswith(".parquet") and re.search(r"_(\d{4})-\d\d-\d\d_to", f)[1] < "2026"]
            raw = pool.map(lambda f: pd.read_parquet(io.BytesIO(get(f"{HF}/datasets/bunqi/OANDA_{name}/resolve/main/{f}").content)), files)
            d = pd.concat(raw).drop_duplicates("time").sort_values("time")
            save(path, dict(group=group, name=name), d.time.to_numpy() // 60, *(d[k].to_numpy(float) for k in ("open", "high", "low", "close")))
            print(group, name, len(files), "months", len(d), pd.Timestamp(int(d.time.iloc[0]), unit="s"), flush=True)


def stocks(out, pool):
    members = pd.read_csv(io.StringIO(get(SP500).text), keep_default_na=False)
    members["Symbol"] = members.Symbol.str.replace("-", ".")

    # The 15 most traded of each sector, by dollars traded January to June 2016 (before the first trade)
    vol = {}
    for part in range(0, len(members), 60):
        q = dict(symbols=",".join(members.Symbol[part:part + 60]), timeframe="1Day", start="2016-01-01", end="2016-06-30", limit=10000, feed="sip", asof="2016-07-01")
        while True:
            j = get(ALPACA, params=q, headers=KEYS).json()
            for sym, bars in j["bars"].items():
                vol[sym] = vol.get(sym, 0) + sum(b["c"] * b["v"] for b in bars)
            if not j.get("next_page_token"):
                break
            q["page_token"] = j["next_page_token"]
    print("no daily prices:", sorted(set(members.Symbol) - set(vol)), flush=True)
    members["vol"] = members.Symbol.map(vol).fillna(0)
    members["rank"] = members.groupby("Sector").vol.rank(ascending=False)
    members = members[members["rank"] <= 15].sort_values("rank")
    print(len(members), "stocks", flush=True)

    def one(row):
        path = out / "stk" / f"{row.Symbol}.npz"
        if path.exists():
            return
        bars, q = [], dict(symbols=row.Symbol, timeframe="30Min", start="2016-01-01", end="2025-12-31T23:59:59Z", limit=10000,
                           adjustment="all", feed="sip", asof="2016-07-01")
        if row.Symbol == "LMT":              # the July 2016 name lookup stops in August 2016; today's lookup has it all
            del q["asof"]
        while True:
            with LOCK:                       # the free plan allows 200 requests a minute
                time.sleep(0.305)
            j = get(ALPACA, params=q, headers=KEYS).json()
            bars += (j.get("bars") or {}).get(row.Symbol, [])
            if not j.get("next_page_token"):
                break
            q["page_token"] = j["next_page_token"]
        if not bars:
            print("NO PRICES", row.Symbol, row.Name, flush=True)
            return
        d = pd.DataFrame(bars)
        ts = pd.to_datetime(d.t)
        ny = ts.dt.tz_convert("America/New_York")
        k = ((ny.dt.hour * 60 + ny.dt.minute).between(570, 930)).to_numpy()       # 9:30 to 16:00
        t = (ts.dt.tz_localize(None).to_numpy().astype("datetime64[m]").astype(np.int64))[k]
        if len(t):
            save(path, dict(group="Stocks: " + row.Sector, name=row.Symbol, company=row.Name), t, *(d[x].to_numpy(float)[k] for x in "ohlc"))

    for i, _ in enumerate(pool.map(one, list(members.itertuples()))):
        if i % 10 == 9:
            print(i + 1, "stocks", flush=True)


def coins(out, pool):
    x, mark, names = "", "", []
    while True:
        x = CD.get(f"{CD.BASE}?delimiter=/&prefix=data/spot/monthly/klines/&marker={mark}").decode()
        got = re.findall(r"<Prefix>data/spot/monthly/klines/([^/<]+)/</Prefix>", x)
        names += got
        if "<IsTruncated>true" not in x:
            break
        mark = f"data/spot/monthly/klines/{got[-1]}/"
    cand = [n[:-4] for n in names if n.endswith("USDT") and n[:-4] not in OLD_COINS | NOT_COINS and not re.search(r"(UP|DOWN|BULL|BEAR)$", n[:-4])]

    def volume(coin):
        tot, days = 0.0, 0
        for m in range(7, 13):
            url = f"{CD.BASE}/data/spot/monthly/klines/{coin}USDT/1d/{coin}USDT-1d-2020-{m:02d}.zip"
            r = S.get(url, timeout=60)
            if r.status_code != 200:
                return coin, 0.0, 0
            d = pd.read_csv(io.BytesIO(r.content), header=None, compression="zip")
            tot, days = tot + d[7].sum(), days + len(d)
        return coin, tot, days

    rank = sorted((v for v in pool.map(volume, cand) if v[2] == 184), key=lambda v: -v[1])
    print("volume rank:", [(c, round(v / 1e9, 2)) for c, v, _ in rank[:14]], flush=True)
    for coin in [c for c, _, _ in rank[:10]]:
        parts = list(pool.map(lambda ym: CD.month(coin, ym), CD.months(coin)))
        t, first = np.unique(np.concatenate([p[0] for p in parts]), return_index=True)
        px = np.concatenate([p[1] for p in parts])[first]
        save(out / "coin" / f"{coin}.npz", dict(group="Newer coins", name=coin), t, *(px[:, k] for k in range(4)))
        print(coin, len(parts), "months", L_ts(t[0]), L_ts(t[-1]), flush=True)


def L_ts(m):
    return pd.Timestamp(int(m), unit="m")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--part", required=True, choices=["cfd", "stocks", "coins"])
    a = ap.parse_args()
    for d in ("cfd", "stk", "coin"):
        (a.out / d).mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(8 if a.part == "stocks" else 16) as pool:
        dict(cfd=cfd, stocks=stocks, coins=coins)[a.part](a.out, pool)


if __name__ == "__main__":
    main()
