"""Download daily US stock bars, listings and corporate actions from Alpaca (free plan).

Usage: python research/stock_picker/fetch_alpaca.py OUT_DIR [last_date]

Prices are RAW (as traded) and keyed by the ticker used on that day (asof=-), so a ticker that was reused by another
company is not silently merged. 2026 is the locked hold-out: last_date after 2025-12-31 is refused.
The API key is added outside this script (network secret), or set APCA_API_KEY_ID and APCA_API_SECRET_KEY.
"""
import itertools, json, os, re, string, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

DATA, PAPER = "https://data.alpaca.markets", "https://paper-api.alpaca.markets"
START, HOLDOUT = "2016-01-01", "2026-01-01"
GAP = 60 / 185          # free plan: 200 requests a minute
ACTIONS = ["forward_split", "reverse_split", "unit_split", "stock_dividend", "cash_dividend", "spin_off", "cash_merger",
           "stock_merger", "stock_and_cash_merger", "name_change", "worthless_removal"]
TICKER = re.compile(r"[A-Z]{1,5}(\.[A-Z]{1,2})?")
_lock, _next = threading.Lock(), [0.0]


def get(base, path, **q):
    url = f"{base}{path}?{urllib.parse.urlencode(q)}"
    head = {}
    if os.environ.get("APCA_API_KEY_ID"):
        head = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
    for attempt in range(8):
        with _lock:
            wait = max(0.0, _next[0] - time.time())
            _next[0] = max(time.time(), _next[0]) + GAP
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise RuntimeError(f"{e.code} {e.read()[:200]!r} for {url[:200]}") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
            pass
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"gave up on {url[:200]}")


def fetch_batch(i, symbols, out, last):
    path = f"{out}/bars/{i:04d}.parquet"
    if os.path.exists(path):
        return 0
    rows, token = [], None
    while True:
        q = dict(symbols=",".join(symbols), timeframe="1Day", start=START, end=last, limit=10000, adjustment="raw",
                 feed="sip", asof="-")
        if token:
            q["page_token"] = token
        j = get(DATA, "/v2/stocks/bars", **q)
        for s, bars in (j.get("bars") or {}).items():
            rows += [(s, b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
        token = j.get("next_page_token")
        if not token:
            break
    df = pd.DataFrame(rows, columns=["ticker", "date", "open", "high", "low", "close", "volume"])
    df["date"] = pd.to_datetime(df["date"])
    df.to_parquet(path + ".tmp", index=False)
    os.replace(path + ".tmp", path)
    return len(df)


def traded(symbols, last):
    """Which of these tickers ever have a bar? Monthly bars keep the answer small."""
    found, token = set(), None
    while True:
        q = dict(symbols=",".join(symbols), timeframe="1Month", start=START, end=last, limit=10000, adjustment="raw",
                 feed="sip", asof="-")
        if token:
            q["page_token"] = token
        j = get(DATA, "/v2/stocks/bars", **q)
        found |= set(j.get("bars") or {})
        token = j.get("next_page_token")
        if not token:
            return found


def discover(out, last, listed):
    """Alpaca's asset list leaves out many dead stocks (Twitter, for one), so ask for every 1-4 letter ticker,
    plus every ticker named in the listings and corporate actions."""
    path = f"{out}/tickers.json"
    if os.path.exists(path):
        return json.load(open(path))
    letters = string.ascii_uppercase
    cand = {"".join(x) for n in (1, 2, 3, 4) for x in itertools.product(letters, repeat=n)} | set(listed)
    for kind in ACTIONS:
        d = pd.read_parquet(f"{out}/actions_{kind}.parquet")
        for col in [x for x in d.columns if "symbol" in x]:
            cand |= {s for s in d[col].dropna() if TICKER.fullmatch(s)}
    cand = sorted(cand)
    size, found = 1500, set()
    parts = [cand[i:i + size] for i in range(0, len(cand), size)]
    print(len(cand), "possible tickers,", len(parts), "requests", flush=True)
    with ThreadPoolExecutor(10) as ex:
        for n, f in enumerate(ex.map(lambda p: traded(p, last), parts), 1):
            found |= f
            if n % 50 == 0:
                print(f"{n}/{len(parts)}, {len(found)} tickers traded", flush=True)
    json.dump(sorted(found), open(path, "w"))
    return sorted(found)


def fetch_actions(out, last):
    for kind in ACTIONS:
        rows = []
        for year in range(int(START[:4]), int(last[:4]) + 1):
            token = None
            while True:
                q = dict(types=kind, start=f"{year}-01-01", end=min(f"{year}-12-31", last), limit=1000)
                if token:
                    q["page_token"] = token
                j = get(DATA, "/v1/corporate-actions", **q)
                for v in (j.get("corporate_actions") or {}).values():
                    rows += v
                token = j.get("next_page_token")
                if not token:
                    break
        pd.DataFrame(rows).to_parquet(f"{out}/actions_{kind}.parquet", index=False)
        print(kind, len(rows), flush=True)


def main():
    out = sys.argv[1]
    last = sys.argv[2] if len(sys.argv) > 2 else "2025-12-31"
    if last >= HOLDOUT:
        sys.exit("2026 is the locked hold-out; not downloading it.")
    os.makedirs(f"{out}/bars", exist_ok=True)
    assets = []
    for status in ("active", "inactive"):
        assets += get(PAPER, "/v2/assets", status=status, asset_class="us_equity")
    a = pd.DataFrame(assets)[["symbol", "name", "exchange", "status"]]
    a.to_parquet(f"{out}/assets.parquet", index=False)
    if not os.path.exists(f"{out}/actions_{ACTIONS[-1]}.parquet"):
        fetch_actions(out, last)
    have = set()
    for f in os.listdir(f"{out}/bars"):
        have |= set(pd.read_parquet(f"{out}/bars/{f}", columns=["ticker"]).ticker.unique())
    symbols = [s for s in discover(out, last, [s for s in a.symbol if TICKER.fullmatch(s)]) if s not in have]
    first = len(os.listdir(f"{out}/bars"))
    batches = [symbols[i:i + 60] for i in range(0, len(symbols), 60)]
    print(len(a), "assets,", len(symbols), "tickers to download,", len(batches), "batches", flush=True)
    t0, total = time.time(), 0
    with ThreadPoolExecutor(10) as ex:
        jobs = [ex.submit(fetch_batch, first + i, b, out, last) for i, b in enumerate(batches)]
        for n, job in enumerate(jobs, 1):
            total += job.result()
            if n % 25 == 0:
                print(f"{n}/{len(batches)} batches, {total:,} bars, {time.time() - t0:.0f}s", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
