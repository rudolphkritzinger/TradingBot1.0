"""Turn Alpaca's raw bars into one clean price history per company.

- A ticker that stops for more than 45 days and comes back is treated as a new company (tickers get reused).
- Renames are joined: from Alpaca's rename list, or, where that list is thin (before 2020), when an old ticker stops
  and exactly one new ticker starts on the next trading day at nearly the same price and volume.
- Splits, stock dividends and cash dividends are added back, so a return is what a holder would have earned.
- ETFs, funds, warrants, units, rights and preferred shares are left out.
"""
import re
import numpy as np
import pandas as pd

NOT_STOCK = re.compile(r"\b(ETF|ETNs?|ETP|fund|funds|warrants?|rights?|units?|preferred|preference|notes?|debentures?|"
                       r"ishares|proshares|direxion|spdr|velocityshares|microsectors|graniteshares|index|ultrapro|ultrashort|"
                       r"leveraged|2x|3x|-1x|1\.5x|grayscale|bitcoin trust|acquisition corp.*(unit|warrant))\b", re.I)


# Funds and exchange-traded notes that no longer have a name in Alpaca's list (found by reading the 1,511 unnamed tickers).
DEAD_FUNDS = set("""DGAZ UGAZ DSLV DGLD DWTI UWTI TVIX VIIX XIV ZIV JJN RSX THCX POTX KRMA FNGA BSCM BSCN BSCO BSJM AMJ ARKB
BTF BTFX AQNU FIHD KMF NTG CEM BXMX JPS""".split())


# Overnight falls that were spin-offs, splits or cash pay-outs, not losses. Read by hand from the 36 big falls on ordinary
# turnover; the others were real crashes (Hertz, Geron, Amarin...) and stay in as losses.
PAYOUTS = {("UHAL", "2022-11-10"), ("IAC", "2020-07-01"), ("IX", "2025-02-28"), ("GRUB", "2021-06-15"), ("SITC", "2024-10-01"),
           ("PNK", "2016-04-29"), ("BHVN", "2022-10-04"), ("MTW", "2016-03-04"), ("CBD", "2021-03-08"), ("CBD", "2023-08-29"),
           ("EQC", "2024-12-09"), ("SMTA", "2019-10-24"), ("LIAN", "2024-03-15"), ("SIGM", "2018-08-15")}
# Ticker handed to another company without a break in trading.
REUSED = {("GOLD", "2019-01-02")}


def load(folder):
    b = pd.read_parquet(f"{folder}/bars")
    b = b[(b.volume > 0) & ~b.ticker.str.contains(r"\.(?:WS|WI|W|U|R|P)")]      # no warrants, when-issued, units, preferreds
    b = b.drop_duplicates(["ticker", "date"]).sort_values(["ticker", "date"], ignore_index=True)
    return b


def actions(folder, kind):
    return pd.read_parquet(f"{folder}/actions_{kind}.parquet")


def segments(b):
    new = b.ticker.ne(b.ticker.shift()) | (b.date.diff().dt.days > 45)
    for t, d in REUSED:
        new |= (b.ticker == t) & (b.date == d)
    b["seg"] = new.cumsum() - 1
    g = b.groupby("seg")
    s = pd.DataFrame({"ticker": g.ticker.first(), "a": g.date.first(), "z": g.date.last(), "n": g.size(),
                      "first_open": g.open.first(), "last_close": g.close.last()})
    dv = b.close * b.volume
    s["dv_start"] = dv.groupby(b.seg).apply(lambda x: x.iloc[:20].median())
    s["dv_end"] = dv.groupby(b.seg).apply(lambda x: x.iloc[-20:].median())
    return s


def link(s, names, days):
    """Return a company id for each segment, following renames."""
    nxt = {}
    pos = {d: i for i, d in enumerate(days)}
    s["ai"], s["zi"] = s.a.map(pos), s.z.map(pos)
    starts = s[s.ai > 0]
    by_ticker = {t: g for t, g in starts.groupby("ticker")}
    ends = {t: g for t, g in s.groupby("ticker")}
    used = set()
    for r in names.itertuples():
        if r.old_symbol == r.new_symbol or r.old_symbol not in ends or r.new_symbol not in by_ticker:
            continue
        d = pd.Timestamp(r.process_date)
        o = ends[r.old_symbol]; o = o[(o.z - d).abs().dt.days <= 12]
        n = by_ticker[r.new_symbol]; n = n[(n.a - d).abs().dt.days <= 12]
        if len(o) == 1 and len(n) == 1 and n.index[0] not in used and 0 < n.ai.iloc[0] - o.zi.iloc[0] <= 8:
            nxt[o.index[0]] = n.index[0]; used.add(n.index[0])
    listed = len(nxt)
    big_new = starts[(starts.dv_start > 1e6) & ~starts.index.isin(used)]
    by_day = {k: g for k, g in big_new.groupby("ai")}
    for i, r in s[(s.dv_end > 1e6) & ~s.index.isin(nxt)].iterrows():
        c = by_day.get(r.zi + 1)
        if c is None:
            continue
        c = c[~c.index.isin(used) & ((c.first_open / r.last_close - 1).abs() < 0.05)
              & (c.dv_start / r.dv_end).between(0.33, 3)]
        if len(c) == 1:
            nxt[i] = c.index[0]; used.add(c.index[0])
    print(f"renames joined: {listed} from Alpaca's list, {len(nxt) - listed} by price and volume")
    root = {}
    for i in s.sort_values("a").index:
        root.setdefault(i, i)
        if i in nxt:
            root[nxt[i]] = root[i]
    return s.index.map(root)


