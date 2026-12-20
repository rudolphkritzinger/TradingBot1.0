//+------------------------------------------------------------------+
//| TradingBot/Strategies/BTC_TrendH4.mqh                            |
//| BTC 4-hour trend breakout, frozen setting n20_k4_sma200 (v1b).   |
//| Python reference: backtests/niche_ideas_v1.py (test_trend,       |
//| trend_sim) run by backtests/btc_trend_v1b.py.                    |
//|                                                                  |
//| Evidence: in-sample Feb 2018 - Dec 2025: 427 trades, PF 1.61,    |
//| +149R, worst drop 12.2R, lost money only in 2022 (so it missed   |
//| the strict "every year" check). 2026 hold-out, run once:         |
//| 62 trades, PF 1.21, +8.2R (passed PF >= 1.1). DEMO ONLY until    |
//| the step 9 forward test matches.                                 |
//|                                                                  |
//| Rules (H4 bars on the UTC server clock: 00/04/08/12/16/20):      |
//| - ATR = mean true range of the previous 20 completed H4 bars.    |
//| - SMA = mean close of the previous 200 completed H4 bars.        |
//| - Long: price trades above the highest high of the previous 20   |
//|   bars, and the last completed close is above the SMA.           |
//|   Short: below the lowest low of the previous 20, close below SMA|
//| - No new entries in the 20:00 UTC bar (rollover). One position   |
//|   at a time. No entry in the bar where the last trade exited.    |
//| - Initial stop: fill -/+ 2 x ATR (ATR of the entry bar).         |
//| - Trailing stop, after each H4 bar closes: highest high (long)   |
//|   or lowest low (short) since entry, incl. the entry bar,        |
//|   -/+ 4 x ATR (ATR of the bar that just closed). Only tightens.  |
//| - No target, no time exit. The stop is the only exit.            |
//+------------------------------------------------------------------+
#ifndef TB_BTC_TRENDH4_MQH
#define TB_BTC_TRENDH4_MQH

#include "StrategyBase.mqh"

#define TB_H4_SECONDS 14400

