# TradingBot1.0

An intraday trading bot for MetaTrader 5, built step by step and tested on an
**Exness demo account**. Nothing touches the live account until the demo forward test
(roadmap step 9) matches the backtest.

**Source of truth:** the [project doc](https://claude.ai/artifact/Ne2oDvAjyoK23rnCTkcdeB)
holds the rules, the current strategy spec, the decision log and the results log.
This repo holds the code and files. If the two disagree, the doc wins.

**Current focus:** US500 (S&P 500) only. BTC and USOIL are parked.
**Status:** step 4 (research): 5 intraday US500 ideas tested, all failed. BTC 4-hour trend breakout
passed its 2026 hold-out and is built as a DEMO-ONLY MT5 bot, see [`docs/btc-trend-bot.md`](docs/btc-trend-bot.md).
The US500 skeleton bot (placeholder strategy, no edge) is in [`docs/skeleton-bot.md`](docs/skeleton-bot.md).

## What's where

| Folder | What goes in it | Language |
|---|---|---|
| `research/` | Checking whether a price pattern is real (step 4) | Python |
| `backtests/` | Testing a strategy on past data, with costs (steps 6-7) | Python |
| `mql5/` | The MT5 bot: shared core, portfolio guard, one strategy per market (step 8) | MQL5 |
| `config/profiles/` | One settings file per market, e.g. `US500_risk.set` | MT5 .set |
| `data/` | Raw price exports. **Stays on your PC; git ignores it.** | CSV |
| `results/` | A short summary of every test, failed ones too | Markdown |
| `docs/` | Notes that sit next to the code, e.g. the data log | Markdown |

## Safety rules built into every design

- Every trade has a hard stop-loss. No martingale, no grids without stops.
- Daily loss cap (1%), weekly cap (3%), kill switch at 12% below peak, pause after 4 losses.
- The bot's own limits are the only protection: Exness stop-out is 0%.

## Using the MQL5 files

See [`mql5/README.md`](mql5/README.md). Short version: in MT5 choose
**File > Open Data Folder > MQL5**, then copy the folders from this repo's `mql5/`
into the matching folders there and compile with F7.

---

## Git in five minutes

Think of git as a **save-game system for your project**. Each "commit" is a save point
with a note. You can always go back to any save point, and GitHub keeps a copy online.

**Words you'll see**
- **Repository (repo):** this project folder, with its full history.
- **Commit:** a save point, with a short message saying what changed.
- **Push:** upload your commits to GitHub. **Pull:** download changes from GitHub.
- **Branch:** a parallel copy to try something without touching the main version.
  `main` is the main version.

**One-time setup on your PC**
1. Install [GitHub Desktop](https://desktop.github.com/) (easiest) and sign in.
2. **File > Clone repository**, pick `TradingBot1.0`, choose a folder such as
   `Documents\TradingBot1.0`.

**Daily habit**
1. **Pull first** (GitHub Desktop: *Fetch origin*, then *Pull*), so you have the latest.
2. Work: edit code, run a test, write the result in `results/`.
3. **Commit** with a clear message, for example:
   - `Add US500 opening range research notebook`
   - `Backtest ORB v1: FAIL, profit factor 0.9 after costs`
   - `Raise spread filter to 1.5x in US500 profile`
4. **Push** so GitHub has a backup.

Small commits, often. One idea per commit makes it easy to see what broke what.

**Never commit:** your Exness login or password, `.env` files, or big data files.
The `.gitignore` file already blocks the common ones.
