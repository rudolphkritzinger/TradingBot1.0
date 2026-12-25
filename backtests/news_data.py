"""Daily prices of US companies with their news days, for search round 18. Nothing from 2026 is kept.

Plain English: joins three things per company, dead companies included: daily prices, the days on which its own bosses' share purchases became public, and the days on which its results became public.
Every news day is the moment the US regulator (SEC) received the filing, so nothing is known too early.

Sources: prices from /mnt/project-files/stock-data/alpaca (unpacked into --raw); news from Hugging Face, ZipLime/insider-trading (folder data/pit, saved as pit_YEAR_PART.parquet, revision 56fc3c1d)
and ZipLime/earnings-calendar (data/announcements, saved as ann.parquet, revision dbd80c6b); IWM from Alpaca.
Usage:  python backtests/news_data.py --raw /tmp/stk/raw --news /tmp/news --out /tmp/news/panel
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "stock_picker"))
import panel  # noqa: E402
from picker_test1 import is_stock  # noqa: E402
from stock_data import BAD_OPEN, LAST_LOSS, NOT_REAL  # noqa: E402

END, LEAST_MONEY, LEAST_PRICE = "2025-12-31", 2e6, 5.0


def fund(symbol):
    u = f"https://data.alpaca.markets/v2/stocks/bars?symbols={symbol}&timeframe=1Day&start=2016-01-01&end={END}&limit=10000&feed=sip&adjustment=all"
    b = json.loads(subprocess.run(["curl", "-sf", "-m", "60", u], capture_output=True, text=True, check=True).stdout)["bars"][symbol]
    s = pd.Series({pd.Timestamp(x["t"][:10]): x["c"] for x in b})
    return s[s.index <= END]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("raw", "news", "out"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    b, info, _ = panel.build(str(a.raw))
    b = b[b.date <= END]
    b = b[b.company.isin({c for c, t, n in zip(info.index, info.ticker, info.name) if is_stock(t, n)})].copy()
    prev = b.close.shift().where(b.company.eq(b.company.shift()))
    odd = b.date.isin(pd.to_datetime(BAD_OPEN))
    b.loc[odd, "open"] = b.close[odd]
    spin = pd.read_parquet(a.raw / "actions_spin_off.parquet").dropna(subset=["source_symbol", "ex_date"])
    spun = {(x, str(d)[:10]) for x, d in zip(spin.source_symbol, spin.ex_date)} | NOT_REAL
    hit = np.array([k in spun for k in zip(b.ticker, b.date.dt.strftime("%Y-%m-%d"))]) & prev.notna().to_numpy()
    b.loc[hit, "step"] = (prev / b.open)[hit]                        # a spin-off is not a loss: the night move is set to zero
    b["cum"] = b.groupby("company").step.cumprod()
    b["money"] = b.close * b.volume
    days = pd.DatetimeIndex(np.sort(b.date.unique()))
    W = {k: b.pivot(index="date", columns="company", values=k).reindex(days) for k in ("open", "high", "low", "close", "money", "cum")}
    med = W["money"].rolling(60, min_periods=40).median()
    keep = ((med >= LEAST_MONEY) & (W["close"] >= LEAST_PRICE)).any()
    keep = keep.index[keep]
    print(len(keep), "companies,", len(days), "days")
    cum = W["cum"][keep]
    for k in ("open", "high", "low", "close"):
        x = (W[k][keep] * cum)
        if k == "close":
            for c in keep[info.loc[keep].ticker.isin(list(LAST_LOSS))]:
                i = days.get_loc(x[c].last_valid_index()) + 1        # banks that never opened again: a holder lost almost everything
                if i < len(days):
                    for z in ("open", "high", "low"):
                        W[z].iloc[i, W[z].columns.get_loc(c)] = np.nan
                    x.iloc[i, x.columns.get_loc(c)] = x[c].iloc[i - 1] * (1 + LAST_LOSS[info.ticker[c]])
        x.astype("float32").to_pickle(a.out / f"{k}.pkl")
    med[keep].astype("float32").to_pickle(a.out / "money.pkl")
    W["close"][keep].astype("float32").to_pickle(a.out / "price.pkl")          # the price really paid that day
    F = pd.DataFrame({"IWM": fund("IWM"), "SPY": fund("SPY"), "QQQ": fund("QQQ")}).reindex(days)
    F.to_pickle(a.out / "funds.pkl")
    # which company carried a ticker on a day: first the last trading day on or before it
    look = b.loc[b.company.isin(keep), ["date", "ticker", "company", "close"]].sort_values("date").rename(columns={"date": "seen", "close": "was"})
    look.groupby(["company", "ticker"]).seen.agg(["min", "max"]).reset_index().to_pickle(a.out / "names.pkl")      # for company_data.py
    pd.DataFrame({"first": b.groupby("company").date.min(), "last": b.groupby("company").date.max(), "name": info.name.reindex(b.company.unique())}).loc[keep].to_pickle(a.out / "life.pkl")

    def owner(e, on):
        e = e.dropna(subset=["ticker", on]).copy()
        e["ticker"] = e.ticker.str.upper().str.replace("-", ".").str.replace("/", ".")
        e["seen"] = pd.to_datetime(e[on]).astype(look.seen.dtype)
        return pd.merge_asof(e.sort_values("seen"), look, on="seen", by="ticker", tolerance=pd.Timedelta(days=7)).dropna(subset=["company"])

    use = ["operation", "amendment_status", "event_date", "knowledge_date", "ticker", "insider_cik", "primary_role", "is_director", "is_officer", "transaction_code", "is_derivative", "price", "transaction_value", "is_10b5_1", "disclosure_lag_days"]
    p = pd.concat([pd.read_parquet(f, columns=use, filters=[("transaction_code", "==", "P")]) for f in sorted(a.news.glob("pit_*.parquet"))])
    p = p[(p.operation == "UPSERT") & (p.amendment_status == "original") & ~p.is_derivative & (p.is_director | p.is_officer) & (p.is_10b5_1 != True) & (p.transaction_value > 0) & p.disclosure_lag_days.between(0, 10)]  # noqa: E712
    p["day"] = p.knowledge_date.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    n = len(p)
    p = owner(p[p.day <= END], "event_date")
    p = p[(p.price / p.was).between(.85, 1.15)]                      # bought at the market price, not in a private deal
    p.groupby(["company", "day", "insider_cik", "primary_role"], as_index=False).transaction_value.sum().to_pickle(a.out / "bosses.pkl")
    print(f"purchases by bosses: {n} rows, {len(p)} on listed companies at the market price")
    r = pd.read_parquet(a.news / "ann.parquet", columns=["ticker", "ticker_confidence", "announced_date_et", "first_tradeable_session", "session", "accession_number"])
    r = r[(pd.to_datetime(r.first_tradeable_session) <= END) & (pd.to_datetime(r.first_tradeable_session) >= "2015-01-01")]
    r["day"] = pd.to_datetime(r.first_tradeable_session)
    # 2015 has no prices here: those releases are tied to the company that carries the ticker in the first week of 2016
    early = r.day < days[0]
    r["for_name"] = r.day.where(~early, days[0] + pd.Timedelta(days=5))
    r = owner(r, "for_name").sort_values(["company", "day"])
    r = r.drop_duplicates(["company", "day"])
    gap = r.day.diff().dt.days.where(r.company.eq(r.company.shift()))
    r = r[~(gap < 30)]                                               # an early hint followed by the full report counts once, on the first day
    r[["company", "day", "session"]].to_pickle(a.out / "results.pkl")
    print("results days:", len(r))
