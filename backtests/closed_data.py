"""Daily prices of US closed-end funds and a few index funds, for search round 31. Nothing from 2026 is kept.

Plain English: a closed-end fund is a box of shares or bonds that itself trades on the exchange, often below the value of what is inside. The list comes from Alpaca's list of
US listings, closed ones included. Old prices (to November 2017) come from a Kaggle file that only holds funds still trading in 2017, newer ones (2016 on) from Alpaca.

Usage:  python backtests/closed_data.py --zip /tmp/long/funds.zip --out /tmp/cef           (the zip is made by long_data.py; Alpaca's key is set by the proxy)
"""
import argparse
import concurrent.futures as cf
import io
import re
import zipfile
from pathlib import Path

import pandas as pd

import transfer_data as TD

LIST = "https://paper-api.alpaca.markets/v2/assets"
WORDS = r"\b(FUND|FUNDS|TRUST|INCOME|MUNI|MUNICIPAL|OPPORTUNIT\w*|EQUITY)\b"
FAMILY = r"""NUVEEN|EATON VANCE|BLACKROCK|PIMCO|INVESCO|ABERDEEN|ABRDN|GABELLI|GDL|CALAMOS|COHEN & STEERS|JOHN HANCOCK|WESTERN ASSET|FIRST TRUST|DWS|DEUTSCHE|PUTNAM|MFS|FRANKLIN|TEMPLETON|TORTOISE|KAYNE|CLEARBRIDGE|LEGG MASON
WELLS FARGO|ALLSPRING|VOYA|VIRTUS|DUFF|REAVES|FLAHERTY|GUGGENHEIM|CLAYMORE|DREYFUS|BNY|NEUBERGER|MORGAN STANLEY|PIONEER|AMUNDI|DELAWARE|ALLIANCE|ALLIANZ|CREDIT SUISSE|GOLDMAN|KKR|APOLLO|ARES DYN|BLACKSTONE|BARINGS|BABSON|DOUBLELINE
BRANDYWINE|LMP|MADISON|NEXPOINT|HIGHLAND|LIBERTY ALL|ADAMS|TRI-CONTINENTAL|GENERAL AMERICAN|SOURCE CAPITAL|ROYCE|BOULDER|SWISS|MEXICO|INDIA FUND|KOREA|JAPAN|TAIWAN|CHINA|ASIA|LATIN|NEW GERMANY|EUROPEAN EQUITY|CORNERSTONE|EAGLE POINT
XAI|STONE HARBOR|MILLER|FEDERATED|COLUMBIA SEL|TEKLA|H&Q|ZWEIG|ELLSWORTH|BANCROFT|RIVERNORTH|SABA|SPECIAL OPP|PRUDENTIAL|PGIM|THL|SALIENT|CUSHING|ALPINE|AVENUE|VAN KAMPEN""".replace("\n", "|")
NOT = r"ETF|ETN|ISHARES|PREFERRED S|PFD|NOTES|WARRANT|RIGHT|UNIT|BANCORP|FINANCIAL CORP|REIT|REALTY|REAL ESTATE|PROPERTIES|MORTGAGE|ACQUISITION|DEPOSITARY|BDC|LENDING|SERIES [A-Z]|%|INDEX|INSURANCE|CAPITAL CORP"
MARKET = "SPY IEF TLT LQD HYG MUB EEM XLE BIL".split()                   # index funds to hedge with


def old_table(z, s):
    for d in ("ETFs", "Stocks"):
        try:
            return pd.read_csv(io.BytesIO(z.read(f"{d}/{s.lower()}.us.txt")), parse_dates=["Date"], index_col=0)
        except KeyError:
            pass


def new_table(names):
    out, q = {}, dict(symbols=",".join(names), timeframe="1Day", start="2016-01-01", end="2025-12-31", limit=10000, adjustment="all", feed="sip")
    while True:
        j = TD.get(TD.ALPACA, params=q, headers=TD.KEYS).json()
        for s, b in (j.get("bars") or {}).items():
            out.setdefault(s, []).extend(b)
        if not j.get("next_page_token"):
            return out
        q["page_token"] = j["next_page_token"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    got = {}
    for s in ("active", "inactive"):
        for x in TD.get(LIST, params=dict(asset_class="us_equity", status=s), headers=TD.KEYS).json():
            n = x["name"].upper()
            if x["exchange"] in ("NYSE", "AMEX") and x["symbol"].isalpha() and len(x["symbol"]) <= 4 and re.search(WORDS, n) and re.search(FAMILY, n) and not re.search(NOT, n):
                got.setdefault(x["symbol"], (x["name"], s))
    pd.DataFrame(got, ["name", "status"]).T.to_csv(a.out / "names.csv")
    z = zipfile.ZipFile(a.zip)
    old = {s: t for s in list(got) + MARKET if (t := old_table(z, s)) is not None}
    pd.DataFrame({s: t.Close for s, t in old.items()}).to_pickle(a.out / "old_close.pkl")
    pd.DataFrame({s: t.Close * t.Volume for s, t in old.items()}).to_pickle(a.out / "old_money.pkl")
    names, new = list(got) + MARKET, {}
    with cf.ThreadPoolExecutor(6) as pool:
        for d in pool.map(new_table, [names[k:k + 20] for k in range(0, len(names), 20)]):
            new.update(d)
    day = lambda b: pd.to_datetime([x["t"][:10] for x in b])  # noqa: E731
    pd.DataFrame({s: pd.Series([x["c"] for x in b], day(b)) for s, b in new.items()}).sort_index()[:"2025"].to_pickle(a.out / "new_close.pkl")
    pd.DataFrame({s: pd.Series([x["c"] * x["v"] for x in b], day(b)) for s, b in new.items()}).sort_index()[:"2025"].to_pickle(a.out / "new_money.pkl")
    print(len(got), "funds listed,", len(old) - len(MARKET), "with old prices,", len(new) - len(MARKET), "with new prices")
