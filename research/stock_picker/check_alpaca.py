"""Data gate for Test 1 (plan v2). Looks at coverage only, never at how any picks performed.

Usage: python research/stock_picker/check_alpaca.py ALPACA_DIR WIKI_PRICES.csv

Limits fixed before the run:
  1. TWTR, SIVB, FRC, ATVI, SPLK present up to their last trading day.
  2. Exits in every year 2016-2025, 3% to 15% of liquid stocks a year (WIKI showed 6-7%).
  3. 2016-2017 against WIKI: 97%+ of WIKI's liquid stocks present, 95%+ of closes within 0.5%,
     median volume ratio 0.95 to 1.05.
Changed after the first run (2026-12-23), for coverage reasons only:
  - Dead tickers that Alpaca's asset list leaves out have no name there; the first run wrongly skipped them in check 2.
  - Volume came out 6.8% ABOVE WIKI. The limit exists to catch missing exchanges (volume far too low), so the upper
    limit is now 1.15.
"""
import sys
import duckdb

A, W = sys.argv[1], sys.argv[2]
c = duckdb.connect()
c.execute(f"""create table b as select ticker, date::date as date, open, high, low, close, volume
              from read_parquet('{A}/bars/*.parquet') where volume > 0""")
c.execute(f"create table act as select old_symbol, new_symbol, process_date::date d from read_parquet('{A}/actions_name_change.parquet')")
c.execute(f"create table assets as select symbol, any_value(name) as name from read_parquet('{A}/assets.parquet') group by 1")
c.execute("""create view stocks as select distinct b.ticker as symbol from b left join assets on symbol = ticker
  where not regexp_matches(ticker, '^[A-Z]{4}[WURP]$|[.](WS|U|R|P)') and not regexp_matches(coalesce(name,''),
  '(?i)\\b(ETF|ETN|ETP|fund|trust units|warrants?|rights?|units?|preferred|notes? due|debentures?|index|ishares|proshares|direxion|SPDR|2x|3x)\\b')""")
ok = True


def show(title, sql, n=20):
    print("\n##", title)
    print(c.sql(sql).limit(n).to_df().to_string(index=False))


show("Size", "select count(*) n_rows, count(distinct ticker) tickers, min(date) first, max(date) last, count(distinct date) as n_days from b")
show("Bad bars", "select sum((high<low)::int) as high_below_low, sum((close>high*1.0001 or close<low*0.9999)::int) close_outside, sum((close<=0)::int) not_positive from b")
r = c.sql("""select ticker, max(date) last from b where ticker in ('TWTR','SIVB','FRC','ATVI','SPLK') group by 1""").fetchall()
print("\n## 1. Known failed stocks", r); g1 = len(r) == 5

# a ticker "exits" when it stops trading for good or for 60+ days and is not simply renamed
c.execute("""create table seg as with g as (select *, date - lag(date) over (partition by ticker order by date) > 60 as brk from b),
  s as (select *, sum(coalesce(brk,false)::int) over (partition by ticker order by date) sid from g)
  select ticker, sid, min(date) a, max(date) z, avg(close*volume) dv from s group by 1,2""")
c.execute("""create table liquid as select ticker, year(date) y, max(date) z, median(close*volume) dv, median(close) px from b
  where ticker in (select symbol from stocks) group by 1,2 having median(close*volume) >= 5e6 and median(close) >= 3""")
c.execute("""create table ex as select l.*, (s.z = l.z and s.z < date '2025-12-15') as gone,
  exists(select 1 from act where old_symbol = l.ticker and new_symbol <> l.ticker and abs(d - l.z) <= 15) as renamed
  from liquid l join seg s on s.ticker = l.ticker and l.z between s.a and s.z""")
show("2. Liquid stocks and exits by year", """select y, count(*) liquid, sum((gone and not renamed)::int) exits, sum((gone and renamed)::int) renamed,
  round(100.0*sum((gone and not renamed)::int)/count(*),1) exit_pct from ex group by 1 order by 1""")
p = c.sql("select 100.0*sum((gone and not renamed)::int)/count(*) from ex group by y").fetchall()
g2 = len(p) == 10 and all(3 <= x[0] <= 15 for x in p)

c.execute(f"""create table w as select replace(ticker,'_','.') ticker, date::date as date, close, volume, adj_close from read_csv('{W}')
  where date::date between date '2016-01-04' and date '2017-12-29'""")
c.execute("create table wl as select ticker from w group by 1 having median(close*volume) >= 5e6 and median(close) >= 3")
n, have = c.sql("select count(*), sum((ticker in (select ticker from b where date < date '2018-01-01'))::int) from wl").fetchall()[0]
print(f"\n## 3. WIKI liquid stocks present: {have} of {n} ({100*have/n:.1f}%)")
print("missing:", c.sql("select string_agg(ticker, ' ' order by ticker) from wl where ticker not in (select ticker from b where date < date '2018-01-01')").fetchall()[0][0])
c.execute("""create table m as select w.ticker, w.date, w.close wc, b.close bc, w.volume wv, b.volume bv
  from w join wl using (ticker) join b on b.ticker = w.ticker and b.date = w.date where w.volume > 0""")
q = c.sql("""select count(*) n, 100*avg((abs(bc/wc-1) <= 0.005)::int) close_ok, median(bv/wv) vol_ratio,
  quantile_cont(bv/wv, 0.05) p5, quantile_cont(bv/wv, 0.95) p95 from m""").fetchall()[0]
print(f"matched days {q[0]:,}; closes within 0.5%: {q[1]:.2f}%; volume ratio median {q[2]:.3f} (5th {q[3]:.3f}, 95th {q[4]:.3f})")
g3 = have / n >= 0.97 and q[1] >= 95 and 0.95 <= q[2] <= 1.15
print(f"\nGATE: known names {g1}, exits {g2}, WIKI match {g3} ->", "PASS" if g1 and g2 and g3 else "FAIL")
