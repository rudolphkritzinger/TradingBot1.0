"""Two questions beside the retests, on years already seen. Plan: results/plans/2026-12-26_Retest_potential_plan.md

1. What is left of the teams when the Bitcoin and ETH rules are replaced by simply owning the coins, at the same worst drop?
2. How likely is the best result by luck, given the number of tries?

Usage:  python research/retest_questions.py --out /tmp/replay --exness /mnt/project-files --bitstamp <btcusd_bitstamp_1min_2012-2025.csv.gz>        (2026 is not read)
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import paper_race_run as P                                            # also puts backtests/ on the path
import team_round3 as T3
import team_round4 as U
import two_stretch as T

ROOT = Path(__file__).resolve().parents[1]
START, UNTIL, SPLIT, BLOCK = "2020-07-01", "2025-12", "2023-01-01", 60
ap = argparse.ArgumentParser()
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--exness", type=Path, required=True)
ap.add_argument("--bitstamp", type=Path, required=True)
a = ap.parse_args()
real_bot, real_eth, real_alone = T3.bot, U.second_bot, P.alone


def owned(coin):
    def f(q, days, times):
        return T3.close(T3.load(q.data / "sealed", coin), days).pct_change().fillna(0), np.array([])
    return f


def teams(mode):
    """Daily results of the five team runners with the coin rules as they are, replaced by owning the coin, or left out."""
    keep = {n: dict(r) for n, r in P.LOCK["runners"].items()}
    try:
        for n in list(P.LOCK["runners"]):
            r = P.LOCK["runners"][n]
            if "members" not in r or not {"bot", "eth"} & set(r["members"]):
                del P.LOCK["runners"][n]
            elif mode == "left out":
                P.LOCK["runners"][n] = {**r, "members": [m for m in r["members"] if m not in ("bot", "eth")]}
        if mode == "owned":
            T3.bot, U.second_bot = owned("BTC"), owned("ETH")
        b = P.book(a.out, START, UNTIL)
        out = {}
        for n, r in P.LOCK["runners"].items():
            out[n] = b_fit(b, r["members"])
        return b, out
    finally:
        T3.bot, U.second_bot = real_bot, real_eth
        P.LOCK["runners"].clear()
        P.LOCK["runners"].update(keep)


def b_fit(b, members):
    """Growth a year at a 20% worst drop over all days and in both parts, each fitted by itself."""
    out, res = np.empty(len(b.rows)), []
    late = np.asarray(b.dates >= SPLIT)
    for rows in (b.rows, b.rows[~late], b.rows[late]):
        o = out[:len(rows)]
        g, _ = U.fit(b.idx(members), *b.arr, rows, o)
        res.append(float(g))
    return res


def question1():
    res = {}
    for mode in ("as it is", "owned", "left out"):
        b, res[mode] = teams(mode)
        print(mode, {k: [round(x, 1) for x in v] for k, v in res[mode].items()})
    coins = {c: T3.close(T3.load(a.out / "sealed", c), b.days).pct_change().fillna(0).to_numpy()[b.rows] for c in ("BTC", "ETH")}
    late = np.asarray(b.dates >= SPLIT)
    bots = {"BTC": real_alone(a.out)[1], "ETH": None}
    z = np.load(a.out / "bot_ETH_1.npz")
    bots["ETH"] = pd.Series(z["v"], pd.to_datetime(z["d"], unit="D")).groupby(level=0).last().pct_change()
    lone = {}
    for c in coins:
        y = bots[c].reindex(b.dates).fillna(0).to_numpy()
        lone[c] = dict(rules=[T.fit(q)[0] for q in (y, y[~late], y[late])], owned=[T.fit(q)[0] for q in (coins[c], coins[c][~late], coins[c][late])], together=float(np.corrcoef(y, coins[c])[0, 1]))
        print(c, lone[c])
    return dict(teams=res, alone=lone)


def question2():
    import niche_ideas_v1 as N
    import niche_lib as L
    L.BTC_SWAP_MODE = "real_pct"
    m = L.load_m1("BTC", a.exness / N.FILES["BTC"])
    tr = N.test_trend(m, N.Period(), False, only_ids={"n20_k4_sma200"})[0]["trades"]
    d = pd.read_csv(a.bitstamp)                                       # 2013 to March 2018, opened for these rules on 25 December 2026
    d = d[d.timestamp < L.to_min("2018-03-22") * 60]
    c = d.close.to_numpy(float)
    old = N.test_trend(L.M1("COIN", d.timestamp.to_numpy() // 60, *(d[q].to_numpy(float) for q in ("open", "high", "low")), c, c * L.COSTS["COIN"]["spread_pct"] / 100), N.Period(), False, only_ids={"n20_k4_sma200"})[0]["trades"]
    rng, out = np.random.default_rng(1), {}
    for name, t in (("2018 to 2025", tr), ("2021 to 2025, not used for choosing", [q for q in tr if q["date"] >= "2021"]), ("2013 to March 2018, never used for choosing", [q for q in old if q["date"] >= "2013"])):
        r, flip = np.array([q["r"] for q in t]), np.array([q["r_flip"] for q in t])
        half, mid = (r - flip) / 2, (r + flip) / 2
        z = float(half.sum() / np.sqrt((half ** 2).sum()))              # random sides: each trade keeps or flips its side, half the time
        sims = np.concatenate([(np.where(rng.random((50000, len(r))) < .5, 1, -1).astype(np.int8) @ half) for _ in range(20)])
        p = float((sims >= half.sum()).mean())
        zero = float(r.mean() / r.std(ddof=1) * len(r) ** .5)
        out[name] = dict(trades=len(r), total=float(r.sum()), without_best_ten=float(np.sort(r)[:-10].sum()), random_side_middle=float(mid.sum()), always_long=float(sum(q["r"] if q["side"] > 0 else q["r_flip"] for q in t)), z=z, p_one=p, against_zero_t=zero, by_luck={str(n): float(1 - (1 - max(p, 1e-6)) ** n) for n in (1, 18, 285, 576)})
        print(name, out[name])
    return out


def question2_team():
    """Four teams on 326 days: how often does at least one pass the 2026 bar when none is better for its risk than the bot?"""
    b = P.book(a.out, START, UNTIL)
    names = ["first team + helper", "team A", "team B + helper", "team C"]
    x = P.results(b)[[n for n in names]]
    bot = b.bot.reindex(x.index).fillna(0).to_numpy()
    hold = {c: b.arr[3][b.rows, b.cols.index(c)][:len(x)] for c in ("BTC", "QQQ")}
    y, pay = x.to_numpy(), lambda q: q.mean() / q.std()
    n, rng, res = 326, np.random.default_rng(1), {}
    for label, level in (("no better than the bot", pay(bot)), ("as good as they looked", None)):
        q = y if level is None else y - y.mean(0) + level * y.std(0)
        won = np.zeros((1000, 4), bool)
        for s in range(1000):
            i = (rng.integers(0, len(y), (n // BLOCK + 1, 1)) + np.arange(BLOCK)).ravel()[:n] % len(y)
            need = max(1.1 * T.fit(bot[i])[0], *(T.fit(h[i])[0] for h in hold.values()), 0)
            won[s] = [T.fit(q[i, j])[0] > need for j in range(4)]
        res[label] = dict(one_team=dict(zip(names, (100 * won.mean(0)).round(1).tolist())), at_least_one=float(100 * won.any(1).mean()), exactly_one=float(100 * (won.sum(1) == 1).mean()))
        print(label, res[label])
    return res


if __name__ == "__main__":
    res = dict(replaced=question1(), bot_luck=question2(), team_luck=question2_team())
    (ROOT / "results" / "2026-12-26_Retest_questions.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
