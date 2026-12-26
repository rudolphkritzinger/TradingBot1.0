"""Every public trade on Kalshi, a US exchange for yes/no contracts, for search round 35. Nothing from 2026 is kept.

Plain English: a contract pays $1 if something happens ("above 75 degrees in New York today") and nothing if not. Its price is the market's guess of the chance. This keeps the
contracts whose name holds a day, up to the end of 2025, with their trades and outcomes, and throws the raw files away, because those run into January 2026.

Usage:  python -I backtests/odds_data.py --out /tmp/kalshi          (5.7 GB download from Hugging Face, TrevorJS/kalshi-trades; needs: pip install duckdb)
"""
import argparse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import duckdb

HOME = "https://huggingface.co/datasets/TrevorJS/kalshi-trades/resolve/main/"
FILES = [f"markets-{k:04d}.parquet" for k in range(4)] + [f"trades-{k:04d}.parquet" for k in range(16)]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    raw = a.out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda f: (raw / f).exists() or urllib.request.urlretrieve(HOME + f, raw / f), FILES))
    c = duckdb.connect()
    c.execute("set memory_limit='7GB'; set preserve_insertion_order=false")
    c.execute(f"set temp_directory='{a.out}/tmp'")
    c.execute(f"""create table m as select ticker, any_value(event_ticker) as event, any_value(title) as title, any_value(result) as result,
        regexp_extract(any_value(event_ticker), '^([A-Z0-9]+)-?', 1) as series, try_strptime(regexp_extract(any_value(event_ticker), '-(\\d\\d[A-Z]{{3}}\\d\\d)', 1), '%y%b%d')::date as day
        from read_parquet('{raw}/markets-*.parquet') where volume > 0 and market_type = 'binary' group by ticker""")
    c.execute("delete from m where day is null or day not between '2021-07-01' and '2025-12-31' or result not in ('yes', 'no')")
    c.execute(f"copy m to '{a.out}/markets.parquet'")
    c.execute(f"""copy (select ticker, created_time as moment, yes_price as yes, count as n, taker_side = 'yes' as bought_yes from read_parquet('{raw}/trades-*.parquet') semi join m using (ticker)
        where created_time < '2026-01-01' order by moment) to '{a.out}/trades.parquet'""")
    for f in FILES:
        (raw / f).unlink()
    print(c.execute("select count(*) from m").fetchone()[0], "contracts;", c.execute(f"select count(*) from '{a.out}/trades.parquet'").fetchone()[0], "trades")