class CStrategyBTCTrendH4 : public CStrategyBase
  {
private:
   int               m_lookback;    // 20
   double            m_initAtr;     // 2.0
   double            m_trailAtr;    // 4.0
   int               m_smaLen;      // 200
   int               m_atrLen;      // 20
   int               m_noEntryHourUTC; // 20 (bar starting 20:00 UTC)

   datetime          m_bar;         // open time of the current (forming) H4 bar
   bool              m_barReady;
   bool              m_barBlocked;
   string            m_blockWhy;
   double            m_hh, m_ll, m_atr, m_sma, m_prevClose;
   datetime          m_lastPosBar;  // last H4 bar in which we saw our position open
   int               m_tries;
   datetime          m_trailBar;
   double            m_trail;

   // True range of the bar at index s in a series array (index 0 = forming bar)
   static double     TR(const MqlRates &r[], const int s)
     {
      double pc = r[s + 1].close;
      return(MathMax(r[s].high - r[s].low, MathMax(MathAbs(r[s].high - pc), MathAbs(r[s].low - pc))));
     }

   // Mean true range of bars s0 .. s0+len-1
   double            ATRFrom(const MqlRates &r[], const int s0)
     {
      double sum = 0.0;
      for(int s = s0; s < s0 + m_atrLen; s++)
         sum += TR(r, s);
      return(sum / m_atrLen);
     }

   // Bar start (server time) of the last exit of this bot on this symbol, 0 if none in 30 days
   datetime          LastExitBar(void)
     {
      datetime now = TimeCurrent();
      if(!HistorySelect(now - 30 * 86400, now + 60))
         return(0);
      for(int i = HistoryDealsTotal() - 1; i >= 0; i--)
        {
         ulong d = HistoryDealGetTicket(i);
         if(d == 0)
            continue;
         if(HistoryDealGetString(d, DEAL_SYMBOL) != m_symbol)
            continue;
         if(!TB_IsBotMagic(HistoryDealGetInteger(d, DEAL_MAGIC)))
            continue;
         long e = HistoryDealGetInteger(d, DEAL_ENTRY);
         if(e == DEAL_ENTRY_OUT || e == DEAL_ENTRY_OUT_BY || e == DEAL_ENTRY_INOUT)
           {
            datetime t = (datetime)HistoryDealGetInteger(d, DEAL_TIME);
            return((datetime)((long)t - (long)t % TB_H4_SECONDS));
           }
        }
      return(0);
     }

   // Load the levels for the forming bar once per bar. Returns false if history is short.
   bool              PrepareBar(void)
     {
      datetime cur = iTime(m_symbol, PERIOD_H4, 0);
      if(cur == 0)
         return(false);
      if(cur == m_bar && m_barReady)
         return(true);
      MqlRates r[];
      ArraySetAsSeries(r, true);
      int need = MathMax(m_smaLen, m_atrLen + 2) + 2;
      int n = CopyRates(m_symbol, PERIOD_H4, 0, need, r);
      if(n < need)
        {
         m_log.EventOnce("btc-history", "STRATEGY", "INFO", StringFormat("waiting for H4 history: %d of %d bars", n, need));
         return(false);
        }
      m_bar = r[0].time;
      m_tries = 0;
      m_hh = r[1].high;
      m_ll = r[1].low;
      for(int s = 2; s <= m_lookback; s++)
        {
         m_hh = MathMax(m_hh, r[s].high);
         m_ll = MathMin(m_ll, r[s].low);
        }
      m_atr = ATRFrom(r, 1);          // previous 20 completed bars
      double sum = 0.0;
      for(int s = 1; s <= m_smaLen; s++)
         sum += r[s].close;
      m_sma = sum / m_smaLen;
      m_prevClose = r[1].close;

      m_barBlocked = false;
      m_blockWhy = "";
      MqlDateTime t;
      TimeToStruct(m_time.ServerToUTC(m_bar), t);
      if(t.hour == m_noEntryHourUTC)
        {
         m_barBlocked = true;
         m_blockWhy = "20:00 UTC bar (rollover): no new entries";
        }
      else
         if(LastExitBar() == m_bar)
           {
            m_barBlocked = true;
            m_blockWhy = "a trade exited in this bar: next entry from the next bar";
           }
      m_barReady = true;
      m_log.Event("STRATEGY", "INFO", "new H4 bar " + TimeToString(m_bar, TIME_DATE | TIME_MINUTES),
                  StringFormat("20-bar high %.2f, low %.2f, ATR %.2f, SMA200 %.2f, last close %.2f -> %s%s",
                               m_hh, m_ll, m_atr, m_sma, m_prevClose,
                               m_prevClose > m_sma ? "longs only" : (m_prevClose < m_sma ? "shorts only" : "no side"),
                               m_barBlocked ? "; " + m_blockWhy : ""));
      return(true);
     }

public:
                     CStrategyBTCTrendH4(void) : m_lookback(20), m_initAtr(2.0), m_trailAtr(4.0), m_smaLen(200), m_atrLen(20),
                     m_noEntryHourUTC(20), m_bar(0), m_barReady(false), m_barBlocked(false), m_hh(0), m_ll(0), m_atr(0),
                     m_sma(0), m_prevClose(0), m_lastPosBar(0), m_tries(0), m_trailBar(0), m_trail(0) {}

   void              Configure(const int lookback, const double initAtr, const double trailAtr, const int smaLen,
                               const int atrLen, const int noEntryHourUTC)
     {
      m_lookback = lookback;
      m_initAtr = initAtr;
      m_trailAtr = trailAtr;
      m_smaLen = smaLen;
      m_atrLen = atrLen;
      m_noEntryHourUTC = noEntryHourUTC;
     }

   virtual string    Name(void) { return("BTC trend breakout H4 v1b (n20_k4_sma200)"); }
   virtual bool      HasTestedEdge(void) { return(true); }   // passed the 2026 hold-out once; demo test pending

   virtual string    SettingsText(void)
     {
      return(StringFormat("H4, %d-bar breakout, SMA%d direction filter, ATR%d, initial stop %.1f ATR, trailing %.1f ATR, no entries in the %02d:00 UTC bar. Backtest 2018-25: PF 1.61 on 427 trades (lost in 2022); 2026 hold-out PF 1.21 on 62 trades",
                          m_lookback, m_smaLen, m_atrLen, m_initAtr, m_trailAtr, m_noEntryHourUTC));
     }

   virtual bool      CheckEntry(TBSignal &sig)
     {
      if(!PrepareBar())
         return(false);
      if(m_lastPosBar == m_bar && !m_barBlocked)
        {
         m_barBlocked = true;            // our position closed during this bar
         m_blockWhy = "a trade exited in this bar: next entry from the next bar";
         m_log.Event("STRATEGY", "INFO", m_blockWhy);
        }
      if(m_barBlocked || m_tries >= 3 || m_atr <= 0.0)
         return(false);
      double bid = SymbolInfoDouble(m_symbol, SYMBOL_BID);
      double ask = SymbolInfoDouble(m_symbol, SYMBOL_ASK);
      if(bid <= 0.0 || ask <= 0.0)
         return(false);
      if(bid > m_hh && m_prevClose > m_sma)
        {
         sig.dir = TB_BUY;
         sig.sl = ask - m_initAtr * m_atr;
         sig.reason = StringFormat("BTC break up: bid %.2f > 20-bar high %.2f, close %.2f > SMA %.2f, stop %.1f x ATR %.2f",
                                   bid, m_hh, m_prevClose, m_sma, m_initAtr, m_atr);
         return(true);
        }
      if(bid < m_ll && m_prevClose < m_sma)
        {
         sig.dir = TB_SELL;
         sig.sl = bid + m_initAtr * m_atr;
         sig.reason = StringFormat("BTC break down: bid %.2f < 20-bar low %.2f, close %.2f < SMA %.2f, stop %.1f x ATR %.2f",
                                   bid, m_ll, m_prevClose, m_sma, m_initAtr, m_atr);
         return(true);
        }
      return(false);
     }

   virtual void      OnEntryResult(const bool opened, const bool refusedByGuard)
     {
      if(opened)
        {
         m_barBlocked = true;            // one entry per bar
         m_blockWhy = "already entered this bar";
         m_trailBar = 0;                 // fresh trailing state for the new position
         m_trail = 0.0;
         return;
        }
      // A guard "no" (spread, news, caps) is retried on later ticks of the same bar while the
      // break still holds, which is closest to the backtest's fill at the break.
      if(!refusedByGuard)
         m_tries++;                      // technical order failures: at most 3 per bar
     }

   // Chandelier trailing stop, computed once per new H4 bar
   virtual bool      TrailStop(const ulong ticket, double &newSl)
     {
      if(!PositionSelectByTicket(ticket))
         return(false);
      datetime cur = iTime(m_symbol, PERIOD_H4, 0);
      if(cur == 0)
         return(false);
      m_lastPosBar = cur;
      if(cur == m_trailBar)
        {
         newSl = m_trail;
         return(m_trail > 0.0);
        }
      datetime opened = (datetime)PositionGetInteger(POSITION_TIME);
      datetime entryBar = (datetime)((long)opened - (long)opened % TB_H4_SECONDS);
      if(entryBar >= cur)
         return(false);                  // entry bar still forming: no trailing yet

      MqlRates r[];
      ArraySetAsSeries(r, true);
      int need = m_atrLen + 3;
      if(CopyRates(m_symbol, PERIOD_H4, 0, need, r) < need)
         return(false);
      double atrJJ = ATRFrom(r, 2);      // ATR known at the open of the bar that just closed
      double hi[], lo[];
      if(CopyHigh(m_symbol, PERIOD_H4, entryBar, r[1].time, hi) <= 0 ||
         CopyLow(m_symbol, PERIOD_H4, entryBar, r[1].time, lo) <= 0)
         return(false);
      bool isBuy = (PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY);
      double ext = isBuy ? hi[ArrayMaximum(hi)] : lo[ArrayMinimum(lo)];
      m_trail = isBuy ? ext - m_trailAtr * atrJJ : ext + m_trailAtr * atrJJ;
      m_trailBar = cur;
      m_log.Event("STRATEGY", "INFO", "trailing stop for bar " + TimeToString(cur, TIME_DATE | TIME_MINUTES),
                  StringFormat("%s since entry %.2f, ATR %.2f -> trail %.2f (current stop %.2f)",
                               isBuy ? "highest high" : "lowest low", ext, atrJJ, m_trail, PositionGetDouble(POSITION_SL)));
      newSl = m_trail;
      return(true);
     }

   virtual bool      ShouldExit(const datetime openTimeServer, string &why)
     {
      return(false);                     // the stop is the only exit
     }
  };

#endif
//+------------------------------------------------------------------+
