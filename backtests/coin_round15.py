"""Search round 15: trends in hundreds of coins. Plan: results/plans/2026-12-25_Search_Round15_plan.md

Plain English: a small bet on every coin in the direction it already moves, by its own price or compared with Bitcoin. Data, costs, stops and judging come from round 12.

Usage:  python backtests/coin_round15.py --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import coin_round12 as C

R = C.RESULTS
SETS = [(50, 25), (30, 15), (80, 40)]
C.PLAN = "results/plans/2026-12-25_Search_Round15_plan.md"
C.FOUND, C.CHECKED = R / "2026-12-25_Search_Round15_practice.json", R / "2026-12-25_Search_Round15_check.json"
C.PLAYERS = dict(both=("both ways", SETS), up=("up only", SETS), down=("down only", SETS), relboth=("both ways, compared with Bitcoin", SETS), reldown=("down only, compared with Bitcoin", SETS), relup=("up only, compared with Bitcoin", SETS))
MIN_PAY, GROWN = .70, 90


def breakouts(P, n, out):
    """+1 after a new n-day high until a new `out`-day low, -1 the other way round. Uses closes only, up to and including the day itself."""
    hi, lo = P.shift(1).rolling(n, min_periods=n).max(), P.shift(1).rolling(n, min_periods=n).min()
    xh, xl = P.shift(1).rolling(out, min_periods=out).max(), P.shift(1).rolling(out, min_periods=out).min()
    p, hi, lo, xh, xl = (x.to_numpy() for x in (P, hi, lo, xh, xl))
    s, S = np.zeros(p.shape[1]), np.zeros(p.shape)
    with np.errstate(invalid="ignore"):
        for i in range(len(p)):
            s = np.where((s > 0) & (p[i] < xl[i]) | (s < 0) & (p[i] > xh[i]) | ~np.isfinite(p[i]), 0, s)
            s = np.where(p[i] > hi[i], 1, np.where(p[i] < lo[i], -1, s))
            S[i] = s
    return pd.DataFrame(S, P.index, P.columns)


class Trends(C.Coins):
    hedged = True

    def target(self, player, how):
        rel = player.startswith("rel")
        price = self.C.div((1 + self.btc).cumprod(), axis=0) if rel else self.C
        s = breakouts(price, *how).where(self.live & (self.age >= GROWN), 0)
        s = s.clip(lower=0) if player.endswith("up") else s.clip(upper=0) if player.endswith("down") else s
        up, down = s.clip(lower=0), -s.clip(upper=0)
        return up.div(up.sum(axis=1).clip(lower=1 / C.SLOT), axis=0) - down.div(down.sum(axis=1).clip(lower=1 / C.SLOT), axis=0)

    def line(self, player, how, times=1):
        """Round 12's engine sets every difference against Bitcoin and ETH. The players that follow a coin's own price must not have that hedge."""
        if player.startswith("rel"):
            return super().line(player, how, times)
        W = self.target(player, how).to_numpy()
        O, Hi, Lo, K, Rr, F = (x.to_numpy() for x in (self.O, self.Hi, self.Lo, self.C, self.r, self.fee))
        N, M = W.shape
        pos, entry, block, last, x = np.zeros(M), np.full(M, np.nan), np.zeros(M), np.full(M, np.nan), np.zeros(N)
        turn, stops, trades = np.zeros(N), 0, 0
        for i in range(max(self.lo - 100, 1), N):
            r, on = np.nan_to_num(Rr[i]), pos != 0
            line = entry * (1 + C.STOP * -np.sign(pos))
            with np.errstate(invalid="ignore"):
                hit = on & np.isfinite(last) & (((pos < 0) & (Hi[i] >= line)) | ((pos > 0) & (Lo[i] <= line)))
                fill = np.where(pos < 0, np.maximum(O[i], line), np.minimum(O[i], line))
            r = np.where(hit, fill / last - 1, r)
            x[i] = (pos * (r - np.where(on, F[i], 0))).sum()
            now = pos * (1 + r)
            block = np.where(hit, np.sign(pos), block)
            want = W[i - 1]                                        # decided one close earlier
            block = np.where(np.sign(want) != block, 0, block)
            new = np.where((block != 0) | ~np.isfinite(K[i]), 0, want)
            fresh = (new != 0) & (np.sign(new) != np.sign(pos))
            entry = np.where(fresh, K[i], np.where(new != 0, entry, np.nan))
            turn[i] = np.abs(new - now).sum()
            x[i] -= turn[i] * C.COST * times
            stops, trades = stops + int(hit.sum()) * (i >= self.lo), trades + int(fresh.sum()) * (i >= self.lo)
            pos, last = new, np.where(np.isfinite(K[i]), K[i], last)
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return pd.Series(x[self.lo:], idx[self.lo:]), dict(trades=trades, stops=stops, turnover_a_day=float(turn[self.lo:].mean()))


C.Coins = Trends
OLD_JUDGE = C.judge


def judge(L, L2, H, days):
    earns, q = OLD_JUDGE(L, L2, H, days)
    if len(q):
        q["good"] &= q.risk_pay >= MIN_PAY
    return earns, q


C.judge = judge


def luck(a, seeds):
    S = Trends(a, C.OLD)
    H, (L, _, _) = S.holding(a), C.all_lines(S)
    days = next(iter(L.values())).index.to_numpy()
    n = []
    for s in seeds:
        rng = np.random.default_rng(s)
        move = {p: int(rng.integers(60, len(days) - 60)) for p in C.PLAYERS}
        A, A2 = ({(p, i): pd.Series(np.roll(x.to_numpy() - L[p, i].mean() + add, move[p]), x.index) for (p, i), x in X.items()} for X, add in ((L, 0.0), (L, 1e-12)))      # as in round 12: with the double-cost lines every fake would lose and none would ever be tried
        n.append(len(C.choose(A, judge(A, A2, H, days)[1], H, days)))
    print("searches with players that earn nothing that locked something:", sum(v > 0 for v in n), "of", len(n))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("perps", "long", "data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.test:
        C.test(a)
    if a.search:
        C.search(a)
    if a.luck:
        luck(a, range(*a.luck))
    if a.check:
        C.check(a)
