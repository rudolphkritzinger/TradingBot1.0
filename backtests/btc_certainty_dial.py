"""When is it safe to turn the BTC trend bot's risk up? 20 "certainty" signals used as a bet-size dial.

Plan (committed before the run): results/plans/2026-12-25_BTC_Certainty_Dial_plan.md

Plain English: the bot's trades stay exactly the same; only the bet size changes. Each signal is known before the trade starts.
In its best third the bet is 1.5x, in its worst third 0.5x. The dial must beat a flat bet of the same average size on Bitcoin,
then again on 16 other coins with nothing re-tuned. 2026 prices are never used.

Run:    pip install numpy pandas numba
        python backtests/coin_data.py --out /tmp/coins --coins BTC,ETH,EOS,XRP,TRX,ADA,ETC,NEO,BNB,LTC,QTUM,IOTA,XLM,ICX,ONT,VET,LINK
        python backtests/btc_certainty_dial.py --data /folder/with/BTCUSDm_M1_csv --coins /tmp/coins
Writes: results/2026-12-25_BTC_Certainty_Dial.json (every number); prints the same.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit, prange

import btc_risk_limits_sweep as W
import btc_risk_profiles as P
import coins_trend_v1 as X
import niche_ideas_v1 as N
import niche_lib as L

OUT = P.ROOT / "results/2026-12-25_BTC_Certainty_Dial.json"
COINS = ["ETH", "EOS", "XRP", "TRX", "ADA", "ETC", "NEO", "BNB", "LTC", "QTUM", "IOTA", "XLM", "ICX", "ONT", "VET", "LINK"]
SHIFTS, SEED = 5000, 7
D = 6                                          # 4-hour bars in a day
HARD, SOFT = (0.5, 1.0, 1.5), (0.75, 1.0, 1.25)
WEATHER = ["wildness", "wildness_rising", "box_width", "straightness", "unsteady_range", "above_200bar", "move_30d", "above_200day",
           "near_year_high", "volume", "last_bar_size", "coins_agree", "partner_agrees", "coins_together", "weekend", "side"]
OWN = ["last10_total", "drop_from_peak", "losing_streak", "days_since_trade"]
SIGNALS = WEATHER + OWN
TWO_WAY = {"weekend", "side"}
SIDED = {"above_200bar", "move_30d", "above_200day", "near_year_high", "coins_agree", "partner_agrees"}
HALF = L.to_min("2022-01-01")
r2 = lambda x, d=3: None if x is None else round(float(x), d)  # noqa: E731


# ---------------------------------------------------------------- signals
def bars(m, vol=None):
    B = N.h4_bars(m)
    df = pd.DataFrame(dict(o=B["O"], h=B["H"], l=B["L"], c=B["C"]), index=B["T"])
    if vol is not None:
        df["v"] = vol.reindex(df.index)
    return df


def h4_volume(folder, coin):
    """Volume per 4-hour bar, up to the end of 2025."""
    z = np.load(Path(folder) / f"{coin}.npz")
    k = z["t"] < L.to_min(L.HOLDOUT)
    return pd.Series(z["v"][k]).groupby(z["t"][k] // 240 * 240).sum()


def weather(df, partner, breadth, together):
    """Every market signal at each bar, unsided, using that bar's close. The caller shifts it by one bar."""
    c, pc = df.c, df.c.shift(1)
    tr = pd.concat([df.h - df.l, (df.h - pc).abs(), (df.l - pc).abs()], axis=1).max(axis=1)
    atr = tr.rolling(20).mean()
    trp = tr / c * 100
    s = pd.DataFrame(index=df.index)
    s["wildness"] = trp.rolling(14 * D).mean()
    s["wildness_rising"] = trp.rolling(5 * D).mean() / trp.rolling(30 * D).mean()
    s["box_width"] = (df.h.rolling(20).max() - df.l.rolling(20).min()) / atr
    s["straightness"] = (c - c.shift(30 * D)).abs() / c.diff().abs().rolling(30 * D).sum()
    s["unsteady_range"] = trp.rolling(30 * D).std() / trp.rolling(30 * D).mean()
    s["above_200bar"] = (c - c.rolling(200).mean()) / atr
    s["move_30d"] = c / c.shift(30 * D) - 1
    s["above_200day"] = c / c.rolling(200 * D, min_periods=60 * D).mean() - 1
    s["near_year_high"] = c / df.h.rolling(365 * D, min_periods=60 * D).max() - 1
    s["volume"] = df.v.rolling(D).mean() / df.v.rolling(30 * D).mean()
    s["last_bar_size"] = tr / atr
    s["coins_agree"] = breadth.reindex(df.index)
    s["partner_agrees"] = partner.reindex(df.index)
    s["coins_together"] = together.reindex(df.index)
    return s