def growth_factors(b, folder):
    """Shares-and-cash multiplier for each bar's overnight step (1.0 on normal days)."""
    f = np.ones(len(b))
    key = pd.MultiIndex.from_arrays([b.ticker, b.date])
    prev = b.close.shift().where(b.company.eq(b.company.shift()))

    def rows(df, col="symbol"):
        d = df.dropna(subset=[col, "ex_date"]).copy()
        i = key.get_indexer(pd.MultiIndex.from_arrays([d[col], pd.to_datetime(d.ex_date)]))
        return d[i >= 0], i[i >= 0]

    for kind in ("forward_split", "reverse_split"):
        d, i = rows(actions(folder, kind).drop_duplicates(["symbol", "ex_date"]))
        f[i] *= (d.new_rate.astype(float) / d.old_rate.astype(float)).values
    # a reverse split often comes with a new ticker, or is dated a few days off: look for the matching price step nearby
    d = actions(folder, "reverse_split").dropna(subset=["symbol", "ex_date"])
    where = {(t, dt): n for n, (t, dt) in enumerate(zip(b.ticker.values, b.date.values))}
    gap0 = (b.open / prev).values
    nearby = 0
    for r in d.itertuples():
        k = float(r.old_rate) / float(r.new_rate)
        if k < 2:
            continue
        for t in {r.symbol, getattr(r, "new_symbol", None)} - {None}:
            for off in range(-4, 5):
                n = where.get((t, np.datetime64(pd.Timestamp(r.ex_date) + pd.Timedelta(days=off))))
                if n is not None and f[n] == 1 and gap0[n] > 1.8 and abs(np.log(gap0[n] / k)) < np.log(1.6):
                    f[n] = 1 / k; nearby += 1
    d, i = rows(actions(folder, "stock_dividend").drop_duplicates(["symbol", "ex_date"]))
    r = d.rate.astype(float).values
    f[i] *= np.where((r > 1) & (r < 20), r, 1.0)
    # Split records are sometimes wrong or missing. Compare each with the actual overnight price step.
    gap = (b.open / prev).values
    money = b.close * b.volume
    usual = money.groupby(b.company).transform(lambda x: x.rolling(20, min_periods=5).median().shift()).values
    with np.errstate(divide="ignore", invalid="ignore"):
        wrong = (f != 1) & (np.abs(np.log(gap * f)) > np.log(2.5)) & (np.abs(np.log(gap * f)) > np.abs(np.log(gap)))
        f[wrong] = 1.0
        # opens 3x+ higher on ordinary turnover: an unrecorded reverse split. Falls are only repaired from the list above.
        unrecorded = (gap * f > 3) & (money.values < 5 * usual)
        unrecorded |= np.array([k in PAYOUTS for k in zip(b.ticker, b.date.dt.strftime("%Y-%m-%d"))])
        # an opening price 6x+ the last close is also treated as a reverse split or merger swap (cannot be bought anyway)
        unrecorded |= gap * f > 6
        f[unrecorded] = 1 / gap[unrecorded]
    b.attrs["repairs"] = b.loc[unrecorded, ["ticker", "date", "close"]].assign(gap=gap[unrecorded], turnover=money[unrecorded] / usual[unrecorded])
    print(f"splits: {nearby} matched to a nearby date or new ticker, {int(wrong.sum())} wrong records ignored, {int(unrecorded.sum())} unrecorded splits repaired")
    split = f.copy()
    d, i = rows(actions(folder, "cash_dividend").drop_duplicates(["symbol", "ex_date", "rate"]))
    cash = np.zeros(len(b)); np.add.at(cash, i, d.rate.astype(float).values)
    share = (cash / b.close.values)
    f *= 1 + np.where(share < 1.0, share, 0.0)
    return f, split, prev


def build(folder):
    b = load(folder)
    days = np.sort(b.date.unique())
    s = segments(b)
    s["company"] = link(s, actions(folder, "name_change"), days)
    b["company"] = b.seg.map(s.company)
    b = b.sort_values(["company", "date"], ignore_index=True).drop_duplicates(["company", "date"], keep="last", ignore_index=True)
    b["step"], b["split"], _ = growth_factors(b, folder)
    # adj = price of one share held since the start, dividends reinvested; sadj = splits only (for chart shape and ADR)
    b["cum"] = b.groupby("company").step.cumprod()
    b["scum"] = b.groupby("company").split.cumprod()
    assets = pd.read_parquet(f"{folder}/assets.parquet").drop_duplicates("symbol", keep="last").set_index("symbol")["name"]
    last = b.groupby("company").ticker.last()
    info = pd.DataFrame({"ticker": last, "tickers": s.groupby("company").ticker.apply(lambda x: " ".join(dict.fromkeys(x))),
                         "a": s.groupby("company").a.min(), "z": s.groupby("company").z.max()})
    info["name"] = info.ticker.map(assets).fillna("")
    return b, info, days
