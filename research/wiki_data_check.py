"""Is the free Quandl WIKI price archive good enough for stock-picker Test 1? Data checks only, no strategy returns.

Usage: python research/wiki_data_check.py WIKI_PRICES.csv      (needs: pip install duckdb)
"""
import sys

import duckdb

# Tradable list, same limits as Test 1
MIN_PRICE, MIN_DOLLAR_VOLUME, MIN_ADR_PCT, MIN_BARS = 3.0, 5e6, 3.5, 127
END_OF_ARCHIVE = "2018-03-01"  # last price before this = the stock left the market (death, takeover or rename)


def main(path):
    con = duckdb.connect()

    def show(title, sql):
        print(f"\n{title}")
        cur = con.execute(sql)
        print(" | ".join(d[0] for d in cur.description))
        for row in cur.fetchall():
            print(" | ".join(str(v) for v in row))

    con.execute("create table p as select * from read_csv_auto(?) order by ticker, date", [path])
    con.execute("create table t as select ticker, min(date) as first_day, max(date) as last_day from p group by 1")

    show("Size", "select count(*) as n_rows, count(distinct ticker) as tickers, min(date) as start, max(date) as finish from p")
    show("Stocks that left before the archive ends", f"""
        select count(*) as left_market, min(last_day) as earliest_exit from t where last_day < '{END_OF_ARCHIVE}'""")
    show("Per year", f"""
        select year(p.date) as yr, count(distinct p.ticker) as active,
               count(distinct case when year(t.first_day) = year(p.date) then p.ticker end) as new_listings,
               count(distinct case when year(t.last_day) = year(p.date) and t.last_day < '{END_OF_ARCHIVE}'
                     then p.ticker end) as left_market
        from p join t using (ticker) where p.date >= '1998-01-01' group by 1 order by 1""")
    show("Price errors since 1998", """
        select sum((high < low)::int) as high_below_low,
               sum((high < greatest(open, close) - 0.0001 or low > least(open, close) + 0.0001)::int) as close_outside_range,
               sum((open is null or high is null or low is null)::int) as missing_prices, count(*) as n_rows
        from p where date >= '1998-01-01'""")
    show("Tradable list, average stocks per month-end", f"""
        with s as (
            select ticker, date, close,
                   avg(close * volume) over w as dollar_volume,
                   100 * avg(case when low > 0 then high / low - 1 end) over w as adr,
                   row_number() over (partition by ticker order by date) as bar
            from p window w as (partition by ticker order by date rows 19 preceding)),
        month_ends as (select max(date) as date from p where date >= '1998-01-01' group by year(date), month(date))
        select year(date) as yr, round(count(*) / count(distinct date)) as tradable
        from s join month_ends using (date)
        where close >= {MIN_PRICE} and dollar_volume >= {MIN_DOLLAR_VOLUME} and adr >= {MIN_ADR_PCT} and bar >= {MIN_BARS}
        group by 1 order by 1""")


if __name__ == "__main__":
    main(sys.argv[1])