def market_wide(closes):
    """Share of coins above their own 200-bar average (-1 to 1), and how closely their 4-hour moves go together."""
    sma = closes.rolling(200).mean()
    up = np.sign(closes - sma).where(sma.notna())
    breadth = up.mean(axis=1)
    ret = np.log(closes).diff()
    z = ret / ret.rolling(30 * D).std()
    n = z.notna().sum(axis=1)
    avg = z.mean(axis=1)
    together = (avg.pow(2).rolling(30 * D).mean() * n - 1) / (n - 1)      # average pairwise correlation
    return breadth, together.where(n >= 4)


def rank_past(x, window, least):
    """Where today's value stands in its own past, 0 to 1. The value itself is included, nothing later is."""
    return x.rolling(window, min_periods=least).rank(pct=True)


def own_results(t, window=100, least=20):
    """Signals from the bot's own closed trades. One position at a time, so all earlier trades are closed."""
    r = t.r
    eq = r.cumsum()
    streak, run = [], 0
    for x in r:
        streak.append(run)
        run = run + 1 if x < 0 else 0
    o = pd.DataFrame(dict(
        last10_total=r.rolling(10).sum().shift(1),
        drop_from_peak=(eq.cummax().clip(lower=0) - eq).shift(1),
        losing_streak=np.array(streak, float),
        days_since_trade=(t.t - t.t_exit.shift(1)) / 1440))
    return o.rolling(window, min_periods=least).rank(pct=True)


def trade_ranks(tr, sig, days=365):
    """Rank (0 to 1) of every signal for every trade. sig: weather table, already shifted to 'known at the bar's open'."""
    t = tr.copy()
    w, least = days * D, 60 * D
    out = pd.DataFrame(index=t.index)
    side = t.side.to_numpy()
    for k in WEATHER[:14]:
        up = rank_past(sig[k], w, least).reindex(t.t).to_numpy()
        if k in SIDED:
            dn = rank_past(-sig[k], w, least).reindex(t.t).to_numpy()
            up = np.where(side > 0, up, dn)
        out[k] = up
    out["weekend"] = [float(L.min_to_ts(x).weekday() >= 5) for x in t.t]
    out["side"] = (side > 0).astype(float)
    own = own_results(t, max(20, round(100 * days / 365)))
    for k in OWN:
        out[k] = own[k].to_numpy()
    return out


def dial(q, sizes=HARD, two_way=False):
    """Bet size from the rank: worst third, middle, best third. Unknown = normal size."""
    if two_way:
        return np.where(q > .5, sizes[2], sizes[0])
    return np.where(np.isnan(q), sizes[1], np.where(q > 2 / 3, sizes[2], np.where(q <= 1 / 3, sizes[0], sizes[1])))


def score(w, r):
    """Average result divided by its spread. Scaling every bet by the same number changes nothing."""
    x = w * r
    return x.mean(axis=-1) / x.std(axis=-1)


def shifted(w, k):
    """w moved round by k places (k: array). Keeps the dial's own streaks, breaks its link with the results."""
    n = len(w)
    return w[(np.arange(n)[None, :] - k[:, None]) % n]


