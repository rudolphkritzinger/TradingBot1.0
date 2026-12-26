"""Run the team C bot's real MQL5 code on old prices and compare it with the backtest (roadmap step 8).

Plain English: we can't open MetaTrader here, so mql5_shim/ turns the bot's own code into a program and plays the broker.
Three questions: does each coin take the backtest's trades, what do the shared brakes change, and do the brakes work when pushed?

Bars, fixed before the first full run:
- each coin alone takes at least 95% of the trades of the replay of the same rules (btc_trend_mql5_check.replay_mql5), with at most 5% extra;
- both coins together never have more than 1 trade per coin open, never a trade without a stop or above 0.25% risk (+5% for rounding);
- every brake drill below does what the guide says.
2026 prices are not read.

Usage: python backtests/team_c_bot_check.py --btc /folder/with/BTCUSDm_M1_csv --coins /tmp/coins [--write]     (about 1.5 minutes on 4 cores)
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "mql5_shim")]
import btc_trend_mql5_check as K  # noqa: E402
import build as S  # noqa: E402
import coins_trend_v1 as X  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "results/2026-12-26_TeamC_bot_replay.json"
SYM = dict(BTC="BTCUSDm", ETH="ETHUSDm")
MAGIC = dict(BTC=2612310, ETH=2612320)
YEARS = [("2018-04-01", "2020-01-01"), ("2020-01-01", "2022-01-01"), ("2022-01-01", "2024-01-01"), ("2024-01-01", "2026-01-01")]


def dump(m, path, first="2018-01-01", last=None):
    keep = (m.t >= L.to_min(first)) & (m.t < L.to_min(last or L.HOLDOUT))
    a = np.zeros(keep.sum(), dtype=[("t", "i8")] + [(c, "f8") for c in "ohlcs"])
    a["t"] = m.t[keep]
    for c, v in zip("ohlcs", (m.o, m.h, m.l, m.c, m.spr)):
        a[c] = v[keep]
    a.tofile(path)


class Bot:
    def __init__(self, work):
        self.work, self.exe = work, S.build("TeamC_H4", work)
        self.set = S.settings(ROOT / "config/profiles/TeamC.set")

    def play(self, name, start, stop, *extra, data=""):
        out = self.work / name
        out.mkdir(exist_ok=True)
        for f in out.glob("*.csv"):
            f.unlink()
        r = run([str(self.exe), *(f"market={s}:{self.work / c}{data}.bin" for c, s in SYM.items()), f"out={out}",
                 f"start={L.to_min(start)}", f"stop={L.to_min(stop)}", *self.set, *extra], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"{name} crashed: {r.stderr or r.returncode}")
        info = dict(x.rsplit(" ", 1) for x in r.stdout.splitlines() if x)
        trades = {c: self.trades(out / f"{SYM[c]}_{MAGIC[c]}_trades.csv") for c in SYM}
        events = {c: self.read(out / f"{SYM[c]}_{MAGIC[c]}_events.csv") for c in SYM}
        return info, trades, events

    @staticmethod
    def read(path):
        return pd.read_csv(path, parse_dates=["time_server"], date_format="%Y.%m.%d %H:%M:%S") if path.exists() else pd.DataFrame(columns=["time_server", "category", "decision", "reason"])

    def trades(self, path):
        if not path.exists():
            return pd.DataFrame(columns=["time_in", "time_out", "side", "bar_min", "r", "risk", "stop_loss", "exit_reason"])
        d = self.read(path)
        i, o = (d[d.entry == k].set_index("position_id") for k in ("IN", "OUT"))
        t = i[["time_server", "direction", "risk_money", "stop_loss", "price"]].join(o[["time_server", "r_multiple", "exit_reason"]].add_prefix("out_"))
        mins = t.time_server.values.astype("datetime64[m]").astype(np.int64)
        return pd.DataFrame(dict(time_in=t.time_server, time_out=t.out_time_server, side=np.where(t.direction == "BUY", 1, -1), bar_min=mins - mins % 240,
                                 r=t.out_r_multiple, risk=t.risk_money, stop_loss=t.stop_loss, exit_reason=t.out_exit_reason)).reset_index(drop=True)


def drills(bot, pool):
    """Push every brake on the first half of 2024 and check what the bot does."""
    day = lambda t: t.dt.date
    play = lambda name, *x: bot.play("drill_" + name, "2024-01-01", "2024-07-01", *x, data="_2024")
    normal = play("normal")
    news = normal[1]["BTC"].time_in.iloc[3]
    # both coins open and both on their way to a loss: there the cap is turned down, as in the guide's drill
    a, b = normal[1]["BTC"], normal[1]["ETH"]
    both = next(max(x.time_in, y.time_in) + pd.Timedelta(minutes=30) for x in a[a.r < -0.9].itertuples() for y in b[b.r < -0.9].itertuples()
                if min(x.time_out, y.time_out) - max(x.time_in, y.time_in) > pd.Timedelta(hours=1))
    jobs = dict(real=["real=1"], btc_account=["login=492047911"], eth_bot_account=["otherBot=2612200"], leverage=["leverage=200"], calendar=["calendarDown=1"],
                killed=["gv=TB_KillSwitch:1"], day=[f"later={int(both.timestamp())}:InpDailyLossCapPct=0.01"], kill=["InpKillSwitchDDPct=2"], streak=["InpMaxLossStreak=1"],
                news=[f"news={int(news.timestamp())}"], plumbing=["InpMode=1"], tester=["tester=1"])
    got = dict(zip(jobs, pool.map(lambda j: play(j[0], *j[1]), jobs.items())))
    n = lambda g: sum(len(t) for t in g[1].values())
    out = {}
    for k in ("real", "btc_account", "eth_bot_account"):
        out[f"refuses to start: {k}"] = got[k][0]["init"] == "1"
    for k, word in (("leverage", "leverage"), ("calendar", "calendar"), ("killed", "kill switch")):
        out[f"never trades: {k}"] = n(got[k]) == 0 and all(e.reason.str.contains(word).any() for e in got[k][2].values())
    # daily cap: both coins are open; from the moment it is hit, nothing is open or opened on either coin until the next day
    info, tr, ev = got["day"]
    hits = pd.concat([e[(e.decision == "FLAT") & e.reason.str.contains("daily")] for e in ev.values()]).time_server.sort_values()
    hits = hits.groupby(hits.dt.date).min()
    late = lambda t, h: ((t.time_in > h) & (day(t.time_in) == h.date())).sum() + ((t.time_in < h) & (t.time_out > h + pd.Timedelta(seconds=60))).sum()
    open_then = sum(((t.time_in < hits.iloc[0]) & (t.time_out >= hits.iloc[0])).sum() for t in tr.values()) if len(hits) else 0
    out["daily cap closes and blocks both coins"] = open_then == 2 and sum(late(t, h) for t in tr.values() for h in hits) == 0
    info, tr, ev = got["kill"]
    hit = min(e[e.decision == "KILL"].time_server.min() for e in ev.values() if (e.decision == "KILL").any())
    out["kill switch closes both coins and stays on"] = all((t.time_in <= hit).all() and (t.time_out.dropna() <= hit + pd.Timedelta(seconds=60)).all() and t.time_out.notna().all() for t in tr.values())
    # the streak pause holds one coin back, not the other
    info, tr, ev = got["streak"]
    own, other = 0, 0
    pauses = {c: ev[c][ev[c].decision == "PAUSE"].time_server for c in tr}
    for c, o in (("BTC", "ETH"), ("ETH", "BTC")):
        for h in pauses[c]:
            own += ((tr[c].time_in > h) & (day(tr[c].time_in) == h.date())).sum()
            other += ((tr[o].time_in > h) & (day(tr[o].time_in) == h.date())).sum()
    out["streak pause stops only the coin that lost"] = bool(own == 0 and other > 0)
    out["  pauses"] = sum(map(len, pauses.values()))
    out["news pause blocks a trade the bot would have taken"] = not any(abs(t.time_in - news).le(pd.Timedelta(minutes=15)).any() for t in got["news"][1].values())
    t = pd.concat(got["plumbing"][1].values())
    held = (t.time_out - t.time_in).dt.total_seconds()
    out["plumbing drill: one buy per coin per day, at most 10 minutes"] = all((x.groupby(day(x.time_in)).size() == 1).all() and len(x) > 150 for x in got["plumbing"][1].values()) and bool((held <= 661).all())
    out["runs in the Strategy Tester's mode"] = n(got["tester"]) == n(normal)
    return {k: (bool(v) if isinstance(v, (bool, np.bool_)) else int(v)) for k, v in out.items()}


def stats(r):
    r = np.asarray(r.dropna() if hasattr(r, "dropna") else r, float)
    return dict(trades=len(r), pf=round(float(r[r > 0].sum() / -r[r <= 0].sum()), 2), total_r=round(float(r.sum()), 1))


def highest_risk(got, c):
    """Biggest risk taken on one trade, in % of the account at that moment."""
    top = 0.0
    for y in YEARS:
        _, tr, ev = got["both", y[0][:4]]
        eq = ev[c][ev[c].decision == "ALLOW"].drop_duplicates("time_server", keep="last").set_index("time_server").equity
        top = max(top, (tr[c].risk / tr[c].time_in.map(eq) * 100).max())
    return round(float(top), 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--btc", type=Path, required=True)
    ap.add_argument("--coins", type=Path, required=True)
    ap.add_argument("--work", type=Path, default=Path("/tmp/shim"))
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    a.work.mkdir(exist_ok=True)
    mk = dict(BTC=L.load_m1("BTC", a.btc / N.FILES["BTC"]), ETH=X.load_coin(a.coins, "ETH"))
    for c, m in mk.items():
        dump(m, a.work / f"{c}.bin")
        dump(m, a.work / f"{c}_2024.bin", "2023-10-01", "2024-07-01")
    bot = Bot(a.work)
    jobs = {(who, y[0][:4]): (f"{who}_{y[0][:4]}", *y, *x) for who, x in dict(both=[], BTC=["InpRunETH=false"], ETH=["InpRunBTC=false"]).items() for y in YEARS}
    with ThreadPoolExecutor(4) as pool:
        got = dict(zip(jobs, pool.map(lambda j: bot.play(*j), jobs.values())))
    with ThreadPoolExecutor(4) as pool:
        checks = drills(bot, pool)
    cat = lambda who, c: pd.concat([got[who, y[0][:4]][1][c] for y in YEARS], ignore_index=True)
    res = dict(alone={}, together={}, brakes={})
    for c, m in mk.items():
        ref = K.add_r(m, [t for t in K.replay_mql5(m, L.to_min(YEARS[0][0]), L.to_min(L.HOLDOUT))])
        mine, team = cat(c, c), cat("both", c)
        A, B, T = ({(int(t["bar_min"]), int(t["side"])) for t in ref}, set(zip(mine.bar_min, mine.side)), set(zip(team.bar_min, team.side)))
        res["alone"][c] = dict(rules_replay=stats([t["r"] for t in ref]), bot=stats(mine.r), same=len(A & B), missing=len(A - B), extra=len(B - A))
        res["together"][c] = dict(bot=stats(team.r), same_as_alone=len(B & T), lost_to_the_team=len(B - T), new=len(T - B),
                                  highest_risk_pct=highest_risk(got, c), without_stop=int((team.stop_loss <= 0).sum()))
        for who in ("alone", "together"):
            print(who, c, res[who][c])
        print("  missing:", [K.ts(b) for b, _ in sorted(A - B)][:12], "extra:", [K.ts(b) for b, _ in sorted(B - A)][:12])
        ev = pd.concat([got["both", y[0][:4]][2][c] for y in YEARS])
        why = ev[ev.decision.isin(["BLOCK", "PAUSE", "FLAT", "KILL", "FAIL"])]
        res["brakes"][c] = why.reason.str.replace(r"[\d.]+", "#", regex=True).value_counts().to_dict()
        print("  ", res["brakes"][c])
    res["runs"] = {y[0][:4]: got["both", y[0][:4]][0] for y in YEARS}
    for y, r in res["runs"].items():
        print(y, r)
    res["drills"] = checks
    for k, v in checks.items():
        print(v, k)
    ok = all(x["same"] >= 0.95 * x["rules_replay"]["trades"] and x["extra"] <= 0.05 * x["rules_replay"]["trades"] for x in res["alone"].values())
    ok &= all(x["without_stop"] == 0 and x["highest_risk_pct"] <= 0.2625 for x in res["together"].values()) and all(int(r["most_open"]) <= 2 for r in res["runs"].values())
    res["passed"] = bool(ok and all(v is not False for v in checks.values()))
    print("PASSED" if res["passed"] else "FAILED")
    if a.write:
        OUT.write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
