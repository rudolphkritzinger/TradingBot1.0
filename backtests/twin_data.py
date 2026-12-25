"""Prices of things that should be worth the same, for search round 22. Nothing from 2026 is asked for.

Plain English: digital dollars, coins that stand for Bitcoin, ETH or gold, the coin-paid futures of Binance with their fees, and US companies with two kinds of shares.

Usage:  python backtests/twin_data.py --out /tmp/twins        (needs access to Binance's public archive and to Alpaca's prices)
"""
import argparse
import concurrent.futures as cf
import json
import re
import urllib.request
from pathlib import Path

import pandas as pd

import perp_data as P

DOLLARS = "USDC BUSD TUSD PAX USDP DAI FDUSD UST USDS SUSD USD1 USDE XUSD".split()       # everything Binance listed as one dollar, dead ones too
WRAPPED = ["WBTCBTC", "BETHETH", "WBETHETH", "PAXGUSDT"]
SHARES = """GOOG GOOGL|FOX FOXA|NWS NWSA|DISCA DISCK|LBTYA LBTYK|LBRDA LBRDK|UA UAA|HEI HEI.A|LEN LEN.B|BF.A BF.B|Z ZG|VIA VIAB|LSXMA LSXMK|FWONA FWONK|CENT CENTA|GEF GEF.B|CWEN CWEN.A|RDS.A RDS.B|BHP BBL|UN UL|CCL CUK|
RUSHA RUSHB|BRK.A BRK.B|LILA LILAK|PBR PBR.A|LGF.A LGF.B|VALE VALE.P|BATRA BATRK|EBR EBR.B|LLYVA LLYVK|UHAL UHAL.B|PARA PARAA|MKC MKC.V|AKO.A AKO.B|CRD.A CRD.B|MOG.A MOG.B""".replace("\n", "").split("|")
COLS = "t open high low close volume end money".split()


def stamp(t):
    return pd.to_datetime(t.where(t < 1e14, t / 1000), unit="ms")                # from 2025 the spot files count in millionths of a second


def coin(sym):
    k = P.files(f"data/spot/monthly/klines/{sym}/1h/")
    if not k:
        return sym, None
    d = pd.concat([P.table(x, COLS) for x in k])
    d["t"] = stamp(d.t)
    return sym, d.drop_duplicates("t").set_index("t")[["close", "low", "money"]]


def paid_in_coin(sym):
    """Closing prices, and the fee of each day. Binance's fee files start in July 2022, so earlier fees are worked out from the five-minute gap to the coin's price with Binance's own formula."""
    root = "data/futures/cm/monthly"
    k, g, f = (P.files(f"{root}/{x}/") for x in (f"klines/{sym}/1d", f"premiumIndexKlines/{sym}/5m", f"fundingRate/{sym}"))
    g = [x for x in g if x[-11:-4] <= "2022-12"]                         # later fees are all in the files
    if not k or not (f or g):
        return sym, None, None, None, None
    d = pd.concat([P.table(x, COLS) for x in k])
    d["t"] = stamp(d.t)
    made = real = None
    if g:
        g = pd.concat([P.table(x, COLS) for x in g]).drop_duplicates("t")
        g["t"] = stamp(g.t)
        g["block"] = g.t.dt.floor("8h")
        g["w"] = (g.t - g.block).dt.total_seconds() + 300
        m = (g.close * g.w).groupby(g.block).sum() / g.w.groupby(g.block).sum()          # later minutes count more, as at Binance
        fee = (m + (.0001 - m).clip(-.0005, .0005)).clip(-.02, .02)          # Binance also caps a single fee; the cap differs by coin
        made = fee.groupby(fee.index.normalize()).sum()
    if f:
        f = pd.concat([P.table(x, ["t", "hours", "rate"]) for x in f])
        f["t"] = (pd.to_datetime(f.t, unit="ms") - pd.Timedelta(seconds=60)).dt.floor("D")
        real = f.groupby("t").rate.sum()[pd.Timestamp("2022-07-01"):]
    d = d.drop_duplicates("t").set_index("t")
    return sym, d.close, made, real, d.volume * (100 if sym == "BTCUSD_PERP" else 10)      # one contract is $100 for Bitcoin and $10 for the others


def stocks(names, adjust):
    out, page = {}, ""
    while True:
        u = f"https://data.alpaca.markets/v2/stocks/bars?symbols={','.join(names)}&timeframe=1Day&start=2016-01-01&end=2025-12-31&limit=10000&feed=sip&adjustment={adjust}&asof=-" + (f"&page_token={page}" if page else "")
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"APCA-API-KEY-ID": "x", "APCA-API-SECRET-KEY": "x"})))
        for s, b in d["bars"].items():
            out.setdefault(s, []).extend((x["t"][:10], x["c"], x["c"] * x["v"]) for x in b)
        page = d.get("next_page_token")
        if not page:
            break
    return {s: pd.DataFrame(b, columns=["t", "close", "money"]).assign(t=lambda z: pd.to_datetime(z.t)).drop_duplicates("t").set_index("t") for s, b in out.items()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--part", choices=["coins", "futures", "shares"], help="only this part; the futures take a few minutes")
    a = ap.parse_args()
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    if a.part in (None, "coins"):
        with cf.ThreadPoolExecutor(12) as pool:
            got = {s: d for s, d in pool.map(coin, [f"{x}USDT" for x in DOLLARS] + WRAPPED) if d is not None}
        pd.to_pickle(got, out / "coins.pkl")
        print({s: (str(d.index[0])[:10], str(d.index[-1])[:10]) for s, d in got.items()})
    if a.part in (None, "futures"):
        syms = [p.split("/")[-2] for p in P.listing("data/futures/cm/monthly/klines/")]
        with cf.ThreadPoolExecutor(50) as pool:
            cm = [x for x in pool.map(paid_in_coin, [s for s in syms if re.fullmatch(r"[A-Z0-9]+USD_PERP", s)]) if x[1] is not None]
        pd.DataFrame({x[0][:-5] + "T": x[1] for x in cm}).sort_index().to_pickle(out / "cm_close.pkl")
        pd.DataFrame({x[0][:-5] + "T": x[4] for x in cm}).sort_index().to_pickle(out / "cm_money.pkl")
        made, real = (pd.DataFrame({x[0][:-5] + "T": x[i] for x in cm if x[i] is not None}).sort_index() for i in (2, 3))
        both = pd.DataFrame(dict(made=made["2022-07-01":].stack(), real=real[:"2022-12-31"].stack())).dropna()
        print("fees worked out against real ones, July to December 2022: move together %.3f, middle miss %.6f, average difference %.6f a day" % (both.corr().iloc[0, 1], (both.made - both.real).abs().median(), (both.made - both.real).mean()))
        print("largest misses", (both.made - both.real).abs().nlargest(5).to_dict())
        real.combine_first(made).to_pickle(out / "cm_fee.pkl")
        print(len(cm), "coin-paid futures")
    if a.part in (None, "shares"):
        names = sorted({s for p in SHARES for s in p.split()})
        day = {}
        for i in range(0, len(names), 20):
            day.update(stocks(names[i:i + 20], "all"))
        pd.DataFrame({s: d.close for s, d in day.items()}).sort_index().to_pickle(out / "shares.pkl")
        pd.DataFrame({s: d.money for s, d in day.items()}).sort_index().to_pickle(out / "shares_money.pkl")
        print(len(day), "of", len(names), "kinds of shares; missing", sorted(set(names) - set(day)))