# ---------------------------------------------------------------- the account
@njit(cache=True, parallel=True)
def account_many(sims, seed, block, pt, pr, start, mod, gap, size_x, mult, horizon, risk, limit, cut_at, cut_to, top_to):
    """Random three-year accounts: same draws as btc_risk_profiles.many. mult: bet size per trade. cut_at: below-peak drop at which the
    bet becomes cut_to; top_to: bet when the closed balance is at a new peak. Returns final equity, worst drop, refused share."""
    n = len(start) - 1
    out = np.empty((sims, 3))
    for s in prange(sims):
        np.random.seed(seed * 1_000_003 + s)
        size = 700
        order = np.empty(size, np.int64)
        for j in range(0, size, block):
            i = np.random.randint(0, n)
            for q in range(min(block, size - j)):
                order[j + q] = (i + q) % n
        bal, peak, top_bal, worst, now, seen, refused = 1.0, 1.0, 1.0, 0.0, 0, 0, 0
        for k in range(size):
            i = order[k]
            t0 = now + gap[i]
            t0 += (mod[i] - t0) % 1440
            if t0 >= horizon:
                break
            a, b = start[i], start[i + 1]
            now = t0 + pt[b - 1]
            seen += 1
            down = 1 - bal / peak
            f = risk * mult[i] * (cut_to if down >= cut_at else (top_to if bal >= top_bal else 1.0))
            if f * size_x[i] > limit:
                refused += 1
                continue
            for q in range(a, b):
                eq = max(bal * (1 + f * pr[q]), 1e-9)
                peak = max(peak, eq)
                worst = max(worst, 1 - eq / peak)
            bal = max(bal * (1 + f * pr[b - 1]), 1e-9)
            top_bal = max(top_bal, bal)
        out[s, 0], out[s, 1], out[s, 2] = bal, worst, refused / max(seen, 1)
    return out


def compress(pt, pr, start):
    """Drop path points that can't change a peak or a worst drop: keep each new high, the lowest point after it, and the exit. Exact."""
    keep = []
    for a, b in zip(start[:-1], start[1:]):
        p = pr[a:b]
        rec = np.flatnonzero(np.r_[True, p[1:] > np.maximum.accumulate(p)[:-1]])
        lows = [x + int(np.argmin(p[x:y])) for x, y in zip(rec, np.r_[rec[1:], len(p)])]
        keep.append(a + np.unique(np.r_[rec, lows, len(p) - 1]))
    return pt[np.concatenate(keep)], pr[np.concatenate(keep)], np.r_[0, np.cumsum([len(x) for x in keep])].astype(np.int64)


class Account:
    def __init__(self, pt, pr, start, info):
        self.pt, self.start = pt, start
        entry, exit_ = np.array([x["entry"] for x in info]), np.array([x["exit"] for x in info])
        self.mod, self.gap = entry % P.DAY, np.r_[0, np.maximum(entry[1:] - exit_[:-1], 0)]
        self.size_x = 100 / np.array([x["stop_pct"] for x in info])
        self.n = len(info)
        self.edges = dict(backtest=pr, weak=P.shrink_winners(pr, start, P.EDGE_WEAK)[0])
        self.edges["weak_late"] = W.late_stops(self.edges["weak"], start)

    def run(self, edge, risk, mult=None, limit=1e6, cut=(2.0, 1.0), top=1.0):
        path = self.edges[edge] if isinstance(edge, str) else edge
        o = account_many(P.SIMS, P.SEED, P.BLOCK, self.pt, path, self.start, self.mod, self.gap, self.size_x,
                         np.ones(self.n) if mult is None else np.asarray(mult, float), int(P.YEARS * P.YEAR), risk / 100, limit,
                         cut[0], cut[1], top)
        yr = (o[:, 0] ** (1 / P.YEARS) - 1) * 100
        return dict(growth=r2(np.median(yr), 1), drop_p95=r2(np.percentile(o[:, 1], 95) * 100, 1), half_pct=r2((o[:, 1] >= .5).mean() * 100, 1),
                    lose_pct=r2((o[:, 0] < 1).mean() * 100, 1), refused_pct=r2(o[:, 2].mean() * 100, 1))

    def same_drop(self, target, **kw):
        """Scale the bet until the weak-edge bad-luck drop equals the target, then report growth."""
        lo, hi = .1, 20.0
        for _ in range(16):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self.run("weak", mid, **kw)["drop_p95"] < target else (lo, mid)
        return dict(base_risk=r2(lo, 2), weak=self.run("weak", lo, **kw), backtest=self.run("backtest", lo, **kw))

    def safe(self, risk, mult=None, limit=1e6, edges=None):
        """The four 'not broken' rules of the risk limits plan."""
        e = edges or self.edges
        w, late, b = (self.run(e[k], risk, mult, limit) for k in ("weak", "weak_late", "backtest"))
        why = [t for t, bad in (("grows under 10.3% a year", w["growth"] < W.MIN_GROWTH), ("halves in over 1 run in 4", w["half_pct"] > W.MAX_HALF),
                                ("bad-luck drop 75% or more", w["drop_p95"] >= W.MAX_DROP), ("loses with late stops", late["growth"] <= 0)) if bad]
        return dict(safe=not why, why=why, weak=w, weak_late=late, backtest=b)


# ---------------------------------------------------------------- main
def one_coin(folder, c, m=None):
    L.BTC_SWAP_MODE = "real_pct"
    m = m or X.load_coin(folder, c)
    t = pd.DataFrame(X.frozen(m, c))
    t["r"] = t.r + t.s_r                                      # swap-free account: no overnight fee
    return bars(m, h4_volume(folder, c)), t


def load(a):
    L.BTC_SWAP_MODE = "real_pct"
    ex = L.load_m1("BTC", Path(a.data) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    btc = L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    mk, df, tr = {}, {}, {}
    with cf.ProcessPoolExecutor(4) as pool:
        futures = {c: pool.submit(one_coin, a.coins, c, btc if c == "BTC" else None) for c in ["BTC"] + COINS}
        for c, f in futures.items():
            df[c], tr[c] = f.result()
    breadth, together = market_wide(pd.DataFrame({c: d.c for c, d in df.items()}).sort_index())
    trend = {c: (df[c].c / df[c].c.rolling(200).mean() - 1) for c in ("BTC", "ETH")}
    for c in df:
        mk[c] = weather(df[c], trend["BTC" if c == "ETH" else "ETH"], breadth, together).shift(1)     # known at the bar's open
    return btc, tr, mk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--coins", required=True)
    a = ap.parse_args()
    btc, tr, mk = load(a)
    t = tr["BTC"]
    assert len(t) == 427
    r = t.r.to_numpy()
    q = {c: trade_ranks(tr[c], mk[c]) for c in tr}
    doc = dict(trades=len(t), total_r=r2(r.sum(), 1), coin_trades=int(sum(len(tr[c]) for c in COINS)), shifts=SHIFTS)
    first = (t.t < HALF).to_numpy()
    rng = np.random.default_rng(SEED)
    frac = rng.uniform(.02, .98, SHIFTS)

    # ---- A, B, C: Bitcoin
    flat = {"all": score(np.ones(427), r), "h1": score(np.ones(first.sum()), r[first]), "h2": score(np.ones((~first).sum()), r[~first])}
    rows, luck_best = {}, np.full(SHIFTS, -9.0)
    k = np.maximum((frac * 427).astype(int), 5)
    for s in SIGNALS:
        both = {}
        for up in (True, False):
            z = q["BTC"][s].to_numpy()
            w = dial(z if up else 1 - z, two_way=s in TWO_WAY)
            sims = score(shifted(w, k), r)
            luck_best = np.maximum(luck_best, sims)
            both[up] = (score(w, r), w, sims)
        up = both[True][0] >= both[False][0]
        sc, w, sims = both[up]
        lo_, mid, hi_ = (r[w == x] for x in HARD)
        rows[s] = dict(certain_when="high" if up else "low", score=r2(sc, 4), gain_pct=r2((sc / flat["all"] - 1) * 100, 1),
                       certain=dict(n=len(hi_), avg_r=r2(hi_.mean()), pf=r2(L.pf_of(hi_), 2), total_r=r2(hi_.sum(), 1)),
                       middle=dict(n=len(mid), avg_r=r2(mid.mean()) if len(mid) else None),
                       uncertain=dict(n=len(lo_), avg_r=r2(lo_.mean()), pf=r2(L.pf_of(lo_), 2), total_r=r2(lo_.sum(), 1)),
                       beats_shifted=r2((sc > sims).mean() * 100, 1),
                       h1_better=bool(score(w[first], r[first]) > flat["h1"]), h2_better=bool(score(w[~first], r[~first]) > flat["h2"]),
                       h1_gap=r2(r[first & (w == 1.5)].mean() - r[first & (w == .5)].mean()),
                       h2_gap=r2(r[~first & (w == 1.5)].mean() - r[~first & (w == .5)].mean()))
        rows[s]["_w"], rows[s]["_up"] = w, up
    for s in SIGNALS:
        rows[s]["beats_best_of_20"] = r2((rows[s]["score"] > luck_best).mean() * 100, 1)
    doc["flat_score"] = r2(flat["all"], 4)
    doc["best_of_20_luck"] = dict(median_gain_pct=r2((np.median(luck_best) / flat["all"] - 1) * 100, 1),
                                  p95_gain_pct=r2((np.percentile(luck_best, 95) / flat["all"] - 1) * 100, 1))
    third = 427 / 3
    doc["smallest_gap_seen_80pct_r"] = r2(2.49 * r.std() * np.sqrt(2 / third), 2)       # one-sided 5%, 80% power, top against bottom third

    # ---- D: 16 coins, direction frozen. Each coin's R is divided by its own spread, so no coin dominates
    rc = {c: tr[c].r.to_numpy() / tr[c].r.std() for c in COINS}
    allr = np.concatenate([rc[c] for c in COINS])
    base = score(np.ones(len(allr)), allr)
    for s in SIGNALS:
        ws, better, sh = [], 0, []
        for c in COINS:
            z = q[c][s].to_numpy()
            w = dial(z if rows[s]["_up"] else 1 - z, two_way=s in TWO_WAY)
            ws.append(w)
            better += score(w, rc[c]) > score(np.ones(len(w)), rc[c])
            sh.append(shifted(w, (frac * len(w)).astype(int)).astype(np.float32) * rc[c].astype(np.float32))
        w = np.concatenate(ws)
        sh = np.concatenate(sh, axis=1)
        sims = sh.mean(axis=1) / sh.std(axis=1)
        sc = score(w, allr)
        raw = np.concatenate([tr[c].r.to_numpy() for c in COINS])
        rows[s]["coins"] = dict(gain_pct=r2((sc / base - 1) * 100, 1), beats_shifted=r2((sc > sims).mean() * 100, 1), coins_better=int(better),
                                certain_avg_r=r2(raw[w == 1.5].mean()), uncertain_avg_r=r2(raw[w == .5].mean()))

    # ---- E: neighbours
    qn = {d: trade_ranks(t, mk["BTC"], d) for d in (180, 730)}
    for s in SIGNALS:
        side = lambda z: z if rows[s]["_up"] else 1 - z  # noqa: E731
        tw = s in TWO_WAY
        rows[s]["neighbours_better"] = int(sum([
            score(dial(side(qn[180][s].to_numpy()), two_way=tw), r) > flat["all"], score(dial(side(qn[730][s].to_numpy()), two_way=tw), r) > flat["all"],
            score(dial(side(q["BTC"][s].to_numpy()), SOFT, tw), r) > flat["all"]]))

    # ---- F: account, at the same bad-luck drop as a flat 2%
    pt, pr, _, start, info = P.build_paths(btc)
    assert np.allclose(pr[start[1:] - 1], r, atol=.02) or abs(pr[start[1:] - 1].sum() - r.sum()) < 2, "trade lists differ"
    pt, pr, start = compress(pt, pr, start)
    acc = Account(pt, pr, start, info)
    ref = acc.run("weak", 2.0)
    old = json.loads(W.OUT.read_text())["rows"]
    doc["flat_2pct"] = dict(weak=ref, backtest=acc.run("backtest", 2.0))
    print("flat 2%:", doc["flat_2pct"], "| saved sweep:", [x for x in old if x.get("limit") == "off" and x.get("risk") == 2][:1])
    for s in SIGNALS:
        f = acc.same_drop(ref["drop_p95"], mult=rows[s]["_w"] / rows[s]["_w"].mean())
        x = rows[s]
        x["account"] = f
        x["checks"] = dict(A=x["beats_shifted"] >= 95, B=x["h1_better"] and x["h2_better"], C=x["beats_best_of_20"] >= 95,
                           D=x["coins"]["beats_shifted"] >= 95 and x["coins"]["coins_better"] >= 11, E=x["neighbours_better"] == 3,
                           F=f["weak"]["growth"] >= ref["growth"] + 1)
        ch = x["checks"]
        x["grade"] = "Certain" if all(ch.values()) else "Potential" if ch["A"] and ch["B"] and ch["D"] else "Drop"

    # ---- G: certainty score, and picking the signal blind each year
    good = [s for s in SIGNALS if rows[s]["checks"]["A"]]
    doc["certainty_score"] = dict(signals=good)
    if len(good) > 1:
        sided = {c: np.nanmean([(q[c][s] if rows[s]["_up"] else 1 - q[c][s]).fillna(.5).to_numpy() for s in good], axis=0) for c in q}
        rk = {c: pd.Series(v).rolling(100, min_periods=20).rank(pct=True).to_numpy() for c, v in sided.items()}
        w = dial(rk["BTC"])
        sims = score(shifted(w, k), r)
        ws = {c: dial(rk[c]) for c in COINS}
        sc = score(np.concatenate(list(ws.values())), allr)
        sh = np.concatenate([shifted(ws[c], (frac * len(ws[c])).astype(int)).astype(np.float32) * rc[c].astype(np.float32) for c in COINS], axis=1)
        doc["certainty_score"].update(
            gain_pct=r2((score(w, r) / flat["all"] - 1) * 100, 1), beats_shifted=r2((score(w, r) > sims).mean() * 100, 1),
            coins=dict(gain_pct=r2((sc / base - 1) * 100, 1), beats_shifted=r2((sc > sh.mean(axis=1) / sh.std(axis=1)).mean() * 100, 1),
                       coins_better=int(sum(score(ws[c], rc[c]) > score(np.ones(len(rc[c])), rc[c]) for c in COINS))),
            account=acc.same_drop(ref["drop_p95"], mult=w / w.mean()))
    yr = np.array([int(d[:4]) for d in t.date])
    blind, wb = [], np.ones(427)
    for y in range(2021, 2026):
        past, now = yr < y, yr == y
        cand = [(score(dial(z if up else 1 - z, two_way=s in TWO_WAY)[past], r[past]), s, up)
                for s in SIGNALS for z in [q["BTC"][s].to_numpy()] for up in (True, False)]
        best, s, up = max(cand)
        z = q["BTC"][s].to_numpy()
        wb[now] = dial(z if up else 1 - z, two_way=s in TWO_WAY)[now]
        x = wb[now] / wb[now].mean()
        blind.append(dict(year=y, picked=s, certain_when="high" if up else "low", past_gain_pct=r2((best / score(np.ones(past.sum()), r[past]) - 1) * 100, 1),
                          flat_r=r2(r[now].sum(), 1), dial_r_same_avg_bet=r2((x * r[now]).sum(), 1),
                          better=bool(score(wb[now], r[now]) > score(np.ones(now.sum()), r[now]))))
    un = yr >= 2021
    doc["blind_pick"] = dict(years=blind, score_gain_pct=r2((score(wb[un], r[un]) / score(np.ones(un.sum()), r[un]) - 1) * 100, 1),
                             years_better=sum(b["better"] for b in blind))
    doc["blind_pick"]["passes"] = doc["blind_pick"]["score_gain_pct"] > 0 and doc["blind_pick"]["years_better"] >= 3

    # ---- H: account brakes
    doc["brakes"] = {}
    for name, kw in {"half size below -10%": dict(cut=(.1, .5)), "half size below -20%": dict(cut=(.2, .5)), "half size below -30%": dict(cut=(.3, .5)),
                     "1.5x at a new peak": dict(top=1.5), "1.5x below -10%": dict(cut=(.1, 1.5)), "1.5x below -20%": dict(cut=(.2, 1.5)),
                     "1.5x below -30%": dict(cut=(.3, 1.5))}.items():
        f = acc.same_drop(ref["drop_p95"], **kw)
        doc["brakes"][name] = dict(f, passes=f["weak"]["growth"] >= ref["growth"] + 1)

    # ---- I: the 5% ladder
    names = [s for s in SIGNALS if rows[s]["grade"] != "Drop"]
    names += [] if "wildness" in names else ["wildness"]
    doc["ladder"] = {}
    for s in names:
        w = rows[s]["_w"]
        risk = np.where(w == 1.5, 5.0, np.where(w == .5, 1.0, 2.0))
        doc["ladder"][s] = {nm: dict(avg_risk=r2(risk.mean(), 2), refused_5pct_trades=int((risk[w == 1.5] / 100 * acc.size_x[w == 1.5] > lim).sum()),
                                     n_5pct=int((w == 1.5).sum()), **acc.safe(1.0, risk, lim),
                                     flat_same_avg=acc.safe(risk.mean(), None, lim)) for nm, lim in (("3x", 3.0), ("5x", 5.0), ("off", 1e6))}
    # ---- J: what it would take. A third of trades at 5%, the rest at 1%; winners of the 5% trades scaled up on top of the weak edge
    doc["what_it_takes"] = {}
    for s in names:
        w = rows[s]["_w"]
        pick = np.repeat(w == 1.5, np.diff(start))
        mult = np.where(w == 1.5, 5.0, 1.0)
        res = []
        for f in np.arange(1.0, 4.01, .1):
            weak = np.where(pick & (acc.edges["weak"] > 0), acc.edges["weak"] * f, acc.edges["weak"])
            e = dict(weak=weak, weak_late=W.late_stops(weak, start), backtest=pr)
            g = acc.safe(1.0, mult, 1e6, e)
            fin = weak[start[1:] - 1]
            res.append(dict(avg_r_certain=r2(fin[w == 1.5].mean(), 2), avg_r_rest=r2(fin[w != 1.5].mean(), 2), safe=g["safe"], why=g["why"],
                            growth=g["weak"]["growth"], half_pct=g["weak"]["half_pct"], drop_p95=g["weak"]["drop_p95"]))
            if g["safe"]:
                break
        doc["what_it_takes"][s] = dict(needed=res[-1] if res[-1]["safe"] else None, today_weak=res[0],
                                       backtest_avg_r_certain=r2(r[w == 1.5].mean(), 2))
    # flat 5% on every trade: how good must the whole bot be?
    for f in np.arange(1.0, 6.01, .05):
        weak = np.where(acc.edges["weak"] > 0, acc.edges["weak"] * f, acc.edges["weak"])
        g = acc.safe(5.0, None, 1e6, dict(weak=weak, weak_late=W.late_stops(weak, start), backtest=pr))
        if g["safe"]:
            doc["flat_5pct_needs"] = dict(avg_r=r2(weak[start[1:] - 1].mean(), 2), result=g["weak"])
            break
    doc["avg_r"] = dict(backtest=r2(r.mean(), 3), weak=r2(P.EDGE_WEAK, 3), unseen=r2(P.EDGE_UNSEEN, 3))
    doc["signals"] = {s: {k_: v for k_, v in rows[s].items() if not k_.startswith("_")} for s in SIGNALS}
    OUT.write_text(json.dumps(doc, indent=1, default=lambda x: x.item()) + "\n")

    print({k_: v for k_, v in doc.items() if k_ not in ("signals", "brakes", "ladder", "what_it_takes", "blind_pick")})
    for s, x in sorted(doc["signals"].items(), key=lambda kv: -kv[1]["score"]):
        print(f"{s:<17}{x['certain_when']:<5} gain {x['gain_pct']:>6}% luck {x['beats_shifted']:>5} best20 {x['beats_best_of_20']:>5} "
              f"avgR {x['certain']['avg_r']:+.2f}/{x['uncertain']['avg_r']:+.2f} n {x['certain']['n']}/{x['uncertain']['n']} gaps {x['h1_gap']:+.2f} {x['h2_gap']:+.2f} | coins "
              f"{x['coins']['gain_pct']:>6}% luck {x['coins']['beats_shifted']:>5} {x['coins']['coins_better']:>2}/16 "
              f"{x['coins']['certain_avg_r']:+.2f}/{x['coins']['uncertain_avg_r']:+.2f} | nb {x['neighbours_better']} | acc {x['account']['weak']['growth']} "
              f"{x['account']['backtest']['growth']} | {''.join(k_ for k_, v in x['checks'].items() if v)} {x['grade']}")
    for sec in ("blind_pick", "brakes", "ladder", "what_it_takes"):
        print("==", sec)
        for k_, v in doc[sec].items():
            print("  ", k_, json.dumps(v))


if __name__ == "__main__":
    main()
